"""
vision/recognizer.py — Cosine-similarity face recognition.
"""
import logging
import numpy as np
import config
from vision.embedding_manager import EmbeddingManager

logger = logging.getLogger(__name__)


def _cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


class FaceRecognizer:
    """
    Compares a query embedding against all stored embeddings.
    Returns the best (name, score) match or (None, score) if below threshold.
    """

    def __init__(self, embedding_manager: EmbeddingManager):
        self._mgr = embedding_manager

    def recognize(self, query: np.ndarray,
                  threshold: float = config.SIMILARITY_THRESHOLD
                  ) -> tuple[str | None, float]:
        """
        Returns (name, best_score) if score ≥ threshold, else (None, best_score).
        """
        best_name: str | None = None
        best_score: float = -1.0

        for name, embeddings in self._mgr.get_all().items():
            for emb in embeddings:
                score = _cosine_similarity(query, emb)
                if score > best_score:
                    best_score = score
                    best_name = name

        if best_score >= threshold:
            logger.debug("Recognized '%s' (score=%.3f).", best_name, best_score)
            return best_name, best_score

        logger.debug("No match (best_score=%.3f, threshold=%.3f).", best_score, threshold)
        return None, best_score
