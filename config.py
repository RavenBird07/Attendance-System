"""
config.py — Global constants for the Face Attendance System.
"""
import pathlib

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR       = pathlib.Path(__file__).parent.resolve()
STORAGE_DIR    = BASE_DIR / "storage"
FACES_DIR      = STORAGE_DIR / "faces"
EMBEDDINGS_DIR = STORAGE_DIR / "embeddings"
EXCEL_DIR      = STORAGE_DIR / "excel_data"
LOGS_DIR       = BASE_DIR / "logs"

EMBEDDINGS_FILE = EMBEDDINGS_DIR / "embeddings.pkl"

# Ensure directories always exist
for _d in (FACES_DIR, EMBEDDINGS_DIR, EXCEL_DIR, LOGS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ── InsightFace ────────────────────────────────────────────────────────
INSIGHTFACE_MODEL_NAME = "buffalo_l"        # accuracy / size balance
INSIGHTFACE_DET_SIZE   = (640, 640)
INSIGHTFACE_CTX_ID     = 0                  # 0 = CPU; GPU users set to GPU id

# ── Recognition ────────────────────────────────────────────────────────
SIMILARITY_THRESHOLD = 0.45   # cosine similarity; tune between 0.4-0.6

# ── Attendance ─────────────────────────────────────────────────────────
ATTENDANCE_COOLDOWN_SECONDS = 10   # ignore re-recognition within this window

# ── Camera ─────────────────────────────────────────────────────────────
CAMERA_INDEX        = 0
CAMERA_FRAME_WIDTH  = 640
CAMERA_FRAME_HEIGHT = 480
PROCESS_EVERY_N_FRAMES = 2    # skip frames for performance

# ── Blur Detection ─────────────────────────────────────────────────────
BLUR_THRESHOLD = 80.0          # Laplacian variance; below = blurry

# ── GUI ────────────────────────────────────────────────────────────────
APP_TITLE   = "Face Attendance System"
THEME_COLOR = "#1a73e8"        # primary blue

# ── Logging ────────────────────────────────────────────────────────────
import logging
LOG_LEVEL = logging.INFO
