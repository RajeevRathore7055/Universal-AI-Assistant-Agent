"""
Embedding service using a HuggingFace sentence-transformers model.

Model choice: sentence-transformers/all-MiniLM-L6-v2
  - Widely adopted, actively maintained, industry-standard baseline for
    semantic search / embeddings
  - Small (~80MB), fast on CPU — no GPU or paid API needed
  - Good quality-to-speed tradeoff for general-purpose semantic similarity

Not called by /chat today — this is the foundation for future RAG support
(semantic search over a knowledge base) as required by the project spec.
Only this file (and knowledge_service.py) need to change to add real RAG later.
"""

from functools import lru_cache
from typing import List

import numpy as np

from app.core.config import get_settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class EmbeddingService:
    def __init__(self):
        settings = get_settings()
        self._model_name = settings.embedding_model
        self._model = None  # lazy-loaded on first use

    def _load_model(self):
        if self._model is None:
            # Imported lazily so the app can start even before this is used —
            # sentence-transformers + torch are heavier deps.
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {self._model_name}")
            self._model = SentenceTransformer(self._model_name)
        return self._model

    def embed_text(self, text: str) -> List[float]:
        model = self._load_model()
        vector = model.encode(text, normalize_embeddings=True)
        return vector.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        model = self._load_model()
        vectors = model.encode(texts, normalize_embeddings=True)
        return vectors.tolist()

    @staticmethod
    def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        a, b = np.array(vec_a), np.array(vec_b)
        denom = (np.linalg.norm(a) * np.linalg.norm(b))
        if denom == 0:
            return 0.0
        return float(np.dot(a, b) / denom)


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()
