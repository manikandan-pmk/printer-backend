from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.controller.yolov8 import (
    generate_video_frames,
    start_camera,
    stop_camera,
    get_camera_status,
    get_broken_alert,          # ← new
)

router = APIRouter()


@router.get("/api/vision/live-feed")
async def live_video_feed():
    return StreamingResponse(
        generate_video_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@router.post("/api/vision/start-stream")
def start_stream():
    """Start the camera stream."""
    return start_camera()


@router.post("/api/vision/stop-stream")
def stop_stream():
    """Stop the camera stream."""
    return stop_camera()


@router.get("/api/vision/status")
def stream_status():
    """Get current stream status."""
    return get_camera_status()


@router.get("/api/vision/broken-alert")
def broken_alert():
    """
    Polled by the frontend (every ~1 s).
    Returns { broken_detected: bool, detected_at: float }.
    The pending flag is cleared after the first read so the popup
    only fires once per detection event.
    """
    return get_broken_alert()