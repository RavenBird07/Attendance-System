"""
gui/add_person_window.py — Registration window for adding new faces.
"""
import threading
import logging
import cv2
import numpy as np
from PIL import Image
import customtkinter as ctk

from gui.popup import show_info, show_error
from gui.widgets import make_button, make_label
from vision.camera import Camera
from vision.preprocessing import is_blurry, count_faces
import config

logger = logging.getLogger(__name__)

PREVIEW_W, PREVIEW_H = 480, 360


class AddPersonWindow(ctk.CTkToplevel):
    """
    Registration window.
    Streams live camera preview; lets user type a name, capture,
    and save the face embedding + image.
    """

    def __init__(self, parent, detector, embedding_manager):
        super().__init__(parent)
        self.title("Register New Person")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._detector = detector
        self._emb_mgr  = embedding_manager
        self._camera    = Camera()
        self._running   = False
        self._captured_frame: np.ndarray | None = None
        self._captured_faces = None

        self._build_ui()
        self._start_camera()

    # ── UI ─────────────────────────────────────────────────────────────

    def _build_ui(self):
        self.configure(fg_color="#0f1923")
        pad = {"padx": 16, "pady": 8}

        # Title
        make_label(self, "Add New Person", font_size=18,
                   text_color="#1a73e8").pack(pady=(16, 4))

        # Preview canvas
        self._preview_label = ctk.CTkLabel(self, text="", width=PREVIEW_W, height=PREVIEW_H)
        self._preview_label.pack(**pad)

        # Status line
        self._status_var = ctk.StringVar(value="Position your face in the frame.")
        ctk.CTkLabel(self, textvariable=self._status_var,
                     font=ctk.CTkFont(size=12), text_color="#9aa0a6").pack()

        # Name entry
        name_frame = ctk.CTkFrame(self, fg_color="transparent")
        name_frame.pack(pady=6)
        make_label(name_frame, "Name:", font_size=13).pack(side="left", padx=(0, 8))
        self._name_entry = ctk.CTkEntry(name_frame, width=220, placeholder_text="Enter full name")
        self._name_entry.pack(side="left")

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=12)
        self._capture_btn = make_button(btn_frame, "📸 Capture", self._on_capture, width=130)
        self._capture_btn.pack(side="left", padx=8)
        self._save_btn = make_button(btn_frame, "💾 Save", self._on_save, width=130,
                                     fg_color="#34a853", hover_color="#1e7e34")
        self._save_btn.pack(side="left", padx=8)
        self._save_btn.configure(state="disabled")

    # ── Camera streaming ───────────────────────────────────────────────

    def _start_camera(self):
        if not self._camera.open():
            show_error("Camera Error", "Camera Not Available")
            return
        self._running = True
        threading.Thread(target=self._stream_loop, daemon=True).start()

    def _stream_loop(self):
        while self._running:
            ok, frame = self._camera.read()
            if not ok or frame is None:
                continue
            self._update_preview(frame)

    def _update_preview(self, frame: np.ndarray):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb).resize((PREVIEW_W, PREVIEW_H))
        ctk_img = ctk.CTkImage(light_image=img, size=(PREVIEW_W, PREVIEW_H))
        try:
            self._preview_label.configure(image=ctk_img)
            self._preview_label.image = ctk_img   # keep reference
        except Exception:
            pass

    # ── Capture ────────────────────────────────────────────────────────

    def _on_capture(self):
        ok, frame = self._camera.read()
        if not ok or frame is None:
            show_error("Capture Error", "Could not read camera frame.")
            return

        if is_blurry(frame):
            self._status_var.set("⚠ Image too blurry — please hold still.")
            show_error("Blurry Image", "Image Too Blurry — try again.")
            return

        faces = self._detector.detect(frame)
        n = count_faces(faces)
        if n == 0:
            self._status_var.set("⚠ No face detected.")
            show_error("No Face", "No Face Found")
            return
        if n > 1:
            self._status_var.set("⚠ Multiple faces detected.")
            show_error("Multiple Faces", "Multiple Faces Detected — only one allowed.")
            return

        self._captured_frame = frame.copy()
        self._captured_faces = faces
        self._status_var.set("✓ Face captured — enter a name and click Save.")
        self._save_btn.configure(state="normal")

    # ── Save ───────────────────────────────────────────────────────────

    def _on_save(self):
        name = self._name_entry.get().strip()
        if not name:
            show_error("Name Required", "Please Enter a Name")
            return

        face = self._captured_faces[0]
        embedding: np.ndarray = face.embedding

        # Save face image
        person_dir = config.FACES_DIR / name
        person_dir.mkdir(parents=True, exist_ok=True)
        import uuid
        img_path = person_dir / f"{uuid.uuid4().hex}.jpg"
        cv2.imwrite(str(img_path), self._captured_frame)

        # Save embedding
        self._emb_mgr.add(name, embedding)

        logger.info("Registered '%s'.", name)
        show_info("Registration Successful", f"✓ {name} Registered Successfully")
        self._status_var.set(f"'{name}' registered. You may capture another or close.")
        self._save_btn.configure(state="disabled")
        self._name_entry.delete(0, "end")
        self._captured_frame = None
        self._captured_faces = None

    # ── Close ──────────────────────────────────────────────────────────

    def _on_close(self):
        self._running = False
        self._camera.release()
        self.destroy()
