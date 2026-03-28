/**
 * MoodTune — script.js
 * ─────────────────────
 * Handles:
 *  - Polling /detect_emotion every 2s
 *  - Dynamic UI updates (emotion badge, background, tracks)
 *  - YouTube iframe management
 *  - Emotion history chart (Chart.js)
 *  - Camera toggle
 *  - Toast notifications
 */

"use strict";

// ── Constants ────────────────────────────────────────────────────────────────
const API_BASE     = "http://localhost:5000";
const POLL_MS      = 2000;         // detection poll interval
const YT_BASE      = "https://www.youtube.com/embed/";
const YT_PARAMS    = "?autoplay=1&rel=0&modestbranding=1&color=white";

// Emoji map per emotion
const EMOTION_EMOJIS = {
  happy:    "😊",
  sad:      "😢",
  angry:    "😠",
  surprise: "😲",
  fear:     "😨",
  disgust:  "🤢",
  neutral:  "😐",
};

// ── State ────────────────────────────────────────────────────────────────────
let state = {
  currentEmotion:   null,
  prevEmotion:      null,
  tracks:           [],
  trackIndex:       0,
  isPlaying:        false,
  cameraOn:         true,
  historyData:      [],   // rolling array of emotion strings
  chart:            null,
  pollTimer:        null,
};

// ── DOM refs ─────────────────────────────────────────────────────────────────
const $ = id => document.getElementById(id);
const dom = {
  statusDot:       $("status-dot"),
  statusText:      $("status-text"),
  emotionName:     $("emotion-name"),
  emotionEmoji:    $("emotion-emoji"),
  confBar:         $("conf-bar"),
  confText:        $("conf-text"),
  noFaceTag:       $("no-face-tag"),
  emotionBadge:    $("emotion-badge"),
  genrePill:       $("genre-pill"),
  moodDesc:        $("mood-description"),
  ytPlayer:        $("yt-player"),
  ytPlaceholder:   $("yt-placeholder"),
  trackList:       $("track-list"),
  trackCount:      $("track-count"),
  playIcon:        $("play-icon"),
  pauseIcon:       $("pause-icon"),
  camFeed:         $("cam-feed"),
  camOffOverlay:   $("cam-off-overlay"),
  toggleCam:       $("toggle-cam"),
  toast:           $("toast"),
  loadingOverlay:  $("loading-overlay"),
  body:            document.body,
};

// ── Init ─────────────────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  initChart();
  startCamera();            // activate camera on backend
  hideLoading(1200);
  startPolling();
});

// ── Camera ───────────────────────────────────────────────────────────────────
async function startCamera() {
  try {
    await fetch(`${API_BASE}/camera/on`, { method: "POST" });
    state.cameraOn = true;
    updateCamUI();
  } catch (e) {
    console.warn("Could not start camera:", e);
  }
}

window.toggleCamera = async function () {
  if (state.cameraOn) {
    await fetch(`${API_BASE}/camera/off`, { method: "POST" });
    state.cameraOn = false;
  } else {
    await fetch(`${API_BASE}/camera/on`, { method: "POST" });
    state.cameraOn = true;
    // Refresh MJPEG stream
    dom.camFeed.src = `${API_BASE}/video_feed?t=${Date.now()}`;
  }
  updateCamUI();
};

function updateCamUI() {
  if (state.cameraOn) {
    dom.camOffOverlay.classList.add("hidden");
    dom.camFeed.style.opacity = "1";
  } else {
    dom.camOffOverlay.classList.remove("hidden");
    dom.camFeed.style.opacity = "0.15";
  }
}

// ── Polling Loop ─────────────────────────────────────────────────────────────
function startPolling() {
  poll();
  state.pollTimer = setInterval(poll, POLL_MS);
}

async function poll() {
  try {
    const res = await fetch(`${API_BASE}/detect_emotion`);
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    handleDetectionData(data);
  } catch (err) {
    setStatus("error", "Backend offline");
  }
}

// ── Handle incoming data ─────────────────────────────────────────────────────
function handleDetectionData(data) {
  const { emotion, confidence, face_detected, camera_active, history, recommendations } = data;

  // Status indicator
  if (!camera_active) {
    setStatus("off", "Camera off");
  } else if (!face_detected) {
    setStatus("no-face", "No face detected");
  } else {
    setStatus("live", `Live · ${emotion}`);
  }

  // Update confidence bar
  dom.confBar.style.width = `${confidence}%`;
  dom.confText.textContent = `${confidence}%`;

  // Show/hide "no face" tag
  dom.noFaceTag.classList.toggle("hidden", face_detected || !camera_active);

  // Emotion emoji + name
  dom.emotionEmoji.textContent = EMOTION_EMOJIS[emotion] || "🎭";
  dom.emotionName.textContent  = capitalize(emotion);

  // ── If emotion changed → update everything ────────────────────────────────
  if (emotion !== state.currentEmotion) {
    state.prevEmotion    = state.currentEmotion;
    state.currentEmotion = emotion;
    applyEmotionTheme(emotion);
    updateMusicPanel(emotion, recommendations);
    if (state.prevEmotion !== null) showToast(`Mood shifted → ${capitalize(emotion)}`);
  }

  // History chart
  if (history && history.length) {
    updateChart(history);
  }
}

// ── Emotion Theme ─────────────────────────────────────────────────────────────
const EMOTION_CLASSES = ["emo-happy","emo-sad","emo-angry","emo-neutral","emo-surprise","emo-fear","emo-disgust"];

function applyEmotionTheme(emotion) {
  EMOTION_CLASSES.forEach(c => dom.body.classList.remove(c));
  dom.body.classList.add(`emo-${emotion}`);
}

// ── Music Panel ───────────────────────────────────────────────────────────────
function updateMusicPanel(emotion, rec) {
  if (!rec) return;

  // Genre pill + description
  dom.genrePill.textContent = rec.genre;
  fadeText(dom.moodDesc, rec.description);

  // Store tracks, reset index
  state.tracks     = rec.tracks || [];
  state.trackIndex = 0;

  renderTrackList();
  playTrack(0);
}

function renderTrackList() {
  dom.trackList.innerHTML = "";
  dom.trackCount.textContent = `${state.tracks.length} track${state.tracks.length !== 1 ? "s" : ""}`;

  if (!state.tracks.length) {
    dom.trackList.innerHTML = `<li class="track-placeholder">No tracks for this mood.</li>`;
    return;
  }

  state.tracks.forEach((t, i) => {
    const li = document.createElement("li");
    li.className = "track-item" + (i === state.trackIndex ? " active" : "");
    li.style.animationDelay = `${i * 0.05}s`;
    li.innerHTML = `
      <span class="track-num">${i + 1}</span>
      <div class="track-meta">
        <div class="track-title">${escHtml(t.title)}</div>
        <div class="track-artist">${escHtml(t.artist)}</div>
      </div>
      <span class="track-dur">${escHtml(t.dur)}</span>
    `;
    li.addEventListener("click", () => {
      state.trackIndex = i;
      renderTrackList();
      playTrack(i);
    });
    dom.trackList.appendChild(li);
  });
}

// ── YouTube Player ────────────────────────────────────────────────────────────
function playTrack(index) {
  if (!state.tracks.length) return;
  index = ((index % state.tracks.length) + state.tracks.length) % state.tracks.length;
  state.trackIndex = index;

  const track = state.tracks[index];
  if (!track) return;

  dom.ytPlaceholder.classList.add("hidden");
  dom.ytPlayer.src = `${YT_BASE}${track.id}${YT_PARAMS}`;
  state.isPlaying = true;
  syncPlayBtn();

  // Highlight active track
  document.querySelectorAll(".track-item").forEach((el, i) => {
    el.classList.toggle("active", i === index);
  });
}

window.togglePlay = function () {
  if (state.isPlaying) {
    // Pause: set src to empty temporarily
    dom.ytPlayer.src = "";
    state.isPlaying = false;
  } else {
    playTrack(state.trackIndex);
  }
  syncPlayBtn();
};

window.nextTrack = function () {
  state.trackIndex = (state.trackIndex + 1) % state.tracks.length;
  renderTrackList();
  playTrack(state.trackIndex);
};

window.prevTrack = function () {
  state.trackIndex = (state.trackIndex - 1 + state.tracks.length) % state.tracks.length;
  renderTrackList();
  playTrack(state.trackIndex);
};

function syncPlayBtn() {
  dom.playIcon.classList.toggle("hidden", state.isPlaying);
  dom.pauseIcon.classList.toggle("hidden", !state.isPlaying);
}

// ── Emotion History Chart ─────────────────────────────────────────────────────
const CHART_COLORS = {
  happy:    "#fbbf24",
  sad:      "#60a5fa",
  angry:    "#ef4444",
  neutral:  "#94a3b8",
  surprise: "#22d3ee",
  fear:     "#4ade80",
  disgust:  "#a78bfa",
};
const EMOTION_NUM = {
  happy:1, sad:2, angry:3, neutral:4, surprise:5, fear:6, disgust:7
};

function initChart() {
  const ctx = document.getElementById("historyChart").getContext("2d");
  state.chart = new Chart(ctx, {
    type: "line",
    data: {
      labels: Array.from({length:10}, (_,i) => i+1),
      datasets: [{
        data: new Array(10).fill(null),
        borderColor: "#a78bfa",
        backgroundColor: "rgba(167,139,250,0.1)",
        pointBackgroundColor: [],
        pointRadius: 5,
        pointHoverRadius: 7,
        borderWidth: 2,
        tension: 0.4,
        fill: true,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 400 },
      scales: {
        x: { display: false },
        y: {
          min: 0, max: 8,
          display: false,
          ticks: { stepSize: 1 },
        },
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => {
              const val = ctx.raw;
              const emo = Object.keys(EMOTION_NUM).find(k => EMOTION_NUM[k] === val);
              return emo ? capitalize(emo) : "";
            },
          },
          backgroundColor: "rgba(10,10,30,0.9)",
          borderColor: "rgba(255,255,255,0.1)",
          borderWidth: 1,
        },
      },
    },
  });
}

function updateChart(history) {
  if (!state.chart) return;
  const padded = new Array(10).fill(null);
  const data   = history.map(e => EMOTION_NUM[e] || 4);
  const colors = history.map(e => CHART_COLORS[e] || "#94a3b8");

  data.forEach((v, i) => { padded[i] = v; });

  state.chart.data.datasets[0].data = padded;
  state.chart.data.datasets[0].pointBackgroundColor = colors;
  state.chart.data.datasets[0].borderColor = CHART_COLORS[state.currentEmotion] || "#a78bfa";
  state.chart.data.datasets[0].backgroundColor =
    (CHART_COLORS[state.currentEmotion] || "#a78bfa") + "22";
  state.chart.update("none");
}

// ── UI Helpers ────────────────────────────────────────────────────────────────
function setStatus(type, text) {
  dom.statusDot.className = "status-dot";
  if (type === "live")    dom.statusDot.classList.add("live");
  if (type === "error")   dom.statusDot.classList.add("error");
  if (type === "no-face") dom.statusDot.classList.add("no-face");
  dom.statusText.textContent = text;
}

function showToast(msg) {
  dom.toast.textContent = msg;
  dom.toast.classList.remove("hidden");
  setTimeout(() => dom.toast.classList.add("hidden"), 3000);
}

function hideLoading(delay = 800) {
  setTimeout(() => {
    dom.loadingOverlay.classList.add("fade-out");
    setTimeout(() => dom.loadingOverlay.style.display = "none", 700);
  }, delay);
}

function fadeText(el, text) {
  el.style.opacity = "0";
  setTimeout(() => {
    el.textContent = text;
    el.style.transition = "opacity 0.4s";
    el.style.opacity    = "1";
  }, 200);
}

function capitalize(str) {
  if (!str) return "";
  return str.charAt(0).toUpperCase() + str.slice(1);
}

function escHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// ── Camera toggle button ──────────────────────────────────────────────────────
dom.toggleCam.addEventListener("click", toggleCamera);
