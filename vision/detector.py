"""
vision/detector.py — Face detection via InsightFace.
"""
import logging
import numpy as np
import config
from insightface.app import FaceAnalysis

logger = logging.getLogger(__name__)


class FaceDetector:
    """
    Wraps insightface.app.FaceAnalysis.
    Provides detect(frame) → list of face objects.
    """

    def __init__(self):
        self._app = None

    def load(self):
        """Load the InsightFace model (downloads on first run)."""
        logger.info("Loading InsightFace model '%s' …", config.INSIGHTFACE_MODEL_NAME)
        self._app = FaceAnalysis(
            name=config.INSIGHTFACE_MODEL_NAME,
            providers=["CPUExecutionProvider"],
        )
        self._app.prepare(ctx_id=config.INSIGHTFACE_CTX_ID,
                          det_size=config.INSIGHTFACE_DET_SIZE)
        logger.info("InsightFace model loaded.")

    def detect(self, frame: np.ndarray):
        """
        Detect faces in a BGR frame.
        Returns a list of Face objects (each has .bbox, .embedding, .det_score).
        Returns [] on failure.
        """
        if self._app is None:
            logger.error("FaceDetector not loaded — call load() first.")
            return []
        try:
            rgb = frame[:, :, ::-1]   # BGR → RGB expected by InsightFace
            return self._app.get(rgb)
        except Exception as exc:
            logger.error("Detection error: %s", exc)
            return []
