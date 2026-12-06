# Gemvox v1.2.3: Live Document Reader, Gemini OCR & Document Q&A

## What's New in This Release

### 1. Live Document Reader Tab (`Ctrl+6`)
* **Page- and Paragraph-Aware Document Loading:** Load PDF, DOCX, TXT, MD, HTML, Google Docs/Web URLs, and image files organized cleanly by page and paragraph, with optional PDF page range selection (e.g., `1-5`).
* **Built-in Gemini Multimodal OCR:** Automatically transcribes scanned PDF pages (rendered via `PySide6.QtPdf`) and image files (`.png`, `.jpg`, `.webp`, `.bmp`, `.tiff`) using Gemini Multimodal OCR while preserving original language (Thai, English, etc.) and reading order.

### 2. Dual-Engine Live Playback & Keyboard Navigation
* **Selectable Dual-Engine Audio:** Switch seamlessly between **Gemini TTS Pre-fetch Queue** (100% verbatim accuracy with background lookahead caching) and **Gemini Live** (ultra-low latency WebSocket PCM streaming).
* **Live Keyboard Controls:** Play/Pause (`Alt+P`), Stop (`Alt+Q`), Previous/Next Paragraph (`Alt+Up` / `Alt+Down`), Previous/Next Page (`Alt+PageUp` / `Alt+PageDown`), Playback Speed (`Ctrl+Shift+P`), and Export Audio to WAV (`Ctrl+S` / `Alt+S` for Current Page or Entire Document).

### 3. Document Q&A (Chat with Document)
* **Interactive Q&A, Summarize & Translate:** Ask questions, generate structured summaries (`Alt+M`), or translate (`Alt+L`) scoped to either the **Current Page** or the **Entire Document**, plus **Read Answer Aloud (`Alt+B`)**.

---

# Gemvox v1.2.2: Security Enhancements & Accessible Synthesis Progress

## What's New in This Release

### Security & Storage Enhancements
* **Encrypted API Key Storage:** Implemented machine-bound API key encryption, protecting credentials from unauthorized copying across devices or user accounts.
* **Separated Configuration & Secrets:** Decoupled general application settings (`config.json`) from encrypted API key storage, allowing users to safely share configuration presets without exposing sensitive credentials.
* **Automatic Key Migration:** Added seamless migration to automatically encrypt legacy plain-text API keys from older configurations upon startup.
* **CLI & Environment Variable Priority:** Prioritized `GEMINI_API_KEY` from `.env` or system environment variables before falling back to DPAPI-encrypted storage.
* **API Key Visibility Toggle:** Added an accessible show/hide toggle in the Settings panel with screen reader announcements and automatic 10-second re-masking for added privacy.

### Progress Tracking & Accessibility
* **Estimated Processing Progress:** Introduced real-time progress estimation (`1.5 + len(text) / 50.0` seconds) during audio generation with a smooth Qt progress bar.
* **Accessible Progress Announcements:** Added milestone-based screen reader announcements (start, 50%, complete) and on-demand status updates (`Ctrl+I`) without interrupting active speech navigation. Text Statistics moved to `Ctrl+T`.

### Bug Fixes & Stability
* **UTF-8 Decoding Fix:** Resolved a status bar error (`'utf-8' codec can't decode byte 0x92`) by enforcing UTF-8 encoding with fallback error handling across file-reading operations.

---

