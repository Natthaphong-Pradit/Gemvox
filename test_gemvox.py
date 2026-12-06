#!/usr/bin/env python3
"""
Gemvox v1.2.1 Diagnostic, Universal Design & Accessibility Verification Test Script.
Validates Python runtime, required packages, PySide6 GUI widgets,
UIA/MSAA accessibility metadata, wx-compatible keyboard navigation,
document loaders (TXT/HTML/DOCX/PDF/Google Docs), Gemini TTS engine, and Audio Player.
"""

import sys
import os

# Ensure project root is in sys.path
ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)


def print_result(label: str, ok: bool, details: str = ""):
    status = "[PASS]" if ok else "[FAIL]"
    extra = f" - {details}" if details else ""
    print(f"  {status:7s} {label}{extra}")


def _verify_accessibility(root_widget) -> tuple[bool, str]:
    """Audit interactive widgets for Universal Design & Screen Reader accessibility."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (
        QCheckBox,
        QComboBox,
        QLineEdit,
        QListWidget,
        QPlainTextEdit,
        QPushButton,
        QRadioButton,
        QSlider,
        QWidget,
    )
    from gemvox.ui.accessible_text import AccessibleTextArea

    interactive_types = (
        QPushButton,
        QLineEdit,
        QPlainTextEdit,
        AccessibleTextArea,
        QComboBox,
        QCheckBox,
        QRadioButton,
        QSlider,
        QListWidget,
    )
    checked = 0
    for w in root_widget.findChildren(QWidget):
        if not isinstance(w, interactive_types):
            continue
        checked += 1
        acc_name = w.accessibleName().strip()
        if not acc_name:
            return False, f"Missing accessibleName on {type(w).__name__} (objectName={w.objectName()!r})"
        if isinstance(w, (QPlainTextEdit, AccessibleTextArea)) and not w.tabChangesFocus():
            return False, f"Multiline editor '{acc_name}' must have tabChangesFocus=True"
    return True, f"Audited {checked} interactive controls"


def main():
    print("=" * 65)
    print(" GEMVOX v1.2.3.1 DIAGNOSTIC & UNIVERSAL DESIGN TEST")
    print("=" * 65)
    all_ok = True

    # 1. Python Version
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_ok = sys.version_info >= (3, 9)
    print_result(f"Python Runtime ({py_ver})", py_ok, "Requires Python 3.9+")
    if not py_ok:
        all_ok = False

    # 2. Dependency: PySide6
    qt_ok = False
    try:
        import PySide6
        qt_ver = getattr(PySide6, "__version__", "unknown")
        qt_ok = True
        print_result(f"PySide6 Library (v{qt_ver})", True)
    except Exception as e:
        print_result("PySide6 Library", False, str(e))
        all_ok = False

    # 3. Dependency: google-genai
    try:
        from google import genai  # noqa: F401
        print_result("google-genai SDK", True)
    except Exception as e:
        print_result("google-genai SDK", False, str(e))
        all_ok = False

    # 4. Dependency: sounddevice
    try:
        import sounddevice  # noqa: F401
        print_result("sounddevice Audio Driver", True)
    except Exception as e:
        print_result("sounddevice Audio Driver", False, str(e))
        all_ok = False

    # 5. Core modules
    try:
        from gemvox import VERSION
        from gemvox.config import config  # noqa: F401
        from gemvox.i18n import tr  # noqa: F401
        from gemvox.core.audio_player import audio_player  # noqa: F401
        from gemvox.core.client import client_manager  # noqa: F401
        from gemvox.core.tts_engine import tts_engine  # noqa: F401
        from gemvox.core.updater import check_for_updates  # noqa: F401
        print_result(f"Gemvox Core Modules (v{VERSION})", True)
    except Exception as e:
        print_result("Gemvox Core Modules", False, str(e))
        all_ok = False

    # 6. PySide6 Universal Design UI, Dialogs & Accessibility Audit
    if qt_ok:
        try:
            from PySide6.QtCore import Qt
            from PySide6.QtWidgets import QApplication
            from gemvox.ui.theme import build_studio_stylesheet, refresh_accessible_focus
            from gemvox.ui.main_window import MainWindow
            from gemvox.ui.dialogs import (
                HelpDialog,
                InlineTagDialog,
                StylePresetDialog,
                CreateCustomStyleDialog,
                WelcomeTourDialog,
                GenerationHistoryDialog,
                OpenGoogleDocsDialog,
                UpdateDialog,
            )

            app = QApplication.instance() or QApplication(sys.argv)
            app.setStyle("Fusion")
            app.setStyleSheet(build_studio_stylesheet())

            win = MainWindow()
            assert win.tabs.count() == 7, f"Expected 7 tabs, got {win.tabs.count()}"
            assert win.tabs.tabBar().focusPolicy() == Qt.StrongFocus, "TabBar must have StrongFocus"

            # Verify keyboard tab switching simulation
            win.switch_tab(1)
            assert win.tabs.currentIndex() == 1
            win.cycle_tab(forward=True)
            assert win.tabs.currentIndex() == 2
            win.cycle_tab(forward=False)
            assert win.tabs.currentIndex() == 1
            win.switch_tab(0)
            assert win.tabs.currentIndex() == 0

            # Verify text area clear/insert/read-only caret does not crash
            win.tab_single.on_clear()
            assert win.tab_single.text_ctrl.toPlainText() == ""
            win.tab_single.text_ctrl.setPlainText("Hello world")
            win.tab_single.text_ctrl.insert_text_at_selection("<sigh>")
            assert "<sigh>" in win.tab_single.text_ctrl.toPlainText()

            # Verify accessibility metadata across all 6 tabs
            acc_ok, acc_msg = _verify_accessibility(win)
            print_result("Universal Design Accessibility Audit (MainWindow)", acc_ok, acc_msg)
            if not acc_ok:
                all_ok = False

            # Instantiate & audit all 8 dialogs
            for Dlg in (
                HelpDialog,
                InlineTagDialog,
                StylePresetDialog,
                CreateCustomStyleDialog,
                WelcomeTourDialog,
                GenerationHistoryDialog,
                OpenGoogleDocsDialog,
                UpdateDialog,
            ):
                d = Dlg(win)
                d_ok, d_msg = _verify_accessibility(d)
                if not d_ok:
                    print_result(f"Dialog Accessibility ({Dlg.__name__})", False, d_msg)
                    all_ok = False
                d.close()
                d.deleteLater()

            # Verify focus refresh & recovery helpers do not raise
            refresh_accessible_focus(win.tabs.tabBar(), force_nudge=True)
            refresh_accessible_focus(win.tab_single.text_ctrl, force_nudge=True)
            win._restore_accessibility_focus()

            win.close()
            win.deleteLater()
            app.processEvents()
            print_result("PySide6 Universal Design UI & Dialogs Instantiation", True, "Zero errors")
        except Exception as e:
            import traceback
            traceback.print_exc()
            print_result("PySide6 Universal Design UI & Dialogs Instantiation", False, str(e))
            all_ok = False

    # 7. Document Loader Verification (TXT, HTML, DOCX, PDF, Google Docs)
    try:
        import tempfile
        import urllib.request
        from pathlib import Path
        from unittest.mock import patch
        from gemvox.core.document_loader import (
            GoogleDocsAccessError,
            extract_google_doc_info,
            load_document_from_file,
            load_document_from_url,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            # TXT
            txt_p = tmp / "sample.txt"
            txt_p.write_text("Hello Gemvox 1.2.1", encoding="utf-8")
            assert load_document_from_file(txt_p) == "Hello Gemvox 1.2.1"

            # HTML
            html_p = tmp / "sample.html"
            html_p.write_text(
                "<html><head><style>p{color:red}</style></head>"
                "<body><script>alert(1)</script><h1>Title</h1><p>Body text</p></body></html>",
                encoding="utf-8",
            )
            html_out = load_document_from_file(html_p)
            assert "Title" in html_out and "Body text" in html_out and "alert(1)" not in html_out

            # DOCX
            import docx
            docx_p = tmp / "sample.docx"
            doc = docx.Document()
            doc.add_paragraph("DOCX Paragraph One")
            doc.save(str(docx_p))
            assert "DOCX Paragraph One" in load_document_from_file(docx_p)

            # PDF (via minimal valid PDF bytes)
            pdf_p = tmp / "sample.pdf"
            minimal_pdf = (
                b"%PDF-1.4\n"
                b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
                b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
                b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] "
                b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n"
                b"4 0 obj << /Length 44 >> stream\n"
                b"BT /F1 12 Tf 10 100 Td (Hello PDF) Tj ET\n"
                b"endstream endobj\n"
                b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n"
                b"xref\n0 6\n0000000000 65535 f \n"
                b"0000000009 00000 n \n0000000058 00000 n \n"
                b"0000000115 00000 n \n0000000241 00000 n \n"
                b"0000000335 00000 n \n"
                b"trailer << /Size 6 /Root 1 0 R >>\nstartxref\n405\n%%EOF\n"
            )
            pdf_p.write_bytes(minimal_pdf)
            assert "Hello PDF" in load_document_from_file(pdf_p)

        # Google Docs URL parsing & restricted-access detection
        doc_id, is_pub = extract_google_doc_info("https://docs.google.com/document/d/AbC123_xyz/edit?usp=sharing")
        assert doc_id == "AbC123_xyz" and not is_pub

        class _FakeResp:
            def __init__(self, url, ct, data):
                self._url = url
                self.headers = _FakeHeaders(ct)
                self._data = data
            def geturl(self):
                return self._url
            def read(self):
                return self._data
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False

        class _FakeHeaders:
            def __init__(self, ct):
                self._ct = ct
            def get(self, k, default=""):
                return self._ct if k.lower() == "content-type" else default
            def get_content_charset(self):
                return "utf-8"

        # Accessible Google Doc
        with patch.object(
            urllib.request,
            "urlopen",
            return_value=_FakeResp(
                "https://docs.google.com/document/d/AbC123_xyz/export?format=txt",
                "text/plain; charset=utf-8",
                b"\xef\xbb\xbfShared Google Doc Content",
            ),
        ):
            g_text, _ = load_document_from_url("https://docs.google.com/document/d/AbC123_xyz/edit")
            assert g_text == "Shared Google Doc Content"

        # Restricted Google Doc (redirected to accounts.google.com)
        restricted_raised = False
        with patch.object(
            urllib.request,
            "urlopen",
            return_value=_FakeResp(
                "https://accounts.google.com/v3/signin/identifier",
                "text/html; charset=utf-8",
                b"<html><body>Sign in</body></html>",
            ),
        ):
            try:
                load_document_from_url("https://docs.google.com/document/d/AbC123_xyz/edit")
            except GoogleDocsAccessError as exc:
                restricted_raised = exc.reason == "restricted"
        assert restricted_raised, "Expected GoogleDocsAccessError('restricted')"

        print_result("Document Loader (TXT, HTML, DOCX, PDF, Google Docs)", True)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print_result("Document Loader (TXT, HTML, DOCX, PDF, Google Docs)", False, str(e))
        all_ok = False

    # 9. Security (DPAPI + Migration + Honeypot + Env Priority) & Progress Tracker & UTF-8 0x92
    try:
        import json
        import tempfile
        from pathlib import Path
        from gemvox.security import (
            DECOY_API_KEY,
            decrypt_secret,
            encrypt_secret,
            is_decoy_api_key,
            load_encrypted_api_key,
            save_encrypted_api_key,
        )
        from gemvox.core.document_loader import read_text_with_fallback
        from gemvox.ui.progress_tracker import SynthesisProgressTracker, estimate_synthesis_seconds

        # 9a. DPAPI round-trip
        sample_key = "AIzaSyTestRoundTripKey1234567890"
        enc = encrypt_secret(sample_key)
        assert enc and enc != sample_key
        assert decrypt_secret(enc) == sample_key

        # 9b. Separate secrets.dat save/load + decoy check
        with tempfile.TemporaryDirectory() as tmpdir:
            sec_path = Path(tmpdir) / "secrets.dat"
            assert save_encrypted_api_key(sec_path, sample_key) is True
            assert load_encrypted_api_key(sec_path) == sample_key
            assert is_decoy_api_key(DECOY_API_KEY) is True
            assert is_decoy_api_key(sample_key) is False

            # 9c. UTF-8 0x92 (cp1252 smart apostrophe) fallback
            win1252_file = Path(tmpdir) / "smart_quote.txt"
            win1252_file.write_bytes(b"It\x92s a Gemvox test")
            decoded = read_text_with_fallback(win1252_file)
            assert "Gemvox test" in decoded and "\u2019" in decoded

        # 9d. Progress estimation formula
        assert abs(estimate_synthesis_seconds(0) - 1.5) < 1e-6
        assert abs(estimate_synthesis_seconds(250) - 6.5) < 1e-6
        tracker = SynthesisProgressTracker()
        tracker.start(250)
        assert tracker.is_running is True
        tracker.finish(success=True)
        assert tracker.is_running is False and tracker.percent == 100

        print_result("Security (DPAPI & Decoy), UTF-8 Fallback & Progress Tracker", True)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print_result("Security (DPAPI & Decoy), UTF-8 Fallback & Progress Tracker", False, str(e))
        all_ok = False

    # 10. Live Document Reader v1.2.3 (Page/Paragraph Model, OCR hook, Dual-Engine, Q&A)
    try:
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from gemvox.core.document_loader import (
            DocumentModel,
            DocumentPage,
            load_structured_document,
            parse_page_range,
            split_into_paragraphs,
        )
        from gemvox.core.live_reader import (
            ENGINE_GEMINI_LIVE,
            ENGINE_TTS_QUEUE,
            LiveReaderSession,
            StreamingAudioPlayer,
        )
        from gemvox.core.document_qa import DocumentQAEngine

        # 10a. Paragraph splitting & page range parsing
        paras = split_into_paragraphs("First paragraph.\n\nSecond paragraph.\n\nThird paragraph.")
        assert len(paras) == 3 and paras[1] == "Second paragraph."
        assert parse_page_range("2-4", 10) == (2, 4)
        assert parse_page_range("", 5) == (1, 5)
        assert parse_page_range("3", 5) == (3, 3)

        # 10b. Structured document loading (TXT + Image OCR mock)
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            sample_txt = tmp / "story.txt"
            sample_txt.write_text("Para one.\n\nPara two.", encoding="utf-8")
            doc_txt = load_structured_document(sample_txt)
            assert doc_txt.page_count == 1 and doc_txt.total_paragraphs == 2

            sample_img = tmp / "scan.png"
            sample_img.write_bytes(b"\x89PNG\r\n\x1a\nfakepng")
            with patch(
                "gemvox.core.document_loader.ocr_image_bytes_with_gemini",
                return_value="OCR Heading\n\nOCR Body paragraph.",
            ):
                doc_img = load_structured_document(sample_img, enable_ocr=True)
                assert doc_img.page_count == 1
                assert doc_img.ocr_page_count == 1
                assert len(doc_img.pages[0].paragraphs) == 2

            # 10c. LiveReaderSession navigation, dual-engine toggle & WAV export mock
            session = LiveReaderSession()
            multi_doc = DocumentModel(
                title="TestBook.pdf",
                source="TestBook.pdf",
                pages=[
                    DocumentPage(page_number=1, text="P1A\n\nP1B", paragraphs=["P1A", "P1B"]),
                    DocumentPage(page_number=2, text="P2A", paragraphs=["P2A"]),
                ],
            )
            session.set_document(multi_doc)
            assert session.page_index == 0 and session.para_index == 0
            assert session.next_paragraph() is True and session.para_index == 1
            assert session.next_paragraph() is True and session.page_index == 1 and session.para_index == 0
            assert session.prev_page() is True and session.page_index == 0
            session.engine_mode = ENGINE_GEMINI_LIVE
            assert session.engine_mode == ENGINE_GEMINI_LIVE
            session.engine_mode = ENGINE_TTS_QUEUE

            # Speed cycling & stop->start playback verification on StreamingAudioPlayer
            sp = StreamingAudioPlayer()
            sp.set_speed(1.0)
            assert sp.cycle_speed() == 1.25

            written_chunks = []
            seen_markers = []
            done_evt = __import__("threading").Event()

            class _FakeRawOutputStream:
                def __init__(self, **kw):
                    pass
                def start(self):
                    pass
                def write(self, data):
                    written_chunks.append(bytes(data))
                def stop(self):
                    pass
                def abort(self):
                    pass
                def close(self):
                    pass

            with patch("gemvox.core.live_reader.sd") as fake_sd:
                fake_sd.RawOutputStream = _FakeRawOutputStream
                sp.set_callbacks(
                    on_marker=lambda tag, payload: seen_markers.append((tag, payload)),
                    on_finished=lambda: done_evt.set(),
                )
                # Calling stop() before start() must NOT poison the queue
                sp.stop()
                sp.start()
                sp.push_marker("start_para", (0, 0))
                sp.push_pcm(b"\x01\x02" * 512)
                sp.push_eof()
                assert done_evt.wait(timeout=3.0), "StreamingAudioPlayer did not finish playback"
                assert seen_markers == [("start_para", (0, 0))], f"Unexpected markers: {seen_markers}"
                assert sum(len(c) for c in written_chunks) > 0, "No PCM bytes were written to output stream!"

            # Verify voice resolution for Gemini Live does not raise AttributeError
            from gemvox.core.tts_engine import PREBUILT_VOICE_NAMES, tts_engine as _te
            from gemvox.core.updater import parse_version
            rv, _ = _te._resolve_voice_and_style("Kore", None)
            assert PREBUILT_VOICE_NAMES.get(rv.lower()) == "Kore"
            assert parse_version("1.2.3.1") > parse_version("1.2.3")

            # Export WAV mock
            fake_pcm = b"\x00\x00" * 2400  # 0.1s silence at 24kHz int16
            out_wav = tmp / "export_test.wav"
            with patch.object(session, "_synthesize_paragraph_pcm", return_value=fake_pcm):
                saved_p, dur = session.export_audio_to_wav(out_wav, scope="page")
                assert Path(saved_p).is_file() and dur > 0.0

            # 10d. DocumentQAEngine context & ask/summarize/translate mock
            qa = DocumentQAEngine()
            ctx_page, _ = qa.build_context(multi_doc, scope="page", page_index=0)
            ctx_full, _ = qa.build_context(multi_doc, scope="document", page_index=0)
            assert "P1A" in ctx_page and "P2A" not in ctx_page
            assert "P1A" in ctx_full and "P2A" in ctx_full
            with patch.object(qa, "_generate", return_value="Mock AI answer"):
                ans = qa.ask(multi_doc, "What is on page 1?", scope="page", page_index=0)
                assert ans == "Mock AI answer" and len(qa.history) == 1
                assert qa.summarize(multi_doc, scope="page", page_index=0) == "Mock AI answer"
                assert qa.translate(multi_doc, target_language="Thai", scope="page", page_index=0) == "Mock AI answer"

        print_result("Live Document Reader v1.2.3 (OCR, Dual-Engine, Q&A)", True)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print_result("Live Document Reader v1.2.3 (OCR, Dual-Engine, Q&A)", False, str(e))
        all_ok = False

    print("=" * 65)
    if all_ok:
        print(" ALL DIAGNOSTIC TESTS PASSED! Gemvox v1.2.3.1 is ready to run.")
        print(" You can start Gemvox normally using 'Gemvox.bat' or 'python gemvox.py'.")
    else:
        print(" SOME CHECKS FAILED. Please review the missing dependencies above.")
        print(" To install missing packages, run: pip install -r requirements.txt")
    print("=" * 65)

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
