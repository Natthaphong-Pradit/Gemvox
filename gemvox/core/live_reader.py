"""
Dual-Engine Live Document Reader & Streaming Audio Player for Gemvox v1.2.3.

Supports two live playback engines:
  1. 'tts_queue'   - Gemini TTS Pre-fetch Queue (verbatim accuracy + background lookahead caching)
  2. 'gemini_live' - Gemini Live API WebSocket Streaming (ultra-low latency PCM streaming)
"""

import array
import asyncio
import concurrent.futures
import queue
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from gemvox.config import config
from gemvox.core.audio_player import SPEED_PRESETS, audio_player
from gemvox.core.client import client_manager
from gemvox.core.document_loader import DocumentModel
from gemvox.core.tts_engine import PREBUILT_VOICE_NAMES, tts_engine

try:
    import sounddevice as sd
except ImportError:
    sd = None


ENGINE_TTS_QUEUE = "tts_queue"
ENGINE_GEMINI_LIVE = "gemini_live"

GEMINI_LIVE_MODELS: Tuple[str, ...] = (
    "gemini-2.5-flash-native-audio-preview-12-2025",
    "gemini-2.5-flash-native-audio-preview-09-2025",
    "gemini-2.0-flash-live-001",
    "gemini-live-2.5-flash-preview",
    "gemini-2.0-flash-exp",
)

LIVE_READER_SYSTEM_INSTRUCTION = (
    "You are a precise, natural-sounding document narrator. "
    "Read the exact text provided by the user aloud verbatim in its original language "
    "(such as Thai or English). Do NOT summarize, do NOT skip words, and do NOT add "
    "greetings, explanations, or commentary before or after the text."
)


class StreamingAudioPlayer:
    """
    Non-blocking, thread-safe 24kHz 16-bit mono PCM streaming audio player.
    Supports live chunk queuing, pause/resume, immediate stop/flush,
    real-time speed (0.75x - 2.0x), volume (0 - 100%), and paragraph-end markers.
    """

    def __init__(self, sample_rate: int = 24000, channels: int = 1, sampwidth: int = 2):
        self._sample_rate = sample_rate
        self._channels = channels
        self._sampwidth = sampwidth
        self._queue: "queue.Queue[Tuple[str, Any]]" = queue.Queue()
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._paused = False
        self._active = False
        self._worker_thread: Optional[threading.Thread] = None
        self._active_stream: Any = None
        self._speed: float = float(config.get("player_speed", 1.0))
        if self._speed not in SPEED_PRESETS:
            self._speed = 1.0
        self._volume: int = max(0, min(100, int(config.get("player_volume", 100))))
        self._marker_callback: Optional[Callable[[str, Any], None]] = None
        self._finished_callback: Optional[Callable[[], None]] = None
        self._error_callback: Optional[Callable[[str], None]] = None

    @property
    def is_playing(self) -> bool:
        with self._lock:
            return self._active and not self._paused

    @property
    def is_paused(self) -> bool:
        with self._lock:
            return self._active and self._paused

    @property
    def is_active(self) -> bool:
        with self._lock:
            return self._active

    @property
    def speed(self) -> float:
        with self._lock:
            return self._speed

    @property
    def volume(self) -> int:
        with self._lock:
            return self._volume

    def set_callbacks(
        self,
        on_marker: Optional[Callable[[str, Any], None]] = None,
        on_finished: Optional[Callable[[], None]] = None,
        on_error: Optional[Callable[[str], None]] = None,
    ):
        with self._lock:
            self._marker_callback = on_marker
            self._finished_callback = on_finished
            self._error_callback = on_error

    def set_speed(self, speed: float):
        if speed in SPEED_PRESETS:
            with self._lock:
                self._speed = float(speed)

    def cycle_speed(self) -> float:
        with self._lock:
            try:
                idx = SPEED_PRESETS.index(self._speed)
            except ValueError:
                idx = 1
            self._speed = SPEED_PRESETS[(idx + 1) % len(SPEED_PRESETS)]
            return self._speed

    def set_volume(self, volume: int):
        with self._lock:
            self._volume = max(0, min(100, int(volume)))

    def _drain_queue(self):
        """Remove any stale items from the playback queue."""
        while True:
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break

    def start(self):
        """Start the streaming consumer thread with a clean queue."""
        with self._lock:
            if self._active and self._worker_thread and self._worker_thread.is_alive():
                self._paused = False
                return
            self._drain_queue()
            self._stop_event.clear()
            self._paused = False
            self._active = True
            self._worker_thread = threading.Thread(target=self._run_loop, daemon=True)
            self._worker_thread.start()

    def push_pcm(self, pcm_bytes: bytes):
        if pcm_bytes and not self._stop_event.is_set():
            self._queue.put(("pcm", pcm_bytes))

    def push_marker(self, tag: str, payload: Any = None):
        if not self._stop_event.is_set():
            self._queue.put(("marker", (tag, payload)))

    def push_eof(self):
        if not self._stop_event.is_set():
            self._queue.put(("eof", None))

    def pause(self):
        with self._lock:
            if self._active:
                self._paused = True

    def resume(self):
        with self._lock:
            if self._active:
                self._paused = False

    def stop(self):
        """Immediately halt playback, flush queued chunks, and close audio stream."""
        self._stop_event.set()
        with self._lock:
            self._paused = False
            self._active = False
            stream = self._active_stream
            self._active_stream = None
            worker = self._worker_thread

        self._drain_queue()
        if worker is not None and worker.is_alive():
            self._queue.put(("stop", None))

        if stream is not None:
            try:
                stream.abort()
            except Exception:
                pass

        if worker is not None and worker is not threading.current_thread() and worker.is_alive():
            worker.join(timeout=0.5)
        self._drain_queue()
        with self._lock:
            self._worker_thread = None

    def _transform_pcm(self, pcm: bytes, speed: float, volume: int, phase: float) -> Tuple[bytes, float]:
        """Apply linear resampling for speed and volume scaling on 16-bit mono PCM."""
        if not pcm:
            return b"", phase
        vol_scale = max(0.0, min(1.0, volume / 100.0))
        if abs(speed - 1.0) < 1e-4 and volume >= 100:
            return pcm, 0.0

        # Ensure even byte length for int16
        if len(pcm) % 2 != 0:
            pcm = pcm[:-1]
        if not pcm:
            return b"", phase

        samples = array.array("h")
        samples.frombytes(pcm)
        in_frames = len(samples)
        if in_frames == 0:
            return b"", 0.0

        if abs(speed - 1.0) < 1e-4:
            scaled = array.array("h", (max(-32768, min(32767, int(s * vol_scale))) for s in samples))
            return scaled.tobytes(), 0.0

        out = array.array("h")
        pos = phase
        last_idx = in_frames - 1
        while pos < in_frames:
            idx = int(pos)
            frac = pos - idx
            s0 = samples[idx]
            s1 = samples[idx + 1] if idx < last_idx else s0
            val = (s0 + frac * (s1 - s0)) * vol_scale
            ival = int(val)
            if ival > 32767:
                ival = 32767
            elif ival < -32768:
                ival = -32768
            out.append(ival)
            pos += speed
        return out.tobytes(), pos - in_frames

    def _run_loop(self):
        stream = None
        phase = 0.0
        chunk_bytes = 4096 * self._sampwidth  # ~170ms chunks at 24kHz

        try:
            if sd is None:
                err_cb = self._error_callback
                if err_cb:
                    err_cb("sounddevice audio driver is not available.")
                return
            try:
                stream = sd.RawOutputStream(
                    samplerate=self._sample_rate,
                    channels=self._channels,
                    dtype="int16",
                    blocksize=2048,
                    latency="high",
                )
            except Exception:
                stream = sd.RawOutputStream(
                    samplerate=self._sample_rate,
                    channels=self._channels,
                    dtype="int16",
                )
            stream.start()
            with self._lock:
                self._active_stream = stream

            while not self._stop_event.is_set():
                try:
                    kind, payload = self._queue.get(timeout=0.05)
                except queue.Empty:
                    continue

                if kind == "stop":
                    break
                if kind == "eof":
                    break
                if kind == "marker":
                    tag, data = payload
                    cb = self._marker_callback
                    if cb:
                        try:
                            cb(tag, data)
                        except Exception:
                            pass
                    continue
                if kind == "pcm":
                    raw_pcm: bytes = payload
                    offset = 0
                    total_len = len(raw_pcm)
                    while offset < total_len and not self._stop_event.is_set():
                        with self._lock:
                            paused = self._paused
                            spd = self._speed
                            vol = self._volume
                        if paused:
                            time.sleep(0.03)
                            continue
                        sub = raw_pcm[offset: offset + chunk_bytes]
                        offset += chunk_bytes
                        out_pcm, phase = self._transform_pcm(sub, spd, vol, phase)
                        if stream is not None and out_pcm and not self._stop_event.is_set():
                            try:
                                stream.write(out_pcm)
                            except Exception as write_err:
                                if not self._stop_event.is_set() and self._error_callback:
                                    self._error_callback(f"Audio playback error: {write_err}")
                                break
        except Exception as open_err:
            if not self._stop_event.is_set() and self._error_callback:
                self._error_callback(f"Audio output stream error: {open_err}")
        finally:
            if stream is not None:
                try:
                    stream.stop()
                    stream.close()
                except Exception:
                    pass
            with self._lock:
                self._active_stream = None
                was_stopped = self._stop_event.is_set()
                self._active = False
                self._paused = False
                fin_cb = self._finished_callback
            if not was_stopped and fin_cb:
                try:
                    fin_cb()
                except Exception:
                    pass


class LiveReaderSession:
    """
    Manages page/paragraph navigation, dual-engine live playback (Gemini TTS Pre-fetch Queue
    and Gemini Live API Streaming), and WAV audio export for a loaded DocumentModel.
    """

    def __init__(self):
        self.document: Optional[DocumentModel] = None
        self.page_index: int = 0
        self.para_index: int = 0
        self.engine_mode: str = str(config.get("reader_engine", ENGINE_TTS_QUEUE))
        if self.engine_mode not in (ENGINE_TTS_QUEUE, ENGINE_GEMINI_LIVE):
            self.engine_mode = ENGINE_TTS_QUEUE

        self.voice: str = str(config.get("default_voice", "Kore"))
        self.tts_model: str = str(config.get("default_model", "gemini-2.5-flash-preview-tts"))
        self.style: str = ""

        self.player = StreamingAudioPlayer(sample_rate=24000, channels=1, sampwidth=2)
        self._pcm_cache: Dict[Tuple[int, int, str, str, str], bytes] = {}
        self._lock = threading.RLock()
        self._cancel_event = threading.Event()
        self._producer_thread: Optional[threading.Thread] = None
        self._state: str = "stopped"  # "stopped" | "loading" | "playing" | "paused"

        # UI callbacks
        self.on_position_changed: Optional[Callable[[int, int], None]] = None
        self.on_state_changed: Optional[Callable[[str], None]] = None
        self.on_status: Optional[Callable[[str], None]] = None
        self.on_error: Optional[Callable[[str], None]] = None

        self.player.set_callbacks(
            on_marker=self._on_player_marker,
            on_finished=self._on_player_finished,
            on_error=self._emit_error,
        )

    @property
    def state(self) -> str:
        with self._lock:
            return self._state

    @property
    def is_playing(self) -> bool:
        return self.state == "playing"

    @property
    def is_paused(self) -> bool:
        return self.state == "paused"

    @property
    def is_active(self) -> bool:
        return self.state in ("loading", "playing", "paused")

    def set_document(self, doc: DocumentModel):
        self.stop()
        with self._lock:
            self.document = doc
            self.page_index = 0
            self.para_index = 0
            self._pcm_cache.clear()
        self._emit_position()

    def clear_cache(self):
        with self._lock:
            self._pcm_cache.clear()

    def _set_state(self, new_state: str):
        with self._lock:
            self._state = new_state
        if self.on_state_changed:
            try:
                self.on_state_changed(new_state)
            except Exception:
                pass

    def _emit_position(self):
        if self.on_position_changed:
            try:
                self.on_position_changed(self.page_index, self.para_index)
            except Exception:
                pass

    def _emit_status(self, msg: str):
        if self.on_status:
            try:
                self.on_status(msg)
            except Exception:
                pass

    def _emit_error(self, msg: str):
        if self.on_error:
            try:
                self.on_error(msg)
            except Exception:
                pass

    def _on_player_marker(self, tag: str, payload: Any):
        if tag == "start_para" and isinstance(payload, tuple) and len(payload) == 2:
            p_idx, para_idx = payload
            with self._lock:
                self.page_index = p_idx
                self.para_index = para_idx
                if self._state == "loading":
                    self._state = "playing"
            if self.on_state_changed:
                try:
                    self.on_state_changed("playing")
                except Exception:
                    pass
            self._emit_position()

    def _on_player_finished(self):
        if not self._cancel_event.is_set():
            self._set_state("stopped")
            self._emit_status("Finished reading document.")

    def _build_reading_sequence(self, start_page: int, start_para: int) -> List[Tuple[int, int, str]]:
        """Flatten document from (start_page, start_para) to the end as (page_idx, para_idx, text)."""
        if not self.document or not self.document.pages:
            return []
        seq: List[Tuple[int, int, str]] = []
        for p_idx in range(start_page, len(self.document.pages)):
            page = self.document.pages[p_idx]
            p_start = start_para if p_idx == start_page else 0
            for para_idx in range(p_start, len(page.paragraphs)):
                txt = page.paragraphs[para_idx].strip()
                if txt:
                    seq.append((p_idx, para_idx, txt))
        return seq

    def play(self, page_index: Optional[int] = None, para_index: Optional[int] = None):
        """Start live reading from the given (or current) page and paragraph."""
        if not self.document or not self.document.pages:
            return

        # Stop standard studio player to prevent audio collision
        if audio_player.is_active:
            audio_player.stop(announce=False)

        self.stop()

        with self._lock:
            if page_index is not None:
                self.page_index = max(0, min(len(self.document.pages) - 1, page_index))
            page = self.document.get_page(self.page_index)
            max_para = max(0, len(page.paragraphs) - 1) if page else 0
            if para_index is not None:
                self.para_index = max(0, min(max_para, para_index))
            else:
                self.para_index = max(0, min(max_para, self.para_index))

            start_p = self.page_index
            start_para = self.para_index
            engine = self.engine_mode

        self._cancel_event.clear()
        self._set_state("loading")
        self._emit_position()
        self.player.start()

        if engine == ENGINE_GEMINI_LIVE:
            target = self._run_gemini_live_producer
        else:
            target = self._run_tts_queue_producer

        self._producer_thread = threading.Thread(
            target=target,
            args=(start_p, start_para),
            daemon=True,
        )
        self._producer_thread.start()

    def pause_resume(self) -> str:
        """Toggle between playing and paused; if stopped, start playing from current position."""
        st = self.state
        if st == "playing":
            self.player.pause()
            self._set_state("paused")
            return "paused"
        if st == "paused":
            self.player.resume()
            self._set_state("playing")
            return "playing"
        if st == "loading":
            self.stop()
            return "stopped"
        self.play()
        return "loading"

    def stop(self):
        """Immediately halt live playback and cancel any background prefetch/WebSocket tasks."""
        self._cancel_event.set()
        self.player.stop()
        prod = self._producer_thread
        if prod is not None and prod is not threading.current_thread() and prod.is_alive():
            prod.join(timeout=0.6)
        self._producer_thread = None
        self._set_state("stopped")

    def goto_position(self, page_index: int, para_index: int = 0, auto_play: Optional[bool] = None) -> bool:
        """Jump to a specific page and paragraph. Continues playing if already active."""
        if not self.document or not self.document.pages:
            return False
        was_active = self.is_active if auto_play is None else auto_play
        p_idx = max(0, min(len(self.document.pages) - 1, page_index))
        page = self.document.pages[p_idx]
        pr_idx = max(0, min(max(0, len(page.paragraphs) - 1), para_index))

        if was_active:
            self.play(p_idx, pr_idx)
        else:
            self.stop()
            with self._lock:
                self.page_index = p_idx
                self.para_index = pr_idx
            self._emit_position()
        return True

    def next_paragraph(self) -> bool:
        if not self.document or not self.document.pages:
            return False
        page = self.document.pages[self.page_index]
        if self.para_index + 1 < len(page.paragraphs):
            return self.goto_position(self.page_index, self.para_index + 1)
        if self.page_index + 1 < len(self.document.pages):
            return self.goto_position(self.page_index + 1, 0)
        return False

    def prev_paragraph(self) -> bool:
        if not self.document or not self.document.pages:
            return False
        if self.para_index > 0:
            return self.goto_position(self.page_index, self.para_index - 1)
        if self.page_index > 0:
            prev_page = self.document.pages[self.page_index - 1]
            return self.goto_position(self.page_index - 1, max(0, len(prev_page.paragraphs) - 1))
        return False

    def next_page(self) -> bool:
        if not self.document or self.page_index + 1 >= len(self.document.pages):
            return False
        return self.goto_position(self.page_index + 1, 0)

    def prev_page(self) -> bool:
        if not self.document or self.page_index <= 0:
            return False
        return self.goto_position(self.page_index - 1, 0)

    # ------------------------------------------------------------------
    # ENGINE 1: GEMINI TTS PRE-FETCH QUEUE (VERBATIM)
    # ------------------------------------------------------------------
    def _synthesize_paragraph_pcm(self, p_idx: int, para_idx: int, text: str) -> bytes:
        cache_key = (p_idx, para_idx, self.voice, self.tts_model, self.style)
        with self._lock:
            cached = self._pcm_cache.get(cache_key)
        if cached:
            return cached

        client = client_manager.get_client()
        candidates = tts_engine._get_candidate_models(self.tts_model, client)
        wav_bytes, _, err = tts_engine._synthesize_single_chunk_with_candidates(
            client=client,
            candidates=candidates,
            text=text,
            voice=self.voice,
            style=self.style or None,
        )
        if not wav_bytes:
            raise RuntimeError(str(err) if err else "TTS engine returned empty audio.")

        pcm, _, _, _ = tts_engine._extract_pcm_frames(wav_bytes)
        with self._lock:
            self._pcm_cache[cache_key] = pcm
        return pcm

    def _run_tts_queue_producer(self, start_page: int, start_para: int):
        seq = self._build_reading_sequence(start_page, start_para)
        if not seq:
            self.player.push_eof()
            return

        lookahead = 2
        pause_silence = b"\x00" * int(24000 * 2 * 0.25)  # 250ms natural paragraph gap

        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                pending: Dict[int, concurrent.futures.Future] = {}

                # Prime initial lookahead window
                for i in range(min(lookahead, len(seq))):
                    p_i, pr_i, txt = seq[i]
                    pending[i] = pool.submit(self._synthesize_paragraph_pcm, p_i, pr_i, txt)

                for i, (p_i, pr_i, _) in enumerate(seq):
                    if self._cancel_event.is_set():
                        break

                    # Schedule next lookahead paragraph
                    nxt = i + lookahead
                    if nxt < len(seq) and nxt not in pending:
                        np_i, npr_i, ntxt = seq[nxt]
                        pending[nxt] = pool.submit(self._synthesize_paragraph_pcm, np_i, npr_i, ntxt)

                    fut = pending.pop(i)
                    while not self._cancel_event.is_set():
                        try:
                            pcm = fut.result(timeout=0.15)
                            break
                        except concurrent.futures.TimeoutError:
                            continue
                    else:
                        break

                    if self._cancel_event.is_set():
                        break

                    self.player.push_marker("start_para", (p_i, pr_i))
                    self.player.push_pcm(pcm)
                    self.player.push_pcm(pause_silence)

            if not self._cancel_event.is_set():
                self.player.push_eof()
        except Exception as e:
            if not self._cancel_event.is_set():
                self._emit_error(f"TTS Queue error: {e}")
                self.stop()

    # ------------------------------------------------------------------
    # ENGINE 2: GEMINI LIVE API STREAMING (WEBSOCKET)
    # ------------------------------------------------------------------
    def _run_gemini_live_producer(self, start_page: int, start_para: int):
        seq = self._build_reading_sequence(start_page, start_para)
        if not seq:
            self.player.push_eof()
            return

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self._stream_sequence_via_gemini_live(seq))
        except Exception as e:
            if not self._cancel_event.is_set():
                self._emit_error(f"Gemini Live error: {e}")
                self.stop()
        finally:
            try:
                loop.close()
            except Exception:
                pass

    async def _stream_sequence_via_gemini_live(self, seq: List[Tuple[int, int, str]]):
        from google.genai import types

        client = client_manager.get_client()
        resolved_voice, _ = tts_engine._resolve_voice_and_style(self.voice, None)
        voice_name = (
            PREBUILT_VOICE_NAMES.get(resolved_voice.lower(), "Kore")
            if resolved_voice
            else "Kore"
        )
        live_config = types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            system_instruction=types.Content(
                parts=[types.Part(text=LIVE_READER_SYSTEM_INSTRUCTION)]
            ),
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice_name
                    )
                )
            ),
        )

        last_err: Optional[Exception] = None
        connected_once = False
        pause_silence = b"\x00" * int(24000 * 2 * 0.25)

        for model_id in GEMINI_LIVE_MODELS:
            if self._cancel_event.is_set():
                return
            try:
                async with client.aio.live.connect(model=model_id, config=live_config) as session:
                    connected_once = True
                    for p_i, pr_i, para_text in seq:
                        if self._cancel_event.is_set():
                            return

                        self.player.push_marker("start_para", (p_i, pr_i))
                        await session.send_client_content(
                            turns=types.Content(
                                role="user",
                                parts=[types.Part(text=f"Read aloud verbatim:\n{para_text}")],
                            ),
                            turn_complete=True,
                        )

                        para_buf = bytearray()
                        async for response in session.receive():
                            if self._cancel_event.is_set():
                                return
                            sc = getattr(response, "server_content", None)
                            if not sc:
                                continue
                            mt = getattr(sc, "model_turn", None)
                            got_part_audio = False
                            if mt and getattr(mt, "parts", None):
                                for part in mt.parts:
                                    inline = getattr(part, "inline_data", None)
                                    if inline and getattr(inline, "data", None):
                                        raw_pcm = tts_engine._decode_inline_audio(inline.data)
                                        if raw_pcm:
                                            got_part_audio = True
                                            self.player.push_pcm(raw_pcm)
                                            para_buf.extend(raw_pcm)
                            if not got_part_audio:
                                direct_data = getattr(response, "data", None)
                                if direct_data:
                                    raw_pcm = tts_engine._decode_inline_audio(direct_data)
                                    if raw_pcm:
                                        self.player.push_pcm(raw_pcm)
                                        para_buf.extend(raw_pcm)
                            if getattr(sc, "turn_complete", False):
                                break

                        if para_buf:
                            cache_key = (p_i, pr_i, self.voice, self.tts_model, self.style)
                            with self._lock:
                                self._pcm_cache[cache_key] = bytes(para_buf)
                        self.player.push_pcm(pause_silence)

                    if not self._cancel_event.is_set():
                        self.player.push_eof()
                    return
            except Exception as e:
                last_err = e
                if connected_once:
                    raise
                continue

        if last_err is not None:
            raise RuntimeError(
                f"Could not connect to Gemini Live API ({last_err}). "
                "Try switching to 'Gemini TTS Pre-fetch Queue' engine."
            ) from last_err

    # ------------------------------------------------------------------
    # EXPORT AUDIO (CURRENT PAGE OR FULL DOCUMENT)
    # ------------------------------------------------------------------
    def export_audio_to_wav(
        self,
        output_path: Path | str,
        scope: str = "page",
        progress_cb: Optional[Callable[[int, int], None]] = None,
    ) -> Tuple[str, float]:
        """
        Export either the current page ('page') or entire document ('document')
        to a 24kHz 16-bit mono WAV file, reusing cached PCM when available.
        Returns (saved_filepath, duration_seconds).
        """
        if not self.document or not self.document.pages:
            raise RuntimeError("No document is loaded.")

        if scope == "document":
            items = self._build_reading_sequence(0, 0)
        else:
            page = self.document.get_page(self.page_index)
            if not page or not page.paragraphs:
                raise RuntimeError("Current page has no readable text.")
            items = [(self.page_index, idx, txt) for idx, txt in enumerate(page.paragraphs) if txt.strip()]

        if not items:
            raise RuntimeError("No readable paragraphs to export.")

        wav_chunks: List[bytes] = []
        total = len(items)
        for step, (p_i, pr_i, txt) in enumerate(items, start=1):
            pcm = self._synthesize_paragraph_pcm(p_i, pr_i, txt)
            wav_chunks.append(tts_engine._ensure_wav_bytes(pcm))
            if progress_cb:
                progress_cb(step, total)

        combined_wav = tts_engine._stitch_wav_chunks(wav_chunks, pause_sec=0.25)
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_bytes(combined_wav)
        duration = tts_engine._get_wav_duration(combined_wav)
        return str(out_p), duration
