"""
vision/camera.py — Camera interface with retry logic.
"""
import cv2
import logging
import time
import config

logger = logging.getLogger(__name__)

# How long to wait (seconds) before retrying after consecutive failures
RECONNECT_COOLDOWN = 5.0
MAX_CONSECUTIVE_FAILURES = 3


class Camera:
    """Wraps OpenCV VideoCapture with open/read/release helpers."""

    def __init__(self, index: int = config.CAMERA_INDEX):
        self.index = index
        self._cap: cv2.VideoCapture | None = None
        self._consecutive_failures: int = 0
        self._last_fail_time: float = 0.0
        self.unavailable: bool = False   # set True after MAX failures

    # ── Lifecycle ──────────────────────────────────────────────────────

    def open(self) -> bool:
        """Open the camera. Returns True on success."""
        self._cap = cv2.VideoCapture(self.index)
        if self._cap.isOpened():
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_FRAME_WIDTH)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_FRAME_HEIGHT)
            logger.info("Camera %d opened.", self.index)
            self._consecutive_failures = 0
            self.unavailable = False
            return True

        self._consecutive_failures += 1
        self._last_fail_time = time.time()
        if self._consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
            if not self.unavailable:
                logger.error(
                    "Camera %d unavailable after %d attempts — stopping retries.",
                    self.index, self._consecutive_failures,
                )
            self.unavailable = True
        else:
            logger.error("Failed to open camera %d (attempt %d).",
                         self.index, self._consecutive_failures)
        return False

    def read(self):
        """
        Read one frame.
        Returns (True, frame) or (False, None).
        Respects unavailability flag to avoid log spam.
        """
        # If marked unavailable, only retry after cooldown
        if self.unavailable:
            if time.time() - self._last_fail_time < RECONNECT_COOLDOWN:
                return False, None
            # Reset and try again after cooldown
            self.unavailable = False
            self._consecutive_failures = 0

        if self._cap is None or not self._cap.isOpened():
            if not self.open():
                return False, None

        ok, frame = self._cap.read()
        if not ok:
            logger.warning("Frame read failed — reconnecting.")
            self.release()
            time.sleep(0.3)
            if self.open():
                ok, frame = self._cap.read()
        return ok, frame if ok else None

    def release(self):
        """Release camera resource."""
        if self._cap and self._cap.isOpened():
            self._cap.release()
            logger.info("Camera %d released.", self.index)
        self._cap = None

    def is_open(self) -> bool:
        return self._cap is not None and self._cap.isOpened()

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *_):
        self.release()
