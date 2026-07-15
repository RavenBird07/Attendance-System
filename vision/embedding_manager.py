"""
vision/embedding_manager.py — Persist and retrieve face embeddings.
"""
import pickle
import logging
import numpy as np
from pathlib import Path
import config

logger = logging.getLogger(__name__)

# Structure stored on disk:
#   { name: [embedding_array, ...] }
EmbeddingsDict = dict[str, list[np.ndarray]]


class EmbeddingManager:
    """Load, store, and query face embeddings."""

    def __init__(self, path: Path = config.EMBEDDINGS_FILE):
        self._path = path
        self._data: EmbeddingsDict = {}
        self.load()

    # ── Persistence ────────────────────────────────────────────────────

    def load(self):
        if self._path.exists():
            try:
                with open(self._path, "rb") as f:
                    self._data = pickle.load(f)
                logger.info("Loaded embeddings for %d person(s).", len(self._data))
            except Exception as exc:
                logger.error("Could not load embeddings: %s", exc)
                self._data = {}
        else:
            self._data = {}

    def save(self):
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._path, "wb") as f:
                pickle.dump(self._data, f)
            logger.info("Embeddings saved.")
        except Exception as exc:
            logger.error("Could not save embeddings: %s", exc)

    # ── CRUD ───────────────────────────────────────────────────────────

    def add(self, name: str, embedding: np.ndarray):
        """Add one embedding for a person (multiple allowed)."""
        name = name.strip()
        if name not in self._data:
            self._data[name] = []
        self._data[name].append(embedding)
        self.save()
        logger.info("Embedding added for '%s'. Total: %d", name, len(self._data[name]))

    def get_all(self) -> EmbeddingsDict:
        return self._data

    def names(self) -> list[str]:
        return list(self._data.keys())

    def is_empty(self) -> bool:
        return len(self._data) == 0
