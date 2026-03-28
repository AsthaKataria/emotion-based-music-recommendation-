"""
Emotion-Based Music Recommendation App
Backend: Flask + OpenCV + FER
"""

import cv2
import json
import time
import threading
import numpy as np
from flask import Flask, Response, jsonify, render_template, send_from_directory
from flask_cors import CORS
from emotion_detector import EmotionDetector
from music_mapper import get_recommendations

app = Flask(__name__)
CORS(app)

# ─── Global State ────────────────────────────────────────────────────────────
detector = EmotionDetector()
camera = None
camera_lock = threading.Lock()

current_state = {
    "emotion": "neutral",
    "confidence": 0.0,
    "history": [],
    "camera_active": False,
    "face_detected": False,
    "frame_timestamp": 0,
}


# ─── Camera Helpers ───────────────────────────────────────────────────────────
def get_camera():
    """Initialize camera (lazy, thread-safe)."""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            camera = cv2.VideoCapture(1)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            camera.set(cv2.CAP_PROP_FPS, 30)
    return camera


def release_camera():
    """Release camera resources."""
    global camera
    with camera_lock:
        if camera and camera.isOpened():
            camera.release()
            camera = None


def generate_frames():
    """Generator that yields annotated MJPEG frames for streaming."""
    cam = get_camera()
    while current_state["camera_active"]:
        success, frame = cam.read()
        if not success:
            break

        # Mirror the frame for natural feel
        frame = cv2.flip(frame, 1)

        # Run emotion detection every frame
        emotion, confidence, annotated = detector.detect(frame)

        # Update global state
        if emotion:
            current_state["emotion"] = emotion
            current_state["confidence"] = round(confidence * 100, 1)
            current_state["face_detected"] = True
            current_state["frame_timestamp"] = time.time()

            # Append to rolling history (last 10)
            history = current_state["history"]
            history.append(emotion)
            current_state["history"] = history[-10:]
        else:
            current_state["face_detected"] = False

        # Encode annotated frame to JPEG
        ret, buffer = cv2.imencode(
            ".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 80]
        )
        if not ret:
            continue

        frame_bytes = buffer.tobytes()
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )

    # If camera disabled, stream a black placeholder
    placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(
        placeholder,
        "Camera Off",
        (220, 250),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (80, 80, 80),
        2,
    )
    ret, buf = cv2.imencode(".jpg", placeholder)
    yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buf.tobytes() + b"\r\n")


# ─── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory("../frontend", "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("../frontend", filename)


@app.route("/video_feed")
def video_feed():
    """MJPEG stream endpoint."""
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


@app.route("/detect_emotion")
def detect_emotion():
    """Return current emotion state + music recommendations."""
    emotion = current_state["emotion"]
    recommendations = get_recommendations(emotion)

    return jsonify(
        {
            "emotion": emotion,
            "confidence": current_state["confidence"],
            "face_detected": current_state["face_detected"],
            "camera_active": current_state["camera_active"],
            "history": current_state["history"],
            "recommendations": recommendations,
            "timestamp": current_state["frame_timestamp"],
        }
    )


@app.route("/camera/on", methods=["POST"])
def camera_on():
    """Enable the webcam."""
    current_state["camera_active"] = True
    get_camera()
    return jsonify({"status": "ok", "camera_active": True})


@app.route("/camera/off", methods=["POST"])
def camera_off():
    """Disable the webcam."""
    current_state["camera_active"] = False
    current_state["face_detected"] = False
    release_camera()
    return jsonify({"status": "ok", "camera_active": False})


# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n🎵  Emotion Music App — Backend starting on http://localhost:5000\n")
    current_state["camera_active"] = True
    app.run(debug=True, threaded=True, host="0.0.0.0", port=5000)
