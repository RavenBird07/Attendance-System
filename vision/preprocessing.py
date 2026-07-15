"""
vision/preprocessing.py — Image quality checks.
"""
import cv2
import numpy as np
import config


def is_blurry(frame: np.ndarray, threshold: float = config.BLUR_THRESHOLD) -> bool:
    """Return True if the frame is too blurry to use."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    variance = cv2.Laplacian(gray, cv2.CV_64F).var()
    return variance < threshold


def count_faces(faces) -> int:
    """Return the number of detected faces."""
    return len(faces) if faces is not None else 0
