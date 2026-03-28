"""
emotion_detector.py  —  Improved version
- Uses MTCNN for better face detection accuracy
- Lower confidence threshold so subtle emotions register
- Smoothing across last 5 frames (stops flickering to neutral)
"""

import cv2
import numpy as np
from collections import deque

try:
    from fer import FER
    _FER_AVAILABLE = True
except ImportError:
    _FER_AVAILABLE = False
    print("[emotion_detector] FER not installed — run: pip install fer")

EMOTION_COLORS = {
    "happy":    (0,   220, 120),
    "sad":      (220,  80,  80),
    "angry":    (0,    60, 255),
    "surprise": (0,   200, 255),
    "fear":     (180,   0, 180),
    "disgust":  (0,   180,  60),
    "neutral":  (160, 160, 160),
}

HAARCASCADE = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
SMOOTH_WINDOW = 5


class EmotionDetector:
    def __init__(self):
        if _FER_AVAILABLE:
            try:
                self.fer = FER(mtcnn=True)
                print("[EmotionDetector] mode=fer+mtcnn (best accuracy)")
            except Exception:
                self.fer = FER(mtcnn=False)
                print("[EmotionDetector] mode=fer+haarcascade")
            self._mode = "fer"
        else:
            self.face_cascade = cv2.CascadeClassifier(HAARCASCADE)
            self._mode = "fallback"
        self._history = deque(maxlen=SMOOTH_WINDOW)

    def detect(self, frame: np.ndarray):
        annotated = frame.copy()
        if self._mode == "fer":
            return self._detect_fer(frame, annotated)
        return self._detect_fallback(frame, annotated)

    def _detect_fer(self, frame, annotated):
        results = self.fer.detect_emotions(frame)
        if not results:
            self._draw_hint(annotated)
            return None, 0.0, annotated

        best = max(results, key=lambda r: r["box"][2] * r["box"][3])
        emotions = best["emotions"]
        filtered = {k: v for k, v in emotions.items() if v >= 0.15}
        if not filtered:
            filtered = emotions

        raw_emotion    = max(filtered, key=filtered.get)
        raw_confidence = filtered[raw_emotion]

        self._history.append(raw_emotion)
        smoothed = max(set(self._history), key=list(self._history).count)

        x, y, w, h = best["box"]
        color = EMOTION_COLORS.get(smoothed, (255, 255, 255))
        cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)
        self._draw_label(annotated, smoothed, raw_confidence, x, y, color)
        self._draw_bars(annotated, emotions)
        return smoothed, raw_confidence, annotated

    def _detect_fallback(self, frame, annotated):
        gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray  = cv2.equalizeHist(gray)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=4, minSize=(50, 50))
        if len(faces) == 0:
            self._draw_hint(annotated)
            return None, 0.0, annotated
        x, y, w, h = faces[0]
        color = EMOTION_COLORS["neutral"]
        cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)
        self._draw_label(annotated, "neutral", 0.5, x, y, color)
        return "neutral", 0.5, annotated

    @staticmethod
    def _draw_label(frame, emotion, conf, x, y, color):
        label = f"{emotion.upper()}  {conf*100:.0f}%"
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)
        ty = max(y - 10, th + 5)
        cv2.rectangle(frame, (x, ty - th - 6), (x + tw + 6, ty + 4), color, -1)
        cv2.putText(frame, label, (x + 3, ty),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 0), 2)

    @staticmethod
    def _draw_bars(frame, emotions):
        h, w = frame.shape[:2]
        bx, by = 10, h - 10
        for i, (emo, score) in enumerate(
            sorted(emotions.items(), key=lambda kv: -kv[1])):
            ry  = by - i * 16
            bw  = int(score * 120)
            col = EMOTION_COLORS.get(emo, (200, 200, 200))
            cv2.rectangle(frame, (bx, ry - 10), (bx + bw, ry), col, -1)
            cv2.putText(frame, f"{emo[:3]} {score:.0%}",
                        (bx + bw + 4, ry - 1),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, col, 1)

    @staticmethod
    def _draw_hint(frame):
        cv2.putText(frame, "Move closer  |  Better lighting",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (80, 80, 200), 2)
