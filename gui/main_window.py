"""
gui/main_window.py — Main application window with live camera feed and recognition.
"""
import threading
import logging
import time
import cv2
import numpy as np
from PIL import Image
import customtkinter as ctk

from gui.add_person_window import AddPersonWindow
from gui.popup import show_info, show_error
from gui.widgets import make_button, make_label
from vision.camera import Camera
from vision.recognizer import FaceRecognizer
from vision.preprocessing import count_faces
from attendance.attendance import AttendanceManager
import config

logger = logging.getLogger(__name__)

FEED_W, FEED_H = 640, 480


class MainWindow(ctk.CTk):
    """
    Primary application window.
    Streams live camera, runs face recognition in a background thread,
    and records attendance.
    """

    def __init__(self, detector, embedding_manager):
        super().__init__()
        self.title(config.APP_TITLE)
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        ctk.set_appearance_mode("Dark")

        self._detector   = detector
        self._emb_mgr    = embedding_manager
        self._recognizer = FaceRecognizer(embedding_manager)
        self._attendance = AttendanceManager()
        self._camera     = Camera()
        self._running    = False
        self._frame_count = 0

        # Shared state between threads
        self._current_name: str | None = None
        self._current_score: float = 0.0
        self._bbox: list | None = None
        self._lock = threading.Lock()

        self._build_ui()

    # ── UI ─────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.configure(fg_color="#0f1923")

        # Top bar
        top_bar = ctk.CTkFrame(self, fg_color="#131d2b", height=52)
        top_bar.pack(fill="x", padx=0, pady=0)
        top_bar.pack_propagate(False)

        self._add_btn = make_button(
            top_bar, "➕ Add Person", self._open_registration,
            width=150, fg_color="#1a73e8", hover_color="#1557b0"
        )
        self._add_btn.pack(side="left", padx=12, pady=10)

        make_label(top_bar, config.APP_TITLE, font_size=16,
                   text_color="#e8eaed").pack(side="left", padx=20)

        # Feed
        feed_frame = ctk.CTkFrame(self, fg_color="#0f1923")
        feed_frame.pack(padx=16, pady=8)
        self._feed_label = ctk.CTkLabel(
            feed_frame, text="📷  No Camera Available",
            font=ctk.CTkFont(size=18), text_color="#5f6368",
            width=FEED_W, height=FEED_H, fg_color="#1a1a2e",
        )
        self._feed_label.pack()

        # Status bar
        status_frame = ctk.CTkFrame(self, fg_color="#131d2b", height=52)
        status_frame.pack(fill="x", padx=0, pady=0)
        status_frame.pack_propagate(False)
        self._status_var = ctk.StringVar(value="Starting camera …")
        ctk.CTkLabel(status_frame, textvariable=self._status_var,
                     font=ctk.CTkFont(size=14), text_color="#e8eaed"
                     ).pack(expand=True)

    # ── Camera + Recognition loop ───────────────────────────────────────

    def start(self):
        """Start camera and recognition loop. App continues even if camera fails."""
        cam_ok = self._camera.open()
        if not cam_ok:
            logger.warning("Camera unavailable at startup — running without feed.")
            self._status_var.set("❌ Camera Not Available — plug in camera and restart")
        else:
            self._status_var.set("Camera ready — scanning …")

        self._running = True
        threading.Thread(target=self._recognition_loop, daemon=True).start()
        self._schedule_ui_update()

    def _show_no_camera_placeholder(self):
        """Display a dark placeholder when no camera frame is available."""
        try:
            self._feed_label.configure(
                image=None,
                text="📷  No Camera Available\n\nPlug in a camera and restart",
                text_color="#5f6368",
            )
        except Exception:
            pass

    def _recognition_loop(self):
        """Background thread: reads frames, detects and recognises faces."""
        while self._running:
            ok, frame = self._camera.read()
            if not ok or frame is None:
                # No camera — show placeholder and sleep longer to avoid busy-wait
                self.after(0, self._show_no_camera_placeholder)
                time.sleep(1.0)
                continue

            self._frame_count += 1
            display_frame = frame.copy()

            # Run detection every N frames
            if self._frame_count % config.PROCESS_EVERY_N_FRAMES == 0:
                faces = self._detector.detect(frame)
                n = count_faces(faces)

                if n == 1:
                    face = faces[0]
                    emb  = face.embedding

                    name, score = self._recognizer.recognize(emb)

                    bbox_raw = face.bbox.astype(int).tolist()  # [x1,y1,x2,y2]

                    with self._lock:
                        self._current_name  = name
                        self._current_score = score
                        self._bbox          = bbox_raw

                    if name:
                        recorded = self._attendance.record(name)
                        if recorded:
                            import datetime
                            t = datetime.datetime.now().strftime("%I:%M %p")
                            self.after(0, lambda n=name, t=t: show_info(
                                "Attendance Marked",
                                f"✓ Attendance Marked\n{n} — {t}"
                            ))
                else:
                    with self._lock:
                        self._current_name  = None
                        self._current_score = 0.0
                        self._bbox          = None

            # Always draw onto display frame
            with self._lock:
                bbox  = self._bbox
                name  = self._current_name
                score = self._current_score

            if bbox:
                x1, y1, x2, y2 = bbox
                color = (34, 168, 83) if name else (234, 67, 53)
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), color, 2)
                label = f"{name} ({score:.2f})" if name else "Unknown"
                cv2.putText(display_frame, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            self._post_frame(display_frame)

    def _post_frame(self, frame: np.ndarray):
        """Convert BGR frame to CTkImage and schedule UI update."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((FEED_W, FEED_H))
        ctk_img = ctk.CTkImage(light_image=img, size=(FEED_W, FEED_H))
        self.after(0, self._apply_frame, ctk_img)

    def _apply_frame(self, ctk_img):
        try:
            self._feed_label.configure(image=ctk_img)
            self._feed_label.image = ctk_img
        except Exception:
            pass

    def _schedule_ui_update(self):
        """Update status label every 500 ms."""
        with self._lock:
            name  = self._current_name
            score = self._current_score

        if name:
            self._status_var.set(f"✓ Recognised: {name}  (score {score:.2f})")
        else:
            self._status_var.set("Scanning for faces …")

        if self._running:
            self.after(500, self._schedule_ui_update)

    # ── Registration ───────────────────────────────────────────────────

    def _open_registration(self):
        win = AddPersonWindow(self, self._detector, self._emb_mgr)
        win.grab_set()
        win.focus()

    # ── Close ──────────────────────────────────────────────────────────

    def _on_close(self):
        self._running = False
        self._camera.release()
        self.destroy()
