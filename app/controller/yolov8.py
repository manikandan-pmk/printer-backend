import cv2
from ultralytics import YOLO
import threading
import time
import os
from typing import Generator
from collections import Counter

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, "app", "runs", "classify", "train", "weights", "best.pt")

# ── Detection Thresholds ──
CROP_SIZE       = 150
SWITCH_MIN_CONF = 0.75
BROKEN_CONF     = 0.90
HISTORY_SIZE    = 15
STABILITY_MIN   = 0.70
COOLDOWN_SEC    = 5

# ── Draw Helpers Constants ──
FONT      = cv2.FONT_HERSHEY_SIMPLEX
CLR_GOOD  = (0,   220,  80)
CLR_BAD   = (0,    40, 230)
CLR_NONE  = (140, 140, 140)
CLR_BOX   = (0,   220, 255)
CLR_BAR   = (0,   200, 255)

# ── Load model once at startup ──
classifier_model = YOLO(MODEL_PATH)

# ── Global Architecture State ──
camera_active      = False
camera_thread      = None
latest_frame_bytes = None

# ── Broken Alert State (polled by frontend) ──
broken_alert_pending   = False   # True = frontend hasn't acknowledged yet
broken_alert_timestamp = 0.0     # epoch seconds of last detection

# ── Locks ──
frame_lock      = threading.Lock()
alert_lock      = threading.Lock()
connection_lock = threading.Lock()
active_connections = 0


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def safe_crop(frame, cx, cy, half):
    h, w = frame.shape[:2]
    x1, y1 = max(0, cx - half), max(0, cy - half)
    x2, y2 = min(w, cx + half), min(h, cy + half)
    return frame[y1:y2, x1:x2], (x1, y1, x2, y2)


def majority_vote(history):
    if not history:
        return None, 0.0
    label, count = Counter(history).most_common(1)[0]
    return label, count / len(history)


def draw_ui(frame, box_coords, label, conf, stability):
    x1, y1, x2, y2 = box_coords

    cv2.rectangle(frame, (x1, y1), (x2, y2), CLR_BOX, 2)
    cv2.putText(frame, "Place switch here", (x1, y1 - 8), FONT, 0.45, CLR_BOX, 1)

    if label == "unknown":
        cv2.putText(frame, "NO SWITCH DETECTED", (20, 50), FONT, 0.85, CLR_NONE, 2)
        return

    color = CLR_GOOD if label == "good" else CLR_BAD
    cv2.putText(frame, f"{label.upper()}", (20, 52), FONT, 1.1, color, 3)
    cv2.putText(frame, f"conf {conf:.0%}", (20, 82), FONT, 0.55, color, 1)

    bx, by = 20, 96
    bw, bh = 200, 12
    filled = int(stability * bw)
    cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), (40, 40, 40), -1)
    cv2.rectangle(frame, (bx, by), (bx + filled, by + bh), CLR_BAR, -1)
    cv2.putText(frame, f"stability {stability:.0%}", (bx, by + bh + 14), FONT, 0.42, CLR_BAR, 1)

    if label == "broken" and conf >= BROKEN_CONF and stability >= STABILITY_MIN:
        cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), CLR_BAD, 6)
        cv2.putText(frame, "! ALERT", (frame.shape[1] - 140, 45), FONT, 1.0, CLR_BAD, 3)


# ─────────────────────────────────────────────
# BACKGROUND WORKER THREAD
# ─────────────────────────────────────────────
def camera_worker():
    global camera_active, latest_frame_bytes, broken_alert_pending, broken_alert_timestamp

    print("📷 Initializing camera hardware...")
    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_FPS, 30)
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))

    if not camera.isOpened():
        print("❌ Failed to open camera hardware!")
        camera_active = False
        return

    history        = []
    last_trigger_t = 0

    try:
        while camera_active:
            success, frame = camera.read()
            if not success:
                time.sleep(0.1)
                continue

            h, w   = frame.shape[:2]
            cx, cy = w // 2, h // 2

            crop, box = safe_crop(frame, cx, cy, CROP_SIZE)
            results   = classifier_model(crop, verbose=False)

            probs    = results[0].probs
            class_id = probs.top1
            conf     = float(probs.top1conf)
            label    = classifier_model.names[class_id]

            effective_label = label if conf >= SWITCH_MIN_CONF else "unknown"
            history.append(effective_label)
            if len(history) > HISTORY_SIZE:
                history.pop(0)

            stable_label, stability = majority_vote(history)

            draw_ui(frame, box, stable_label, conf, stability)

            # ── Trigger: set alert flag (frontend polls this) ──
            if (stable_label == "broken"
                    and conf       >= BROKEN_CONF
                    and stability  >= STABILITY_MIN
                    and time.time() - last_trigger_t > COOLDOWN_SEC):

                print("🚨 Broken switch detected!")
                last_trigger_t = time.time()

                with alert_lock:
                    broken_alert_pending   = True
                    broken_alert_timestamp = time.time()

            # ── Encode & share frame ──
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
            if ret:
                with frame_lock:
                    latest_frame_bytes = buffer.tobytes()

            time.sleep(0.01)

    finally:
        print("📷 Releasing camera hardware...")
        camera.release()
        with frame_lock:
            latest_frame_bytes = None


# ─────────────────────────────────────────────
# CAMERA CONTROL
# ─────────────────────────────────────────────
def start_camera():
    global camera_active, camera_thread
    with connection_lock:
        if camera_active:
            return {"status": "started", "message": "Camera stream already active"}
        if camera_thread is not None and camera_thread.is_alive():
            camera_thread.join(timeout=3.0)
        camera_active = True
        camera_thread = threading.Thread(target=camera_worker, daemon=True)
        camera_thread.start()
        return {"status": "started", "message": "Camera stream activated"}


def stop_camera():
    global camera_active
    camera_active = False
    return {"status": "stopped", "message": "Camera stream terminating"}


def get_camera_status():
    return {
        "active":             camera_active,
        "connections":        active_connections,
        "camera_initialized": camera_thread is not None and camera_thread.is_alive()
    }


# ─────────────────────────────────────────────
# BROKEN ALERT  (polled by frontend every ~1 s)
# ─────────────────────────────────────────────
def get_broken_alert():
    """
    Returns the current alert state and clears the pending flag so the
    same event is only delivered once.
    """
    global broken_alert_pending, broken_alert_timestamp
    with alert_lock:
        pending   = broken_alert_pending
        ts        = broken_alert_timestamp
        broken_alert_pending = False          # acknowledge / clear
    return {
        "broken_detected": pending,
        "detected_at":     ts
    }


# ─────────────────────────────────────────────
# VIDEO STREAM GENERATOR
# ─────────────────────────────────────────────
def generate_video_frames() -> Generator[bytes, None, None]:
    global active_connections, camera_active, latest_frame_bytes

    with connection_lock:
        active_connections += 1
        print(f"📹 New connection. Active: {active_connections}")

    if not camera_active:
        start_camera()

    try:
        while camera_active:
            frame_data = None
            with frame_lock:
                if latest_frame_bytes is not None:
                    frame_data = latest_frame_bytes

            if frame_data is not None:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_data + b'\r\n')
            else:
                time.sleep(0.1)
                continue

            time.sleep(0.033)

    finally:
        with connection_lock:
            active_connections -= 1
            print(f"📹 Connection closed. Active: {active_connections}")
            if active_connections == 0:
                stop_camera()