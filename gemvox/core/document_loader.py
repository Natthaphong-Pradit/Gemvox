"""
Document & URL Text Extraction for Gemvox.

Supports local documents (.txt, .md, .script, .csv, .log, .srt, .vtt, .docx, .pdf, .html, .htm)
as well as Google Docs links and general web pages via urllib + BeautifulSoup.
"""

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
import re
from typing import Callable, Optional
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import xml.etree.ElementTree as ET


SUPPORTED_DOC_EXTENSIONS = (
    ".txt",
    ".md",
    ".script",
    ".csv",
    ".log",
    ".srt",
    ".vtt",
    ".docx",
    ".pdf",
    ".html",
    ".htm",
    ".xhtml",
)

SUPPORTED_IMAGE_EXTENSIONS = (
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".bmp",
    ".gif",
    ".tif",
    ".tiff",
)

_IMAGE_MIME_MAP = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
    ".gif": "image/gif",
    ".tif": "image/tiff",
    ".tiff": "image/tiff",
}

_DOC_FILE_FILTER = (
    "Supported Documents (*.txt *.md *.script *.docx *.pdf *.html *.htm);;"
    "Word Documents (*.docx);;"
    "PDF Documents (*.pdf);;"
    "HTML Files (*.html *.htm);;"
    "Text & Script Files (*.txt *.md *.script *.csv *.log *.srt *.vtt);;"
    "All Files (*.*)"
)

_READER_FILE_FILTER = (
    "All Reader Files (*.pdf *.docx *.txt *.md *.html *.htm *.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff);;"
    "PDF Documents (*.pdf);;"
    "Images for Gemini OCR (*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff);;"
    "Word Documents (*.docx);;"
    "HTML Files (*.html *.htm);;"
    "Text Files (*.txt *.md *.script *.csv *.log *.srt *.vtt);;"
    "All Files (*.*)"
)

_GOOGLE_DOC_ID_RE = re.compile(
    r"https?://docs\.google\.com/document/(?:u/\d+/)?d/([a-zA-Z0-9_-]+)(?:/|$|\?)"
)
_GOOGLE_DOC_PUB_RE = re.compile(
    r"https?://docs\.google\.com/document/(?:u/\d+/)?d/e/([a-zA-Z0-9_-]+)/pub(?:/|$|\?)"
)

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)


class DocumentLoadError(Exception):
    """Base error raised when a document or URL cannot be loaded or parsed."""


class GoogleDocsAccessError(DocumentLoadError):
    """Raised when a Google Docs URL is restricted, missing, or unreachable."""

    def __init__(self, reason: str, message: str = ""):
        self.reason = reason  # "restricted" | "not_found" | "invalid_url" | "network"
        super().__init__(message or reason)


def get_document_file_filter() -> str:
    """Return the QFileDialog filter string for all supported document types."""
    return _DOC_FILE_FILTER


def get_reader_file_filter() -> str:
    """Return the QFileDialog filter string for Live Document Reader (documents + images)."""
    return _READER_FILE_FILTER


def _normalize_text(text: str) -> str:
    """Normalize line endings and collapse excessive blank lines."""
    if not text:
        return ""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def read_text_with_fallback(path: Path | str) -> str:
    """Read a plain-text file trying UTF-8 first, then common Windows/Thai encodings."""
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp874", "tis-620", "cp1252", "latin-1"):
        try:
            return _normalize_text(raw.decode(enc))
        except UnicodeDecodeError:
            continue
    return _normalize_text(raw.decode("utf-8", errors="replace"))


_read_text_with_fallback = read_text_with_fallback


class _FallbackHTMLTextExtractor(HTMLParser):
    """Minimal stdlib HTML-to-text extractor if BeautifulSoup is unavailable."""

    _SKIP_TAGS = {"script", "style", "noscript", "svg", "head", "meta", "link"}
    _BLOCK_TAGS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote"}

    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self._chunks: list[str] = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t in self._SKIP_TAGS:
            self._skip_depth += 1
        elif t in self._BLOCK_TAGS and self._skip_depth == 0:
            self._chunks.append("\n")

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in self._SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
        elif t in self._BLOCK_TAGS and self._skip_depth == 0:
            self._chunks.append("\n")

    def handle_data(self, data):
        if self._skip_depth == 0 and data:
            self._chunks.append(data)

    def get_text(self) -> str:
        return _normalize_text("".join(self._chunks))


def extract_text_from_html(html_content: str, container_id: Optional[str] = None) -> str:
    """Extract readable text from HTML using BeautifulSoup (with stdlib fallback)."""
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html_content, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "head", "meta", "link"]):
            tag.decompose()

        target = soup.find(id=container_id) if container_id else None
        if target is None:
            target = soup.body or soup
        if container_id == "contents" and target is not None:
            for chrome_id in ("header", "footer"):
                chrome = target.find(id=chrome_id)
                if chrome is not None:
                    chrome.decompose()

        raw_text = target.get_text(separator="\n")
        return _normalize_text(raw_text)
    except ImportError:
        parser = _FallbackHTMLTextExtractor()
        parser.feed(html_content)
        return parser.get_text()


def _extract_docx_text(path: Path) -> str:
    """Extract paragraphs and table text from a .docx file."""
    try:
        import docx

        document = docx.Document(str(path))
        parts: list[str] = []
        for para in document.paragraphs:
            t = para.text.strip()
            if t:
                parts.append(t)
        for table in document.tables:
            for row in table.rows:
                row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_cells:
                    parts.append(" | ".join(row_cells))
        return _normalize_text("\n\n".join(parts))
    except ImportError:
        # Pure-stdlib fallback reading word/document.xml
        try:
            with zipfile.ZipFile(path, "r") as zf:
                xml_bytes = zf.read("word/document.xml")
            root = ET.fromstring(xml_bytes)
            ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
            paragraphs = []
            for p in root.findall(".//w:p", ns):
                texts = [t.text for t in p.findall(".//w:t", ns) if t.text]
                line = "".join(texts).strip()
                if line:
                    paragraphs.append(line)
            return _normalize_text("\n\n".join(paragraphs))
        except Exception as e:
            raise DocumentLoadError(f"Failed to read DOCX file: {e}") from e
    except Exception as e:
        raise DocumentLoadError(f"Failed to read DOCX file: {e}") from e


def _extract_pdf_text(path: Path) -> str:
    """Extract text from a PDF file using pypdf (with PySide6.QtPdf fallback)."""
    pypdf_err: Optional[Exception] = None
    try:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        if reader.is_encrypted:
            try:
                # Attempt empty-password unlock for owner-locked PDFs
                if reader.decrypt("") == 0:
                    raise DocumentLoadError("PDF is password-protected / encrypted.")
            except DocumentLoadError:
                raise
            except Exception as e:
                raise DocumentLoadError("PDF is password-protected / encrypted.") from e

        pages_text: list[str] = []
        for page in reader.pages:
            txt = page.extract_text() or ""
            txt = txt.strip()
            if txt:
                pages_text.append(txt)
        result = _normalize_text("\n\n".join(pages_text))
        if result:
            return result
    except DocumentLoadError:
        raise
    except Exception as e:
        pypdf_err = e

    # Fallback: PySide6.QtPdf.QPdfDocument
    try:
        from PySide6.QtPdf import QPdfDocument

        doc = QPdfDocument()
        status = doc.load(str(path))
        if status == QPdfDocument.Error.None_:
            pages_text = []
            for i in range(doc.pageCount()):
                sel = doc.getAllText(i)
                txt = sel.text().strip() if sel else ""
                if txt:
                    pages_text.append(txt)
            result = _normalize_text("\n\n".join(pages_text))
            if result:
                return result
    except Exception:
        pass

    if pypdf_err is not None:
        raise DocumentLoadError(f"Failed to read PDF file: {pypdf_err}") from pypdf_err
    raise DocumentLoadError("No extractable text found in PDF (it may be a scanned image PDF).")


def load_document_from_file(path: Path | str) -> str:
    """Load and extract plain text from a supported local document file."""
    p = Path(path)
    if not p.is_file():
        raise DocumentLoadError(f"File not found: {p}")

    ext = p.suffix.lower()
    if ext == ".doc":
        raise DocumentLoadError(
            "Legacy binary .doc format is not supported. Please save as .docx or .txt."
        )
    if ext == ".docx":
        text = _extract_docx_text(p)
    elif ext == ".pdf":
        text = _extract_pdf_text(p)
    elif ext in (".html", ".htm", ".xhtml"):
        html_raw = _read_text_with_fallback(p)
        text = extract_text_from_html(html_raw)
    else:
        text = _read_text_with_fallback(p)

    if not text.strip():
        raise DocumentLoadError(f"Document '{p.name}' contains no extractable text.")
    return text


def is_google_docs_url(url: str) -> bool:
    """Return True if the URL points to Google Docs."""
    parsed = urllib.parse.urlparse((url or "").strip())
    return parsed.scheme in ("http", "https") and "docs.google.com" in parsed.netloc.lower()


def extract_google_doc_info(url: str) -> tuple[Optional[str], bool]:
    """Return (doc_id_or_pub_id, is_published_web_url) for a Google Docs URL."""
    clean = (url or "").strip()
    pub_match = _GOOGLE_DOC_PUB_RE.match(clean)
    if pub_match:
        return pub_match.group(1), True
    doc_match = _GOOGLE_DOC_ID_RE.match(clean)
    if doc_match:
        return doc_match.group(1), False
    return None, False


def _looks_like_google_access_blocked(final_url: str, content_type: str, body_text: str) -> bool:
    """Detect whether Google redirected to sign-in or returned an access-denied HTML page."""
    lower_url = (final_url or "").lower()
    if "accounts.google.com" in lower_url or "servicelogin" in lower_url:
        return True
    if "text/html" in (content_type or "").lower():
        sample = (body_text or "")[:4000].lower()
        markers = (
            "accounts.google.com",
            "servicelogin",
            "you need access",
            "request access",
            "sign in",
            "docs-drivestore",
            "access denied",
        )
        if any(m in sample for m in markers):
            return True
    return False


def _decode_http_bytes(raw: bytes, headers) -> str:
    charset = None
    if headers is not None and hasattr(headers, "get_content_charset"):
        charset = headers.get_content_charset()
    for enc in ([charset] if charset else []) + ["utf-8-sig", "utf-8", "cp874", "cp1252", "latin-1"]:
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", errors="replace")


def load_document_from_url(url: str, timeout: int = 20) -> tuple[str, str]:
    """
    Fetch and extract text from a Google Docs link or general HTTP/HTTPS web page.

    Returns (extracted_text, display_label).
    Raises GoogleDocsAccessError if a Google Docs link is restricted/missing/invalid.
    Raises DocumentLoadError for other network or parsing failures.
    """
    clean_url = (url or "").strip()
    parsed = urllib.parse.urlparse(clean_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise GoogleDocsAccessError("invalid_url", "Please enter a valid http:// or https:// URL.")

    if is_google_docs_url(clean_url):
        doc_id, is_pub = extract_google_doc_info(clean_url)
        if not doc_id:
            raise GoogleDocsAccessError(
                "invalid_url",
                "Could not find a Google Docs document ID in this URL.",
            )

        if is_pub:
            fetch_url = f"https://docs.google.com/document/d/e/{doc_id}/pub"
        else:
            fetch_url = f"https://docs.google.com/document/d/{doc_id}/export?format=txt"

        req = urllib.request.Request(fetch_url, headers={"User-Agent": _USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                final_url = resp.geturl()
                content_type = resp.headers.get("Content-Type", "")
                raw = resp.read()
                body = _decode_http_bytes(raw, resp.headers)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise GoogleDocsAccessError("restricted", f"HTTP {e.code}") from e
            if e.code == 404:
                raise GoogleDocsAccessError("not_found", f"HTTP {e.code}") from e
            raise GoogleDocsAccessError("network", f"HTTP {e.code}: {e.reason}") from e
        except urllib.error.URLError as e:
            raise GoogleDocsAccessError("network", str(e.reason)) from e
        except Exception as e:
            raise GoogleDocsAccessError("network", str(e)) from e

        if _looks_like_google_access_blocked(final_url, content_type, body):
            raise GoogleDocsAccessError("restricted", "Google Docs permission required.")

        if is_pub or "text/html" in content_type.lower():
            text = extract_text_from_html(body, container_id="contents")
        else:
            text = _normalize_text(body)

        if not text:
            raise DocumentLoadError("The Google Docs document appears to be empty.")
        return text, f"Google Docs ({doc_id[:12]}...)"

    # General HTTP/HTTPS HTML or text page
    req = urllib.request.Request(clean_url, headers={"User-Agent": _USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            content_type = resp.headers.get("Content-Type", "").lower()
            raw = resp.read()
            body = _decode_http_bytes(raw, resp.headers)
    except urllib.error.HTTPError as e:
        raise DocumentLoadError(f"HTTP {e.code}: {e.reason}") from e
    except urllib.error.URLError as e:
        raise DocumentLoadError(f"Network error: {e.reason}") from e
    except Exception as e:
        raise DocumentLoadError(str(e)) from e

    if "html" in content_type or "<html" in body[:500].lower():
        text = extract_text_from_html(body)
    else:
        text = _normalize_text(body)

    if not text:
        raise DocumentLoadError("No readable text found at the provided URL.")
    return text, parsed.netloc


# ========================================================================
# GEMVOX v1.2.3 - PAGE-AWARE DOCUMENT MODEL & GEMINI MULTIMODAL OCR
# ========================================================================

OCR_FALLBACK_MODELS = (
    "gemini-2.5-flash",
    "gemini-2.0-flash",
)


@dataclass
class DocumentPage:
    """Represents a single page inside a structured document."""
    page_number: int  # 1-based page number
    text: str
    paragraphs: list[str] = field(default_factory=list)
    ocr_used: bool = False

    def __post_init__(self):
        if not self.paragraphs and self.text:
            self.paragraphs = split_into_paragraphs(self.text)


@dataclass
class DocumentModel:
    """Page- and paragraph-aware document container for Live Document Reader."""
    title: str
    source: str
    pages: list[DocumentPage] = field(default_factory=list)

    @property
    def page_count(self) -> int:
        return len(self.pages)

    @property
    def total_paragraphs(self) -> int:
        return sum(len(p.paragraphs) for p in self.pages)

    @property
    def ocr_page_count(self) -> int:
        return sum(1 for p in self.pages if p.ocr_used)

    @property
    def full_text(self) -> str:
        parts: list[str] = []
        for p in self.pages:
            if len(self.pages) > 1:
                parts.append(f"--- Page {p.page_number} ---\n{p.text}")
            else:
                parts.append(p.text)
        return "\n\n".join(parts).strip()

    def get_page(self, page_index: int) -> Optional[DocumentPage]:
        if 0 <= page_index < len(self.pages):
            return self.pages[page_index]
        return None

    def get_page_range_text(self, start_page: int, end_page: int) -> str:
        """Return combined text for 1-based inclusive page range [start_page, end_page]."""
        selected = [
            p for p in self.pages
            if start_page <= p.page_number <= end_page
        ]
        if not selected:
            return ""
        return "\n\n".join(p.text for p in selected if p.text).strip()


def split_into_paragraphs(text: str, max_para_chars: int = 900) -> list[str]:
    """
    Split normalized page text into clean, readable paragraphs for live playback.
    Splits by blank lines first, then breaks oversized blocks at sentence boundaries.
    """
    cleaned = _normalize_text(text)
    if not cleaned:
        return []

    raw_blocks = [b.strip() for b in re.split(r"\n\s*\n+", cleaned) if b.strip()]
    if len(raw_blocks) == 1 and "\n" in raw_blocks[0] and len(raw_blocks[0]) > max_para_chars:
        raw_blocks = [ln.strip() for ln in raw_blocks[0].split("\n") if ln.strip()]

    paragraphs: list[str] = []
    for block in raw_blocks:
        # Collapse single line wraps inside a paragraph into spaces for smoother TTS
        compact = re.sub(r"\s*\n\s*", " ", block).strip()
        if not compact:
            continue
        if len(compact) <= max_para_chars:
            paragraphs.append(compact)
            continue

        # Split oversized paragraphs at sentence boundaries
        sentences = [s.strip() for s in re.split(r"(?<=[.!?。！？])\s+", compact) if s.strip()]
        buf = ""
        for sent in sentences:
            if not buf:
                buf = sent
            elif len(buf) + 1 + len(sent) <= max_para_chars:
                buf = f"{buf} {sent}"
            else:
                paragraphs.append(buf)
                buf = sent
        if buf:
            # Final safeguard if a single sentence has no punctuation (e.g. long Thai block)
            while len(buf) > max_para_chars:
                cut = buf.rfind(" ", max_para_chars // 2, max_para_chars + 1)
                if cut <= 0:
                    cut = max_para_chars
                head = buf[:cut].strip()
                if head:
                    paragraphs.append(head)
                buf = buf[cut:].strip()
            if buf:
                paragraphs.append(buf)

    return paragraphs


def parse_page_range(range_str: str, total_pages: int) -> tuple[int, int]:
    """
    Parse a 1-based page range string like '1-5', '3', '2-', '-4', or ''.
    Returns clamped (start_page, end_page) inclusive, 1-based.
    """
    total = max(1, int(total_pages))
    raw = (range_str or "").strip()
    if not raw:
        return 1, total

    m = re.match(r"^(\d*)\s*-\s*(\d*)$", raw)
    if m:
        s_str, e_str = m.group(1), m.group(2)
        start = int(s_str) if s_str else 1
        end = int(e_str) if e_str else total
    elif raw.isdigit():
        start = end = int(raw)
    else:
        raise DocumentLoadError(
            f"Invalid page range '{raw}'. Use formats like '1-5', '3', or leave blank for all pages."
        )

    start = max(1, min(total, start))
    end = max(start, min(total, end))
    return start, end


def ocr_image_bytes_with_gemini(
    image_bytes: bytes,
    mime_type: str = "image/png",
    page_hint: str = "",
) -> str:
    """
    Transcribe text from an image or rendered scanned PDF page using Gemini Multimodal OCR.
    Preserves original language (Thai, English, etc.) and reading order without commentary.
    """
    if not image_bytes:
        raise DocumentLoadError("Image data is empty for OCR.")

    try:
        from google.genai import types
        from gemvox.core.client import client_manager
    except Exception as e:
        raise DocumentLoadError(f"Gemini SDK unavailable for OCR: {e}") from e

    client = client_manager.get_client()
    prompt = (
        "Extract and transcribe all readable text from this document image accurately "
        "in natural reading order. Preserve headings, paragraphs, and lists. "
        "Keep the exact original language (e.g., Thai, English, etc.). "
        "Output ONLY the extracted text without any introductory or closing commentary."
    )
    if page_hint:
        prompt += f" ({page_hint})"

    image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
    last_err: Optional[Exception] = None

    for model_id in OCR_FALLBACK_MODELS:
        try:
            resp = client.models.generate_content(
                model=model_id,
                contents=[prompt, image_part],
            )
            extracted = _normalize_text(getattr(resp, "text", "") or "")
            if extracted:
                return extracted
        except Exception as e:
            last_err = e
            continue

    if last_err is not None:
        raise DocumentLoadError(f"Gemini OCR failed: {last_err}") from last_err
    raise DocumentLoadError("Gemini OCR did not detect any readable text in the image.")


def _render_pdf_page_to_png_bytes(path: Path, page_index: int, target_width: int = 1600) -> Optional[bytes]:
    """Render a PDF page to PNG bytes via PySide6.QtPdf.QPdfDocument for Gemini OCR."""
    try:
        from PySide6.QtCore import QBuffer, QIODevice, QSize
        from PySide6.QtPdf import QPdfDocument

        doc = QPdfDocument()
        if doc.load(str(path)) != QPdfDocument.Error.None_:
            return None
        if not (0 <= page_index < doc.pageCount()):
            return None

        pt_size = doc.pagePointSize(page_index)
        w = float(pt_size.width()) if pt_size.width() > 0 else 595.0
        h = float(pt_size.height()) if pt_size.height() > 0 else 842.0
        scale = target_width / w
        render_size = QSize(max(600, int(w * scale)), max(600, int(h * scale)))
        img = doc.render(page_index, render_size)
        if img.isNull():
            return None

        buf = QBuffer()
        buf.open(QIODevice.OpenModeFlag.WriteOnly)
        ok = img.save(buf, "PNG")
        buf.close()
        if not ok:
            return None
        return bytes(buf.data())
    except Exception:
        return None


def _paginate_plain_text(text: str, chars_per_page: int = 2800) -> list[DocumentPage]:
    """Split non-paginated text (TXT/HTML/DOCX/URL) into clean logical pages and paragraphs."""
    paras = split_into_paragraphs(text)
    if not paras:
        return []

    pages: list[DocumentPage] = []
    cur_paras: list[str] = []
    cur_len = 0

    for p in paras:
        if cur_paras and (cur_len + len(p) > chars_per_page):
            pages.append(DocumentPage(
                page_number=len(pages) + 1,
                text="\n\n".join(cur_paras),
                paragraphs=list(cur_paras),
                ocr_used=False,
            ))
            cur_paras = [p]
            cur_len = len(p)
        else:
            cur_paras.append(p)
            cur_len += len(p) + 2

    if cur_paras:
        pages.append(DocumentPage(
            page_number=len(pages) + 1,
            text="\n\n".join(cur_paras),
            paragraphs=list(cur_paras),
            ocr_used=False,
        ))
    return pages


def _load_structured_pdf(
    path: Path,
    enable_ocr: bool = True,
    page_range_str: str = "",
    progress_cb: Optional[Callable[[str], None]] = None,
) -> DocumentModel:
    """Extract PDF page-by-page with automatic Gemini OCR fallback for scanned pages."""
    raw_pages: list[str] = []
    total_pages = 0

    try:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        if reader.is_encrypted:
            try:
                if reader.decrypt("") == 0:
                    raise DocumentLoadError("PDF is password-protected / encrypted.")
            except DocumentLoadError:
                raise
            except Exception as e:
                raise DocumentLoadError("PDF is password-protected / encrypted.") from e

        total_pages = len(reader.pages)
        start_p, end_p = parse_page_range(page_range_str, total_pages)
        for idx in range(start_p - 1, end_p):
            txt = _normalize_text(reader.pages[idx].extract_text() or "")
            raw_pages.append(txt)
    except DocumentLoadError:
        raise
    except Exception:
        # Fallback to PySide6.QtPdf for page count & text
        try:
            from PySide6.QtPdf import QPdfDocument

            doc = QPdfDocument()
            if doc.load(str(path)) != QPdfDocument.Error.None_:
                raise DocumentLoadError("Failed to open PDF file.")
            total_pages = doc.pageCount()
            start_p, end_p = parse_page_range(page_range_str, total_pages)
            for idx in range(start_p - 1, end_p):
                sel = doc.getAllText(idx)
                txt = _normalize_text(sel.text() if sel else "")
                raw_pages.append(txt)
        except DocumentLoadError:
            raise
        except Exception as e:
            raise DocumentLoadError(f"Failed to read PDF file: {e}") from e

    if total_pages <= 0:
        raise DocumentLoadError("PDF file contains no pages.")

    start_p, end_p = parse_page_range(page_range_str, total_pages)
    doc_pages: list[DocumentPage] = []

    for offset, page_text in enumerate(raw_pages):
        page_num = start_p + offset
        ocr_used = False
        if len(page_text.strip()) < 15 and enable_ocr:
            if progress_cb:
                progress_cb(f"Running Gemini OCR on page {page_num}/{end_p}...")
            png_bytes = _render_pdf_page_to_png_bytes(path, page_num - 1)
            if png_bytes:
                try:
                    page_text = ocr_image_bytes_with_gemini(
                        png_bytes,
                        mime_type="image/png",
                        page_hint=f"Page {page_num} of {path.name}",
                    )
                    ocr_used = True
                except DocumentLoadError:
                    if not page_text:
                        page_text = ""

        if page_text.strip():
            doc_pages.append(DocumentPage(
                page_number=page_num,
                text=page_text,
                paragraphs=split_into_paragraphs(page_text),
                ocr_used=ocr_used,
            ))

    if not doc_pages:
        if enable_ocr:
            raise DocumentLoadError("No readable text found in PDF (even after OCR attempt).")
        raise DocumentLoadError(
            "No extractable text found in PDF (it may be a scanned image PDF). Enable Gemini OCR and try again."
        )

    return DocumentModel(title=path.name, source=str(path), pages=doc_pages)


def load_structured_document(
    path: Path | str,
    enable_ocr: bool = True,
    page_range_str: str = "",
    progress_cb: Optional[Callable[[str], None]] = None,
) -> DocumentModel:
    """
    Load a local document or image into a page- and paragraph-aware DocumentModel.
    Supports PDF (with per-page Gemini OCR fallback), images (via Gemini OCR),
    DOCX, HTML, TXT, MD, and script files.
    """
    p = Path(path)
    if not p.is_file():
        raise DocumentLoadError(f"File not found: {p}")

    ext = p.suffix.lower()
    if ext in SUPPORTED_IMAGE_EXTENSIONS:
        if not enable_ocr:
            raise DocumentLoadError("Image files require Gemini OCR to be enabled.")
        if progress_cb:
            progress_cb(f"Running Gemini OCR on {p.name}...")
        mime = _IMAGE_MIME_MAP.get(ext, "image/png")
        text = ocr_image_bytes_with_gemini(p.read_bytes(), mime_type=mime, page_hint=p.name)
        page = DocumentPage(page_number=1, text=text, paragraphs=split_into_paragraphs(text), ocr_used=True)
        return DocumentModel(title=p.name, source=str(p), pages=[page])

    if ext == ".pdf":
        return _load_structured_pdf(
            p,
            enable_ocr=enable_ocr,
            page_range_str=page_range_str,
            progress_cb=progress_cb,
        )

    # All other supported document formats
    text = load_document_from_file(p)
    pages = _paginate_plain_text(text)
    if page_range_str.strip() and pages:
        start_p, end_p = parse_page_range(page_range_str, len(pages))
        pages = [pg for pg in pages if start_p <= pg.page_number <= end_p]
    if not pages:
        raise DocumentLoadError(f"Document '{p.name}' contains no readable text.")
    return DocumentModel(title=p.name, source=str(p), pages=pages)


def load_structured_document_from_url(url: str, timeout: int = 20) -> DocumentModel:
    """Fetch a Google Docs link or web page and wrap it as a DocumentModel."""
    text, label = load_document_from_url(url, timeout=timeout)
    pages = _paginate_plain_text(text)
    if not pages:
        raise DocumentLoadError("No readable text found at the provided URL.")
    return DocumentModel(title=label, source=url.strip(), pages=pages)
