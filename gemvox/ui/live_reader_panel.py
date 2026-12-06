"""
Accessible Live Document Reader Panel for Gemvox v1.2.3.

Combines:
  1. Page- & paragraph-aware document loading (PDF, DOCX, TXT, HTML, Google Docs, Images + Gemini OCR)
  2. Dual-Engine Live Playback (Gemini TTS Pre-fetch Queue & Gemini Live Streaming)
     with live keyboard navigation (Play/Pause, Prev/Next Paragraph, Prev/Next Page, Speed, Export WAV)
  3. Document Q&A (Chat with Document), Summarization, and Translation (Current Page or Full Document)
"""

import threading
from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from gemvox.accessibility import announcer
from gemvox.config import config
from gemvox.core.audio_player import SPEED_PRESETS, audio_player
from gemvox.core.document_loader import (
    DocumentModel,
    get_reader_file_filter,
    load_structured_document,
    load_structured_document_from_url,
)
from gemvox.core.document_qa import DocumentQAEngine
from gemvox.core.live_reader import (
    ENGINE_GEMINI_LIVE,
    ENGINE_TTS_QUEUE,
    LiveReaderSession,
)
from gemvox.core.tts_engine import tts_engine
from gemvox.core.voice_catalog import get_all_voices
from gemvox.i18n import tr
from gemvox.ui.accessible_text import AccessibleTextArea
from gemvox.ui.dialogs import OpenGoogleDocsDialog
from gemvox.ui.theme import (
    apply_accessible,
    call_after,
    clean_mnemonic,
    get_qfont,
    style_button,
    style_label,
)


class LiveDocumentReaderPanel(QWidget):
    """Accessible Live Document Reader tab with dual-engine playback, Gemini OCR, and Document Q&A."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._voices_cache = []
        self._last_qa_answer = ""
        self._loading_doc = False
        self._exporting = False
        self._asking_qa = False

        self.session = LiveReaderSession()
        self.qa_engine = DocumentQAEngine()

        self.session.on_position_changed = self._on_session_position_changed
        self.session.on_state_changed = self._on_session_state_changed
        self.session.on_status = self._on_session_status
        self.session.on_error = self._on_session_error

        self.setAccessibleName(clean_mnemonic(tr("tab_reader")))
        self._init_ui()
        config.add_voices_listener(self._on_voices_changed)

    def _on_voices_changed(self):
        call_after(self.refresh_voices)

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 10, 14, 10)
        main_layout.setSpacing(8)

        # 1. Document Source & OCR Bar
        doc_box = QGroupBox(clean_mnemonic(tr("lr_box_source")), self)
        doc_box.setAccessibleName(clean_mnemonic(tr("lr_box_source")))
        doc_v = QVBoxLayout(doc_box)
        doc_v.setContentsMargins(10, 12, 10, 10)
        doc_v.setSpacing(6)

        row1 = QHBoxLayout()
        row1.setSpacing(8)
        self.btn_open_file = QPushButton(tr("lr_btn_open_file"), doc_box)
        self.btn_open_url = QPushButton(tr("lr_btn_open_url"), doc_box)
        style_button(self.btn_open_file, "primary")
        style_button(self.btn_open_url, "secondary")
        apply_accessible(
            self.btn_open_file,
            name=tr("lr_btn_open_file"),
            description="Open PDF, DOCX, TXT, HTML, or Image file into Live Document Reader",
        )
        apply_accessible(
            self.btn_open_url,
            name=tr("lr_btn_open_url"),
            description="Open a Google Docs link or web page URL into Live Document Reader",
        )

        lbl_range = QLabel(tr("lr_lbl_page_range"), doc_box)
        self.txt_page_range = QLineEdit(doc_box)
        self.txt_page_range.setPlaceholderText("e.g. 1-5")
        self.txt_page_range.setMaximumWidth(110)
        apply_accessible(
            self.txt_page_range,
            name=tr("lr_lbl_page_range"),
            description="Optional PDF page range such as 1-5, or leave blank for all pages",
            label=lbl_range,
        )

        self.chk_ocr = QCheckBox(tr("lr_chk_ocr"), doc_box)
        self.chk_ocr.setChecked(bool(config.get("reader_ocr_enabled", True)))
        apply_accessible(
            self.chk_ocr,
            name=tr("lr_chk_ocr"),
            description="Use Gemini Multimodal OCR automatically for scanned PDF pages and image files",
        )

        row1.addWidget(self.btn_open_file)
        row1.addWidget(self.btn_open_url)
        row1.addWidget(lbl_range)
        row1.addWidget(self.txt_page_range)
        row1.addWidget(self.chk_ocr)
        row1.addStretch(1)
        doc_v.addLayout(row1)

        self.lbl_doc_info = QLabel(tr("lr_no_doc_loaded"), doc_box)
        style_label(self.lbl_doc_info, "accent")
        doc_v.addWidget(self.lbl_doc_info)
        main_layout.addWidget(doc_box)

        # 2. Dual-Engine Live Playback & Navigation Bar
        ctrl_box = QGroupBox(clean_mnemonic(tr("lr_box_playback")), self)
        ctrl_box.setAccessibleName(clean_mnemonic(tr("lr_box_playback")))
        ctrl_v = QVBoxLayout(ctrl_box)
        ctrl_v.setContentsMargins(10, 12, 10, 10)
        ctrl_v.setSpacing(6)

        # Engine / Voice / Speed row
        cfg_row = QHBoxLayout()
        cfg_row.setSpacing(8)

        lbl_engine = QLabel(tr("lr_lbl_engine"), ctrl_box)
        self.combo_engine = QComboBox(ctrl_box)
        self.combo_engine.addItems([
            tr("lr_engine_tts_queue"),
            tr("lr_engine_gemini_live"),
        ])
        self.combo_engine.setCurrentIndex(
            1 if self.session.engine_mode == ENGINE_GEMINI_LIVE else 0
        )
        apply_accessible(
            self.combo_engine,
            name=tr("lr_lbl_engine"),
            description="Select live reading engine: Gemini TTS Pre-fetch Queue or Gemini Live Streaming",
            label=lbl_engine,
        )

        lbl_voice = QLabel(tr("lbl_voice"), ctrl_box)
        self.combo_voice = QComboBox(ctrl_box)
        apply_accessible(
            self.combo_voice,
            name=tr("lbl_voice"),
            description="Select narrator voice for Live Document Reader",
            label=lbl_voice,
        )

        lbl_speed = QLabel(tr("lbl_player_speed"), ctrl_box)
        self.combo_speed = QComboBox(ctrl_box)
        self.combo_speed.addItems([f"{s:.2f}x".rstrip("0").rstrip(".") + "x" if False else f"{s:g}x" for s in SPEED_PRESETS])
        cur_spd = self.session.player.speed
        spd_idx = SPEED_PRESETS.index(cur_spd) if cur_spd in SPEED_PRESETS else 1
        self.combo_speed.setCurrentIndex(spd_idx)
        self.combo_speed.setMaximumWidth(90)
        apply_accessible(
            self.combo_speed,
            name=tr("lbl_player_speed"),
            description="Adjust live reading playback speed",
            label=lbl_speed,
        )

        cfg_row.addWidget(lbl_engine)
        cfg_row.addWidget(self.combo_engine, 2)
        cfg_row.addWidget(lbl_voice)
        cfg_row.addWidget(self.combo_voice, 2)
        cfg_row.addWidget(lbl_speed)
        cfg_row.addWidget(self.combo_speed)
        ctrl_v.addLayout(cfg_row)

        # Live Transport & Navigation Buttons
        nav_row = QHBoxLayout()
        nav_row.setSpacing(6)
        self.btn_play_pause = QPushButton(tr("lr_btn_read"), ctrl_box)
        self.btn_stop = QPushButton(tr("btn_stop_audio_q"), ctrl_box)
        self.btn_prev_para = QPushButton(tr("lr_btn_prev_para"), ctrl_box)
        self.btn_next_para = QPushButton(tr("lr_btn_next_para"), ctrl_box)
        self.btn_prev_page = QPushButton(tr("lr_btn_prev_page"), ctrl_box)
        self.btn_next_page = QPushButton(tr("lr_btn_next_page"), ctrl_box)
        self.btn_export = QPushButton(tr("lr_btn_export"), ctrl_box)

        style_button(self.btn_play_pause, "success")
        style_button(self.btn_stop, "danger")
        style_button(self.btn_prev_para, "secondary")
        style_button(self.btn_next_para, "secondary")
        style_button(self.btn_prev_page, "secondary")
        style_button(self.btn_next_page, "secondary")
        style_button(self.btn_export, "gold")

        for btn, desc in (
            (self.btn_play_pause, "Start, pause, or resume live document reading"),
            (self.btn_stop, "Stop live document reading immediately"),
            (self.btn_prev_para, "Jump to previous paragraph"),
            (self.btn_next_para, "Jump to next paragraph"),
            (self.btn_prev_page, "Jump to previous page"),
            (self.btn_next_page, "Jump to next page"),
            (self.btn_export, "Export current page or full document as WAV audio"),
        ):
            apply_accessible(btn, name=btn.text(), description=desc)

        nav_row.addWidget(self.btn_play_pause)
        nav_row.addWidget(self.btn_stop)
        nav_row.addWidget(self.btn_prev_para)
        nav_row.addWidget(self.btn_next_para)
        nav_row.addWidget(self.btn_prev_page)
        nav_row.addWidget(self.btn_next_page)
        nav_row.addWidget(self.btn_export)
        ctrl_v.addLayout(nav_row)
        main_layout.addWidget(ctrl_box)

        # 3. Main Workspace Splitter: Document View (Top) + Document Q&A (Bottom)
        splitter = QSplitter(Qt.Vertical, self)
        splitter.setChildrenCollapsible(False)

        # --- Top: Paragraph List + Current Page Text ---
        reader_widget = QWidget(splitter)
        reader_layout = QHBoxLayout(reader_widget)
        reader_layout.setContentsMargins(0, 0, 0, 0)
        reader_layout.setSpacing(8)

        para_col = QVBoxLayout()
        para_col.setSpacing(4)
        lbl_paras = QLabel(tr("lr_lbl_paragraphs"), reader_widget)
        style_label(lbl_paras, "section")
        self.list_paragraphs = QListWidget(reader_widget)
        self.list_paragraphs.setFont(get_qfont(10))
        apply_accessible(
            self.list_paragraphs,
            name=tr("lr_lbl_paragraphs"),
            description="List of paragraphs on the current page. Press Enter to start live reading from the selected paragraph.",
            label=lbl_paras,
        )
        para_col.addWidget(lbl_paras)
        para_col.addWidget(self.list_paragraphs, 1)

        page_col = QVBoxLayout()
        page_col.setSpacing(4)
        lbl_page_text = QLabel(tr("lr_lbl_page_text"), reader_widget)
        style_label(lbl_page_text, "section")
        self.txt_page = AccessibleTextArea("", reader_widget, read_only=True)
        self.txt_page.setTabChangesFocus(True)
        self.txt_page.setFont(get_qfont(11))
        apply_accessible(
            self.txt_page,
            name=tr("lr_lbl_page_text"),
            description="Full text of the currently selected document page",
            label=lbl_page_text,
        )
        page_col.addWidget(lbl_page_text)
        page_col.addWidget(self.txt_page, 1)

        reader_layout.addLayout(para_col, 2)
        reader_layout.addLayout(page_col, 3)
        splitter.addWidget(reader_widget)

        # --- Bottom: Document Q&A (Chat with Document) ---
        qa_box = QGroupBox(clean_mnemonic(tr("lr_box_qa")), splitter)
        qa_box.setAccessibleName(clean_mnemonic(tr("lr_box_qa")))
        qa_layout = QVBoxLayout(qa_box)
        qa_layout.setContentsMargins(10, 12, 10, 10)
        qa_layout.setSpacing(6)

        qa_top = QHBoxLayout()
        qa_top.setSpacing(8)

        lbl_scope = QLabel(tr("lr_lbl_qa_scope"), qa_box)
        self.combo_qa_scope = QComboBox(qa_box)
        self.combo_qa_scope.addItems([
            tr("lr_scope_page"),
            tr("lr_scope_document"),
        ])
        saved_scope = config.get("reader_qa_scope", "page")
        self.combo_qa_scope.setCurrentIndex(1 if saved_scope == "document" else 0)
        apply_accessible(
            self.combo_qa_scope,
            name=tr("lr_lbl_qa_scope"),
            description="Choose whether AI Q&A, summary, and translation use the current page or the entire document",
            label=lbl_scope,
        )

        self.btn_summarize = QPushButton(tr("lr_btn_summarize"), qa_box)
        self.btn_translate = QPushButton(tr("lr_btn_translate"), qa_box)
        self.btn_read_answer = QPushButton(tr("lr_btn_read_answer"), qa_box)
        self.btn_clear_chat = QPushButton(tr("lr_btn_clear_chat"), qa_box)

        style_button(self.btn_summarize, "secondary")
        style_button(self.btn_translate, "secondary")
        style_button(self.btn_read_answer, "secondary")
        style_button(self.btn_clear_chat, "secondary")

        for btn, desc in (
            (self.btn_summarize, "Summarize the current page or entire document"),
            (self.btn_translate, "Translate the current page or entire document"),
            (self.btn_read_answer, "Read the latest AI answer aloud using Gemini TTS"),
            (self.btn_clear_chat, "Clear the Document Q&A conversation history"),
        ):
            apply_accessible(btn, name=btn.text(), description=desc)

        qa_top.addWidget(lbl_scope)
        qa_top.addWidget(self.combo_qa_scope)
        qa_top.addWidget(self.btn_summarize)
        qa_top.addWidget(self.btn_translate)
        qa_top.addWidget(self.btn_read_answer)
        qa_top.addWidget(self.btn_clear_chat)
        qa_top.addStretch(1)
        qa_layout.addLayout(qa_top)

        qa_input_row = QHBoxLayout()
        qa_input_row.setSpacing(8)
        lbl_q = QLabel(tr("lr_lbl_question"), qa_box)
        self.txt_question = QLineEdit(qa_box)
        self.txt_question.setPlaceholderText(tr("lr_question_placeholder"))
        apply_accessible(
            self.txt_question,
            name=tr("lr_lbl_question"),
            description="Type a question about the loaded document and press Enter to ask AI",
            label=lbl_q,
        )
        self.btn_ask = QPushButton(tr("lr_btn_ask"), qa_box)
        style_button(self.btn_ask, "primary")
        apply_accessible(
            self.btn_ask,
            name=tr("lr_btn_ask"),
            description="Send question to Gemini AI about the document",
        )
        qa_input_row.addWidget(lbl_q)
        qa_input_row.addWidget(self.txt_question, 1)
        qa_input_row.addWidget(self.btn_ask)
        qa_layout.addLayout(qa_input_row)

        lbl_hist = QLabel(tr("lr_lbl_qa_history"), qa_box)
        self.txt_qa_history = AccessibleTextArea("", qa_box, read_only=True)
        self.txt_qa_history.setTabChangesFocus(True)
        self.txt_qa_history.setFont(get_qfont(10))
        apply_accessible(
            self.txt_qa_history,
            name=tr("lr_lbl_qa_history"),
            description="Conversation history and answers from Document Q&A",
            label=lbl_hist,
        )
        qa_layout.addWidget(lbl_hist)
        qa_layout.addWidget(self.txt_qa_history, 1)

        splitter.addWidget(qa_box)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)
        main_layout.addWidget(splitter, 1)

        # Status line
        self.lbl_status = QLabel(tr("status_ready"), self)
        style_label(self.lbl_status, "muted")
        main_layout.addWidget(self.lbl_status)

        # Populate voices & wire signals
        self.refresh_voices()
        self._update_controls_enabled()

        self.btn_open_file.clicked.connect(self.on_open_file)
        self.btn_open_url.clicked.connect(self.on_open_url)
        self.chk_ocr.toggled.connect(self._on_ocr_toggled)
        self.combo_engine.currentIndexChanged.connect(self._on_engine_changed)
        self.combo_voice.currentIndexChanged.connect(self._on_voice_changed)
        self.combo_speed.currentIndexChanged.connect(self._on_speed_changed)
        self.combo_qa_scope.currentIndexChanged.connect(self._on_qa_scope_changed)

        self.btn_play_pause.clicked.connect(self.on_play_pause)
        self.btn_stop.clicked.connect(self.on_stop)
        self.btn_prev_para.clicked.connect(self.on_prev_paragraph)
        self.btn_next_para.clicked.connect(self.on_next_paragraph)
        self.btn_prev_page.clicked.connect(self.on_prev_page)
        self.btn_next_page.clicked.connect(self.on_next_page)
        self.btn_export.clicked.connect(self.on_export_audio)

        self.list_paragraphs.itemActivated.connect(self._on_paragraph_activated)
        self.list_paragraphs.currentRowChanged.connect(self._on_paragraph_row_changed)

        self.txt_question.returnPressed.connect(self.on_ask_question)
        self.btn_ask.clicked.connect(self.on_ask_question)
        self.btn_summarize.clicked.connect(self.on_summarize)
        self.btn_translate.clicked.connect(self.on_translate)
        self.btn_read_answer.clicked.connect(self.on_read_answer)
        self.btn_clear_chat.clicked.connect(self.on_clear_chat)

    # ====================================================================
    # VOICE & CONFIG SYNC
    # ====================================================================
    def refresh_voices(self):
        cur_id = self.get_selected_voice_id() or config.get("default_voice", "Kore")
        self._voices_cache = get_all_voices()
        self.combo_voice.blockSignals(True)
        self.combo_voice.clear()
        choices = []
        for v in self._voices_cache:
            if v.is_custom:
                choices.append(f"{v.display_name} ({v.id}) - {v.tone}")
            else:
                choices.append(f"{v.id} - {v.tone} ({v.gender})")
        self.combo_voice.addItems(choices)
        sel = 0
        for i, v in enumerate(self._voices_cache):
            if v.id == cur_id:
                sel = i
                break
        if self._voices_cache:
            self.combo_voice.setCurrentIndex(sel)
            self.session.voice = self._voices_cache[sel].id
        self.combo_voice.blockSignals(False)

    def get_selected_voice_id(self) -> str:
        idx = self.combo_voice.currentIndex()
        if 0 <= idx < len(self._voices_cache):
            return self._voices_cache[idx].id
        return str(config.get("default_voice", "Kore"))

    def _on_ocr_toggled(self, checked: bool):
        config.set("reader_ocr_enabled", bool(checked))

    def _on_engine_changed(self, idx: int):
        mode = ENGINE_GEMINI_LIVE if idx == 1 else ENGINE_TTS_QUEUE
        self.session.engine_mode = mode
        config.set("reader_engine", mode)
        label = tr("lr_engine_gemini_live") if mode == ENGINE_GEMINI_LIVE else tr("lr_engine_tts_queue")
        announcer.announce(tr("lr_announce_engine", engine=label))

    def _on_voice_changed(self, idx: int):
        if 0 <= idx < len(self._voices_cache):
            self.session.voice = self._voices_cache[idx].id

    def _on_speed_changed(self, idx: int):
        if 0 <= idx < len(SPEED_PRESETS):
            spd = SPEED_PRESETS[idx]
            self.session.player.set_speed(spd)
            announcer.announce(tr("announce_speed", speed=f"{spd:g}x"))

    def cycle_speed(self):
        spd = self.session.player.cycle_speed()
        if spd in SPEED_PRESETS:
            self.combo_speed.blockSignals(True)
            self.combo_speed.setCurrentIndex(SPEED_PRESETS.index(spd))
            self.combo_speed.blockSignals(False)
        announcer.announce(tr("announce_speed", speed=f"{spd:g}x"))

    def _on_qa_scope_changed(self, idx: int):
        scope = "document" if idx == 1 else "page"
        config.set("reader_qa_scope", scope)

    def _get_qa_scope(self) -> str:
        return "document" if self.combo_qa_scope.currentIndex() == 1 else "page"

    def _update_controls_enabled(self):
        has_doc = self.session.document is not None and self.session.document.page_count > 0
        busy = self._loading_doc or self._exporting
        self.btn_play_pause.setEnabled(has_doc and not busy)
        self.btn_stop.setEnabled(has_doc and self.session.is_active)
        self.btn_prev_para.setEnabled(has_doc and not busy)
        self.btn_next_para.setEnabled(has_doc and not busy)
        self.btn_prev_page.setEnabled(has_doc and not busy)
        self.btn_next_page.setEnabled(has_doc and not busy)
        self.btn_export.setEnabled(has_doc and not busy)
        self.btn_ask.setEnabled(has_doc and not self._asking_qa)
        self.btn_summarize.setEnabled(has_doc and not self._asking_qa)
        self.btn_translate.setEnabled(has_doc and not self._asking_qa)
        self.btn_read_answer.setEnabled(bool(self._last_qa_answer) and not self._asking_qa)

    # ====================================================================
    # DOCUMENT LOADING (LOCAL FILES, SCANNED PDF / IMAGES + OCR, URLS)
    # ====================================================================
    def on_open_file(self, *args):
        if self._loading_doc:
            return
        path_str, _ = QFileDialog.getOpenFileName(
            self,
            tr("lr_dlg_open_title"),
            str(config.output_dir),
            get_reader_file_filter(),
        )
        if not path_str:
            return
        self.load_file_async(Path(path_str))

    def load_file_async(self, path: Path):
        self.session.stop()
        self._loading_doc = True
        self._update_controls_enabled()
        enable_ocr = self.chk_ocr.isChecked()
        page_range = self.txt_page_range.text().strip()
        msg = tr("lr_status_loading", name=path.name)
        self.lbl_status.setText(msg)
        announcer.announce(msg)

        def _worker():
            try:
                doc = load_structured_document(
                    path,
                    enable_ocr=enable_ocr,
                    page_range_str=page_range,
                    progress_cb=lambda status_msg: call_after(self._set_loading_status, status_msg),
                )
                call_after(self._on_document_loaded, doc)
            except Exception as e:
                call_after(self._on_document_load_error, str(e))

        threading.Thread(target=_worker, daemon=True).start()

    def on_open_url(self, *args):
        if self._loading_doc:
            return
        dlg = OpenGoogleDocsDialog(self)
        if dlg.exec() == OpenGoogleDocsDialog.DialogCode.Accepted and dlg.loaded_text:
            url_str = dlg.txt_url.text().strip() if hasattr(dlg, "txt_url") else ""
            if url_str:
                self._loading_doc = True
                self._update_controls_enabled()
                self.lbl_status.setText(tr("lr_status_loading", name=dlg.loaded_source))

                def _worker():
                    try:
                        doc = load_structured_document_from_url(url_str)
                        call_after(self._on_document_loaded, doc)
                    except Exception as e:
                        call_after(self._on_document_load_error, str(e))

                threading.Thread(target=_worker, daemon=True).start()

    def _set_loading_status(self, msg: str):
        self.lbl_status.setText(msg)
        announcer.announce(msg, interrupt=False)

    def _on_document_loaded(self, doc: DocumentModel):
        self._loading_doc = False
        self.session.set_document(doc)
        self.qa_engine.clear_history()
        self._last_qa_answer = ""
        self.txt_qa_history.clear()
        self._render_current_page(sync_list=True)
        self._update_controls_enabled()

        ocr_note = tr("lr_ocr_note", count=doc.ocr_page_count) if doc.ocr_page_count > 0 else ""
        msg = tr(
            "lr_announce_loaded",
            title=doc.title,
            pages=doc.page_count,
            paras=doc.total_paragraphs,
            ocr=ocr_note,
        )
        self.lbl_status.setText(msg)
        announcer.play_sound("done")
        announcer.announce(msg)

    def _on_document_load_error(self, err_msg: str):
        self._loading_doc = False
        self._update_controls_enabled()
        msg = tr("announce_script_error", error=err_msg)
        self.lbl_status.setText(msg)
        announcer.play_sound("error")
        announcer.announce(msg)
        QMessageBox.warning(self, tr("lr_dlg_open_title"), msg)

    # ====================================================================
    # PAGE & PARAGRAPH DISPLAY SYNC
    # ====================================================================
    def _render_current_page(self, sync_list: bool = True):
        doc = self.session.document
        if not doc or not doc.pages:
            self.lbl_doc_info.setText(tr("lr_no_doc_loaded"))
            self.txt_page.clear()
            self.list_paragraphs.clear()
            return

        page = doc.get_page(self.session.page_index)
        if not page:
            return

        ocr_tag = " [OCR]" if page.ocr_used else ""
        self.lbl_doc_info.setText(
            tr(
                "lr_doc_info_fmt",
                title=doc.title,
                page=page.page_number,
                total_pages=doc.page_count,
                para=self.session.para_index + 1,
                total_paras=max(1, len(page.paragraphs)),
                ocr=ocr_tag,
            )
        )

        # Update page text only when page changed
        if self.txt_page.toPlainText() != page.text:
            self.txt_page.setPlainText(page.text)

        if sync_list:
            self.list_paragraphs.blockSignals(True)
            self.list_paragraphs.clear()
            for idx, para in enumerate(page.paragraphs, start=1):
                preview = para[:110] + ("..." if len(para) > 110 else "")
                item = QListWidgetItem(f"{idx}. {preview}")
                self.list_paragraphs.addItem(item)
            if 0 <= self.session.para_index < self.list_paragraphs.count():
                self.list_paragraphs.setCurrentRow(self.session.para_index)
            self.list_paragraphs.blockSignals(False)
        else:
            if 0 <= self.session.para_index < self.list_paragraphs.count():
                self.list_paragraphs.blockSignals(True)
                self.list_paragraphs.setCurrentRow(self.session.para_index)
                self.list_paragraphs.blockSignals(False)

    def _on_paragraph_row_changed(self, row: int):
        if row < 0 or self.session.document is None:
            return
        if not self.session.is_active:
            self.session.para_index = row
            self._render_current_page(sync_list=False)

    def _on_paragraph_activated(self, item: QListWidgetItem):
        row = self.list_paragraphs.row(item)
        if row >= 0 and self.session.document is not None:
            self.session.tts_model = str(config.get("default_model", "gemini-2.5-flash-preview-tts"))
            self.session.voice = self.get_selected_voice_id()
            self.session.play(self.session.page_index, row)

    # ====================================================================
    # LIVE PLAYBACK & NAVIGATION ACTIONS
    # ====================================================================
    def on_play_pause(self, *args):
        if not self.session.document:
            announcer.announce(tr("lr_no_doc_loaded"))
            return
        self.session.tts_model = str(config.get("default_model", "gemini-2.5-flash-preview-tts"))
        self.session.voice = self.get_selected_voice_id()
        res = self.session.pause_resume()
        if res == "paused":
            announcer.announce(tr("announce_audio_paused"))
        elif res == "playing":
            announcer.announce(tr("announce_audio_resumed"))
        elif res == "loading":
            announcer.announce(tr("lr_announce_starting"))

    def on_stop(self, *args):
        self.session.stop()
        announcer.play_sound("stop")
        announcer.announce(tr("announce_audio_stopped"))

    def on_next_paragraph(self, *args):
        if self.session.next_paragraph():
            self._announce_current_position()
        else:
            announcer.announce(tr("lr_announce_end_doc"))

    def on_prev_paragraph(self, *args):
        if self.session.prev_paragraph():
            self._announce_current_position()
        else:
            announcer.announce(tr("lr_announce_start_doc"))

    def on_next_page(self, *args):
        if self.session.next_page():
            self._render_current_page(sync_list=True)
            self._announce_current_position()
        else:
            announcer.announce(tr("lr_announce_last_page"))

    def on_prev_page(self, *args):
        if self.session.prev_page():
            self._render_current_page(sync_list=True)
            self._announce_current_position()
        else:
            announcer.announce(tr("lr_announce_first_page"))

    def _announce_current_position(self):
        doc = self.session.document
        if not doc:
            return
        page = doc.get_page(self.session.page_index)
        if not page:
            return
        preview = ""
        if 0 <= self.session.para_index < len(page.paragraphs):
            preview = page.paragraphs[self.session.para_index][:80]
        msg = tr(
            "lr_announce_pos",
            page=page.page_number,
            total_pages=doc.page_count,
            para=self.session.para_index + 1,
            total_paras=max(1, len(page.paragraphs)),
            preview=preview,
        )
        # Only speak preview if not actively playing audio so we don't talk over playback
        if not self.session.is_playing:
            announcer.announce(msg)
        self.lbl_status.setText(msg)

    def _on_session_position_changed(self, page_idx: int, para_idx: int):
        call_after(self._render_current_page, True)

    def _on_session_state_changed(self, state: str):
        def _apply():
            if state == "playing":
                self.btn_play_pause.setText(tr("btn_pause_audio"))
                self.lbl_status.setText(tr("lr_status_playing"))
            elif state == "paused":
                self.btn_play_pause.setText(tr("btn_resume_audio"))
                self.lbl_status.setText(tr("lr_status_paused"))
            elif state == "loading":
                self.btn_play_pause.setText(tr("lr_btn_loading"))
                self.lbl_status.setText(tr("lr_status_buffering"))
            else:
                self.btn_play_pause.setText(tr("lr_btn_read"))
                self.lbl_status.setText(tr("status_ready"))
            apply_accessible(self.btn_play_pause, name=self.btn_play_pause.text())
            self._update_controls_enabled()

        call_after(_apply)

    def _on_session_status(self, msg: str):
        call_after(self.lbl_status.setText, msg)

    def _on_session_error(self, err_msg: str):
        def _show():
            self.lbl_status.setText(err_msg)
            announcer.play_sound("error")
            announcer.announce(err_msg)
            self._update_controls_enabled()

        call_after(_show)

    # ====================================================================
    # EXPORT AUDIO (CURRENT PAGE OR ENTIRE DOCUMENT)
    # ====================================================================
    def on_export_audio(self, *args):
        if not self.session.document or self._exporting:
            announcer.announce(tr("lr_no_doc_loaded"))
            return

        choices = [tr("lr_export_scope_page"), tr("lr_export_scope_doc")]
        choice, ok = QInputDialog.getItem(
            self,
            tr("lr_dlg_export_title"),
            tr("lr_dlg_export_prompt"),
            choices,
            0,
            False,
        )
        if not ok:
            return
        scope = "document" if choice == choices[1] else "page"

        stem = Path(self.session.document.title).stem
        suffix = f"_page{self.session.page_index + 1}" if scope == "page" else "_full"
        default_path = str(config.output_dir / f"{stem}{suffix}.wav")
        out_path, _ = QFileDialog.getSaveFileName(
            self,
            tr("lr_dlg_export_title"),
            default_path,
            "WAV Audio (*.wav)",
        )
        if not out_path:
            return

        self._exporting = True
        self._update_controls_enabled()
        self.session.tts_model = str(config.get("default_model", "gemini-2.5-flash-preview-tts"))
        self.session.voice = self.get_selected_voice_id()
        start_msg = tr("lr_status_exporting")
        self.lbl_status.setText(start_msg)
        announcer.play_sound("start")
        announcer.announce(start_msg)

        def _worker():
            try:
                saved, dur = self.session.export_audio_to_wav(
                    out_path,
                    scope=scope,
                    progress_cb=lambda cur, tot: call_after(
                        self.lbl_status.setText,
                        tr("lr_status_export_progress", current=cur, total=tot),
                    ),
                )
                call_after(self._on_export_done, saved, dur)
            except Exception as e:
                call_after(self._on_export_error, str(e))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_export_done(self, saved_path: str, duration: float):
        self._exporting = False
        self._update_controls_enabled()
        msg = tr("lr_announce_exported", path=saved_path, duration=f"{duration:.1f}")
        self.lbl_status.setText(msg)
        announcer.play_sound("done")
        announcer.announce(msg)

    def _on_export_error(self, err_msg: str):
        self._exporting = False
        self._update_controls_enabled()
        self.lbl_status.setText(err_msg)
        announcer.play_sound("error")
        announcer.announce(err_msg)
        QMessageBox.warning(self, tr("lr_dlg_export_title"), err_msg)

    # ====================================================================
    # DOCUMENT Q&A (CHAT, SUMMARIZE, TRANSLATE, READ ANSWER)
    # ====================================================================
    def _run_qa_task(self, label: str, fn):
        if not self.session.document or self._asking_qa:
            if not self.session.document:
                announcer.announce(tr("lr_no_doc_loaded"))
            return
        self._asking_qa = True
        self._update_controls_enabled()
        busy_msg = tr("lr_status_qa_thinking")
        self.lbl_status.setText(busy_msg)
        announcer.announce(busy_msg)

        def _worker():
            try:
                answer = fn()
                call_after(self._on_qa_done, label, answer)
            except Exception as e:
                call_after(self._on_qa_error, str(e))

        threading.Thread(target=_worker, daemon=True).start()

    def on_ask_question(self, *args):
        q = self.txt_question.text().strip()
        if not q:
            announcer.announce(tr("lr_msg_enter_question"))
            self.txt_question.setFocus()
            return
        doc = self.session.document
        scope = self._get_qa_scope()
        page_idx = self.session.page_index
        self.txt_question.clear()
        self._run_qa_task(q, lambda: self.qa_engine.ask(doc, q, scope=scope, page_index=page_idx))

    def on_summarize(self, *args):
        doc = self.session.document
        scope = self._get_qa_scope()
        page_idx = self.session.page_index
        lang = config.language
        label = tr("lr_qa_label_summary")
        self._run_qa_task(
            label,
            lambda: self.qa_engine.summarize(doc, scope=scope, page_index=page_idx, ui_language=lang),
        )

    def on_translate(self, *args):
        if not self.session.document:
            announcer.announce(tr("lr_no_doc_loaded"))
            return
        langs = ["Thai", "English", "Japanese", "Chinese", "Korean", "French", "German", "Spanish"]
        default_idx = 0 if config.language == "th" else 1
        target_lang, ok = QInputDialog.getItem(
            self,
            tr("lr_dlg_translate_title"),
            tr("lr_dlg_translate_prompt"),
            langs,
            default_idx,
            True,
        )
        if not ok or not target_lang.strip():
            return
        doc = self.session.document
        scope = self._get_qa_scope()
        page_idx = self.session.page_index
        label = tr("lr_qa_label_translate", lang=target_lang.strip())
        self._run_qa_task(
            label,
            lambda: self.qa_engine.translate(doc, target_language=target_lang.strip(), scope=scope, page_index=page_idx),
        )

    def _on_qa_done(self, label: str, answer: str):
        self._asking_qa = False
        self._last_qa_answer = answer
        self._update_controls_enabled()

        existing = self.txt_qa_history.toPlainText().strip()
        entry = f"Q: {label}\nA: {answer}"
        updated = f"{existing}\n\n{'=' * 40}\n\n{entry}" if existing else entry
        self.txt_qa_history.setPlainText(updated)
        self.lbl_status.setText(tr("lr_status_qa_ready"))
        announcer.play_sound("done")
        announcer.announce(answer[:400])

    def _on_qa_error(self, err_msg: str):
        self._asking_qa = False
        self._update_controls_enabled()
        self.lbl_status.setText(err_msg)
        announcer.play_sound("error")
        announcer.announce(err_msg)

    def on_read_answer(self, *args):
        if not self._last_qa_answer:
            announcer.announce(tr("lr_msg_no_answer"))
            return
        self.session.stop()
        voice = self.get_selected_voice_id()
        model = str(config.get("default_model", "gemini-2.5-flash-preview-tts"))
        text = self._last_qa_answer
        self.lbl_status.setText(tr("lr_status_reading_answer"))

        def _worker():
            try:
                wav_bytes, _, _ = tts_engine.synthesize_single_speaker(
                    text=text,
                    voice=voice,
                    model=model,
                    announce_start=False,
                    announce_done=False,
                )
                call_after(lambda: audio_player.play_wav_bytes(wav_bytes, announce_on_start=False))
                call_after(self.lbl_status.setText, tr("status_ready"))
            except Exception as e:
                call_after(self._on_qa_error, str(e))

        threading.Thread(target=_worker, daemon=True).start()

    def on_clear_chat(self, *args):
        self.qa_engine.clear_history()
        self._last_qa_answer = ""
        self.txt_qa_history.clear()
        self._update_controls_enabled()
        announcer.announce(tr("lr_announce_chat_cleared"))

    def shutdown(self):
        """Cleanly stop any active streaming session when closing MainWindow."""
        self.session.stop()
