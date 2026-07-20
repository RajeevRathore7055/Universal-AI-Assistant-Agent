"""
Knowledge service — designed as the single integration point for future RAG.

Today: no-op (chat works purely off the LLM). The interface below is what
routers/chat.py would call once RAG is implemented, so wiring it in later
requires editing ONLY this file — not the frontend, not the API routes.

Future implementation sketch (not implemented yet, intentionally):
  - load_json_knowledge_base(path) / load_pdf(path) / load_text_file(path)
    to ingest documents
  - each chunk gets embedded via EmbeddingService and stored in a vector
    index (FAISS locally, or S3 + a hosted vector DB in production)
  - retrieve(query, top_k) embeds the query and returns the top_k most
    similar chunks via EmbeddingService.cosine_similarity
  - chat router would prepend retrieved chunks as context before calling
    LLMService.ask()
"""

from typing import List

from app.core.logging_config import get_logger

logger = get_logger(__name__)


class KnowledgeService:
    """
    Stub implementation. retrieve() always returns an empty list today,
    meaning /chat currently answers from the LLM's own knowledge only.
    """

    def __init__(self):
        self._is_enabled = False

    def is_enabled(self) -> bool:
        return self._is_enabled

    def retrieve(self, query: str, top_k: int = 3) -> List[str]:
        """Returns the top_k most relevant knowledge chunks for a query.
        Currently always empty — see module docstring for the RAG plan."""
        if not self._is_enabled:
            return []
        # Future: embed `query`, search the vector index, return matching chunks
        return []


_knowledge_service = KnowledgeService()


def get_knowledge_service() -> KnowledgeService:
    return _knowledge_service
