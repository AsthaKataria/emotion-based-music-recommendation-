# 🎵 MoodTune — Emotion-Based Music Recommendation App

> Real-time facial emotion detection that curates a personalised playlist for your current mood.

---

## ✨ Features

| Feature | Details |
|---|---|
| **7 Emotions** | Happy · Sad · Angry · Neutral · Surprise · Fear · Disgust |
| **Real-time detection** | Webcam → FER model → emotion every ~1s |
| **Music mapping** | Each emotion → curated YouTube playlist |
| **Reactive UI** | Background gradients, orbs, accent colours shift per mood |
| **History chart** | Last 10 detections visualised with Chart.js |
| **Camera toggle** | Turn webcam on/off without restarting |
| **No paid APIs** | 100% free — uses YouTube public embeds |

---

## 🗂️ Project Structure

```
emotion-music-app/
│
├── backend/
│   ├── app.py               # Flask server (MJPEG stream + REST API)
│   ├── emotion_detector.py  # FER wrapper + OpenCV annotator
│   └── music_mapper.py      # Emotion → playlist catalogue
│
├── frontend/
│   ├── index.html           # Main page (glassmorphism layout)
│   ├── style.css            # Dark theme + emotion-reactive styles
│   └── script.js            # Polling, YouTube player, Chart.js
│
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1 — Prerequisites

- Python **3.9 – 3.11** (TensorFlow 2.x requires this range)
- A working **webcam**
- Google Chrome or Firefox (for the frontend)

### 2 — Clone / Download

```bash
git clone https://github.com/yourname/emotion-music-app.git
cd emotion-music-app
```

### 3 — Create a virtual environment (recommended)

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 4 — Install dependencies

```bash
pip install -r requirements.txt
```

> ⚠️ TensorFlow can take a few minutes to install.  
> If you're on an Apple Silicon Mac, use `tensorflow-macos` and `tensorflow-metal` instead:
> ```bash
> pip install tensorflow-macos tensorflow-metal fer flask flask-cors opencv-python Pillow numpy
> ```

### 5 — Run the backend

```bash
cd backend
python app.py
```

You should see:

```
🎵  Emotion Music App — Backend starting on http://localhost:5000
[EmotionDetector] mode=fer
```

### 6 — Open the frontend

Open a **new terminal tab** (leave the backend running), then:

```bash
# Option A — just double-click index.html in your file manager, OR
# Option B — serve with Python (avoids CORS on some browsers):
cd frontend
python -m http.server 8080
```

Then navigate to **http://localhost:8080** in your browser.

> If you used Option A (file://) and see CORS errors, use Option B instead.

---

## 🔌 API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Serves `index.html` directly |
| `/video_feed` | GET | MJPEG live webcam stream |
| `/detect_emotion` | GET | Returns JSON with emotion, confidence, recommendations |
| `/camera/on` | POST | Activate webcam |
| `/camera/off` | POST | Stop webcam |

### Sample `/detect_emotion` response

```json
{
  "emotion": "happy",
  "confidence": 87.3,
  "face_detected": true,
  "camera_active": true,
  "history": ["neutral", "happy", "happy"],
  "recommendations": {
    "genre": "Upbeat & Pop",
    "description": "Bright, feel-good energy to match your smile ✨",
    "mood_emoji": "😊",
    "gradient": "linear-gradient(135deg, #f7971e 0%, #ffd200 50%, #ff6b6b 100%)",
    "bg_class": "bg-happy",
    "tracks": [
      { "id": "ZbZSe6N_BXs", "title": "Happy", "artist": "Pharrell Williams", "dur": "3:53" }
    ]
  }
}
```

---

## 🧠 How Emotion Detection Works

```
Webcam Frame
    │
    ▼
OpenCV flip (mirror effect)
    │
    ▼
FER library
  ├─ Haarcascade face detection
  └─ CNN (trained on FER2013 dataset)
        ↓
  Emotion scores (7 classes)
        ↓
  Dominant emotion + confidence
    │
    ▼
Flask JSON response → Frontend
```

The **FER2013** dataset contains 35,887 grayscale 48×48 facial images across 7 emotion categories. The pre-trained model bundled with the `fer` package achieves ~65% accuracy (human accuracy on this dataset is ~65–68%).

---

## 🎨 Emotion → Colour Map

| Emotion | Accent | Background vibe |
|---|---|---|
| Happy | Golden yellow | Warm amber/orange |
| Sad | Sky blue | Deep indigo/navy |
| Angry | Crimson red | Dark red/orange |
| Neutral | Slate grey | Cool dark purple |
| Surprise | Cyan | Teal/emerald |
| Fear | Emerald green | Forest green |
| Disgust | Violet | Purple/teal |

---

## 🎵 Adding Your Own Tracks

Edit `backend/music_mapper.py` → `EMOTION_CATALOG`.  
Each track needs:

```python
{"id": "YOUTUBE_VIDEO_ID", "title": "Song Title", "artist": "Artist Name", "dur": "3:45"}
```

The YouTube video ID is the part after `?v=` in a YouTube URL.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: fer` | Run `pip install fer` |
| Webcam not found | Check camera permissions; try `VideoCapture(1)` in `app.py` |
| Blank video feed | Allow browser camera access AND check `/video_feed` in browser |
| TF version conflict | Use Python 3.10 and `pip install tensorflow==2.16.1` |
| CORS errors | Serve frontend with `python -m http.server 8080` |
| Slow detection | Set `mtcnn=False` in `EmotionDetector()` (already default) |

---

## 📦 Dependencies

| Library | Purpose |
|---|---|
| Flask | REST API + MJPEG streaming |
| flask-cors | Cross-Origin support |
| opencv-python | Webcam capture + frame processing |
| fer | Pre-trained FER2013 CNN emotion model |
| tensorflow | DL backend for FER |
| numpy | Array operations |
| Pillow | Image utilities |

**Frontend (CDN, no install):**
- Chart.js 4.x — emotion history graph
- Google Fonts — Syne + DM Sans

---

## 📄 License

MIT — free to use, modify, and distribute.
