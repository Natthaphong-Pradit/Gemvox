"""
Document Q&A (Chat with Document), Summarization, and Translation Engine for Gemvox v1.2.3.
Supports scoping queries to either the current page or the entire document.
"""

from typing import List, Optional, Tuple

from gemvox.core.client import client_manager
from gemvox.core.document_loader import DocumentModel

QA_FALLBACK_MODELS: Tuple[str, ...] = (
    "gemini-2.5-flash",
    "gemini-2.0-flash",
)

MAX_CONTEXT_CHARS = 120000


class DocumentQAEngine:
    """Conversational Q&A, summarization, and translation over a loaded DocumentModel."""

    def __init__(self):
        self.history: List[Tuple[str, str]] = []

    def clear_history(self):
        self.history.clear()

    def build_context(
        self,
        doc: DocumentModel,
        scope: str = "page",
        page_index: int = 0,
        max_chars: int = MAX_CONTEXT_CHARS,
    ) -> Tuple[str, str]:
        """
        Return (context_text, scope_description) for 'page' or 'document' scope.
        """
        if not doc or not doc.pages:
            raise ValueError("No document is loaded.")

        if scope == "document":
            text = doc.full_text
            desc = f"Entire document '{doc.title}' ({doc.page_count} pages)"
        else:
            page = doc.get_page(page_index)
            if page is None:
                page = doc.pages[0]
            text = page.text
            desc = f"Page {page.page_number} of {doc.page_count} in '{doc.title}'"

        if len(text) > max_chars:
            text = text[:max_chars] + "\n\n[... document truncated to fit context limit ...]"
        return text, desc

    def _generate(self, prompt: str) -> str:
        client = client_manager.get_client()
        last_err: Optional[Exception] = None
        for model_id in QA_FALLBACK_MODELS:
            try:
                resp = client.models.generate_content(
                    model=model_id,
                    contents=prompt,
                )
                ans = (getattr(resp, "text", "") or "").strip()
                if ans:
                    return ans
            except Exception as e:
                last_err = e
                continue
        if last_err is not None:
            raise RuntimeError(f"Document Q&A request failed: {last_err}") from last_err
        raise RuntimeError("Model returned an empty response.")

    def ask(
        self,
        doc: DocumentModel,
        question: str,
        scope: str = "page",
        page_index: int = 0,
    ) -> str:
        q = (question or "").strip()
        if not q:
            raise ValueError("Please enter a question.")

        context_text, scope_desc = self.build_context(doc, scope=scope, page_index=page_index)
        history_block = ""
        if self.history:
            recent = self.history[-6:]
            lines = []
            for prev_q, prev_a in recent:
                lines.append(f"User: {prev_q}\nAssistant: {prev_a}")
            history_block = "\n\nPrevious conversation:\n" + "\n\n".join(lines)

        prompt = (
            "You are an accessible document reading assistant inside Gemvox. "
            "Answer the user's question accurately based on the provided document content. "
            "Respond in the same language as the user's question (e.g., Thai if asked in Thai, "
            "English if asked in English). Keep formatting clean and easy for screen readers to read "
            "(avoid unnecessary decorative symbols).\n\n"
            f"Document Scope: {scope_desc}\n"
            f"--- DOCUMENT CONTENT ---\n{context_text}\n--- END CONTENT ---"
            f"{history_block}\n\n"
            f"User Question: {q}\nAssistant:"
        )
        answer = self._generate(prompt)
        self.history.append((q, answer))
        return answer

    def summarize(
        self,
        doc: DocumentModel,
        scope: str = "page",
        page_index: int = 0,
        ui_language: str = "en",
    ) -> str:
        if ui_language == "th":
            q = "ช่วยสรุปใจความสำคัญของเนื้อหานี้ให้กระชับ เข้าใจง่าย และเป็นข้อๆ"
        else:
            q = "Please summarize the key points of this content clearly and concisely."
        return self.ask(doc, q, scope=scope, page_index=page_index)

    def translate(
        self,
        doc: DocumentModel,
        target_language: str = "Thai",
        scope: str = "page",
        page_index: int = 0,
    ) -> str:
        q = (
            f"Translate this content accurately and naturally into {target_language}. "
            "Preserve the original meaning and paragraph structure."
        )
        return self.ask(doc, q, scope=scope, page_index=page_index)
