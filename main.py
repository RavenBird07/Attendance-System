"""
main.py — Entry point for the Face Attendance System.
"""
import logging
import sys
import os

# Make sure the project root is on sys.path
sys.path.insert(0, os.path.dirname(__file__))

import config

# ── Logging setup ──────────────────────────────────────────────────────
logging.basicConfig(
    level=config.LOG_LEVEL,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(config.LOGS_DIR / "app.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("main")


def main():
    logger.info("=== Face Attendance System starting ===")

    # ── InsightFace ────────────────────────────────────────────────────
    from vision.detector import FaceDetector
    detector = FaceDetector()
    try:
        detector.load()
    except Exception as exc:
        logger.error("Failed to load InsightFace model: %s", exc)
        print(f"\n[ERROR] Could not load InsightFace model: {exc}")
        print("Make sure you have internet access for the first-time model download.\n")
        sys.exit(1)

    # ── Embedding manager ──────────────────────────────────────────────
    from vision.embedding_manager import EmbeddingManager
    emb_mgr = EmbeddingManager()
    logger.info("Known persons: %s", emb_mgr.names())

    # ── GUI ────────────────────────────────────────────────────────────
    import customtkinter as ctk
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    from gui.main_window import MainWindow
    app = MainWindow(detector=detector, embedding_manager=emb_mgr)
    app.start()
    logger.info("UI launched.")
    app.mainloop()

    logger.info("=== Application closed ===")


if __name__ == "__main__":
    main()
