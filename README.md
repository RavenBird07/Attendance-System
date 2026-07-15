<div align="center">

# 🎯 Face Attendance System

**A fully offline, real-time face recognition attendance tracker built with Python**

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)](https://python.org)
[![InsightFace](https://img.shields.io/badge/InsightFace-buffalo__l-orange)](https://github.com/deepinsight/insightface)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.10%2B-green?logo=opencv)](https://opencv.org)
[![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-purple)](https://github.com/TomSchimansky/CustomTkinter)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

> Open the camera → detect the face → mark attendance → save to Excel. Fully offline, no cloud required.

</div>

---

## ✨ Features

| Feature | Description |
|---|---|
| 📷 **Live Camera Feed** | Real-time face detection with bounding boxes |
| 🧠 **Face Recognition** | InsightFace + cosine similarity (512-dim embeddings) |
| ➕ **Easy Registration** | Add new users with a single click — no restart needed |
| 📊 **Excel Reports** | Auto-creates a daily `.xlsx` file with Name, Date, Time |
| 🔁 **Duplicate Guard** | 10-second cooldown prevents repeated entries |
| 🚫 **Quality Checks** | Rejects blurry frames, multiple faces, or empty names |
| 🛡️ **Fully Offline** | After first-time model download, zero internet needed |
| 🪟 **Modern UI** | Dark-themed CustomTkinter GUI |

---

## 🗂️ Project Structure

```
AttendanceSystem/
│
├── main.py                    # 🚀 Entry point
├── config.py                  # ⚙️  Global settings & paths
├── requirements.txt
│
├── gui/
│   ├── main_window.py         # Main window — live feed + recognition
│   ├── add_person_window.py   # Registration window
│   ├── popup.py               # Success / error popups
│   └── widgets.py             # Reusable styled buttons & labels
│
├── vision/
│   ├── camera.py              # Camera open / read / reconnect
│   ├── detector.py            # InsightFace face detection wrapper
│   ├── recognizer.py          # Cosine-similarity matching
│   ├── embedding_manager.py   # Load / save embeddings (.pkl)
│   └── preprocessing.py       # Blur detection, face count
│
├── attendance/
│   ├── attendance.py          # Orchestrator (checker + excel)
│   ├── excel_manager.py       # Daily .xlsx creator / appender
│   └── duplicate_checker.py   # 10-second cooldown guard
│
└── storage/
    ├── faces/                 # Saved face images per person
    ├── embeddings/            # embeddings.pkl
    └── excel_data/            # 2026-07-11.xlsx, 2026-07-12.xlsx …
```

---

## 🚀 Quick Start

### 1 — Clone & enter the project

```bash
git clone https://github.com/your-username/face-attendance-system.git
cd face-attendance-system/AttendanceSystem
```

### 2 — Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### 4 — Run

```bash
python main.py
```

> ⚠️ **First launch only:** InsightFace downloads ~300 MB of ONNX models automatically. After that the app runs fully offline.

---

## 🖥️ How to Use

### Register a New Person
1. Click **➕ Add Person** in the top-left corner
2. Enter the person's name
3. Click **📸 Capture** — make sure only one face is visible
4. Click **💾 Save** — done! No restart needed.

### Mark Attendance
- Stand in front of the camera
- The system detects and recognises your face automatically
- A popup confirms: **"✓ Attendance Marked — John — 10:25 AM"**
- The entry is written to `storage/excel_data/YYYY-MM-DD.xlsx`

### View Records
Open any file in `storage/excel_data/` — each file is a standard Excel spreadsheet:

| Name | Date | Time |
|---|---|---|
| John | 11-07-2026 | 10:25:31 |
| Mary | 11-07-2026 | 10:28:55 |

---

## ⚙️ Configuration (`config.py`)

| Parameter | Default | Description |
|---|---|---|
| `SIMILARITY_THRESHOLD` | `0.45` | Cosine similarity cutoff — lower = more lenient |
| `ATTENDANCE_COOLDOWN_SECONDS` | `10` | Seconds before the same person can be marked again |
| `PROCESS_EVERY_N_FRAMES` | `2` | Skip frames for better performance |
| `BLUR_THRESHOLD` | `80.0` | Laplacian variance — below this = image rejected |
| `CAMERA_INDEX` | `0` | Change if you have multiple webcams |

---

## 🧠 How It Works

```
Camera Frame
    │
    ▼
Face Detection (InsightFace det_10g.onnx)
    │
    ▼
Face Alignment + Feature Extraction (w600k_r50.onnx)
    │
    ▼
512-dimensional Embedding
    │
    ▼
Cosine Similarity vs. stored embeddings
    │
    ├─ Score ≥ 0.45 ──► Match found → mark attendance → Excel row
    │
    └─ Score < 0.45 ──► "Unknown face"
```

---

## 📦 Tech Stack

| Layer | Library |
|---|---|
| GUI | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) |
| Camera | [OpenCV](https://opencv.org) |
| Face AI | [InsightFace](https://github.com/deepinsight/insightface) |
| Runtime | [ONNX Runtime](https://onnxruntime.ai) |
| Excel | [OpenPyXL](https://openpyxl.readthedocs.io) |
| Images | [Pillow](https://pillow.readthedocs.io) |

---

## 🛡️ Error Handling

| Situation | Behaviour |
|---|---|
| Camera unavailable | App stays open with placeholder; retries every 5 s |
| No face detected | Shows "No Face Found" — ignored silently during recognition |
| Multiple faces | Rejects registration capture with a clear message |
| Blurry image | Rejects capture and prompts to retry |
| Excel file open | Logs error, skips write — does not crash |
| Duplicate within 10 s | Silently ignored — no repeated row |

---

## 🗺️ Roadmap

- [ ] User management (edit / delete registered persons)
- [ ] Attendance history viewer inside the app
- [ ] PDF & CSV export
- [ ] Liveness detection (anti-spoofing)
- [ ] Multi-camera support
- [ ] SQLite alongside Excel
- [ ] Auto-backup of attendance files

---

## 📄 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

<div align="center">

Made with ❤️ using Python · InsightFace · CustomTkinter

</div>
