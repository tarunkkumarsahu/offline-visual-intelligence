"""Local-first phone/camera frame receiver and dataset sampler."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, StreamingResponse

from .imaging import InvalidJpegError, inspect_jpeg


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(os.environ.get("OVI_DATA_DIR", PROJECT_ROOT / "data")).expanduser().resolve()
SAMPLES_DIR = DATA_DIR / "samples"
MANIFEST_DIR = DATA_DIR / "manifests"
MANIFEST_PATH = MANIFEST_DIR / "frames.jsonl"
DASHBOARD_PATH = Path(__file__).with_name("index.html")

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_SAMPLE_FPS = max(0.1, min(float(os.environ.get("OVI_SAMPLE_FPS", "2")), 10.0))
DEVICE_ID_PATTERN = re.compile(r"[^a-zA-Z0-9_.-]")

app = FastAPI(
    title="Offline Visual Intelligence — Capture Service",
    version="0.1.0",
    description="Local-only JPEG frame intake, live preview, and opt-in dataset sampling.",
)

_state_lock = threading.Lock()
_latest_frame: bytes | None = None
_last_frame_received_at: str | None = None
_recording = False
_last_saved_monotonic = 0.0
_saved_frames = 0


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def safe_device_id(raw_value: str | None) -> str:
    candidate = (raw_value or "phone").strip()[:64]
    cleaned = DEVICE_ID_PATTERN.sub("_", candidate)
    return cleaned or "phone"


def save_sample(payload: bytes, *, width: int, height: int, device_id: str) -> dict[str, object]:
    """Persist a selected sample and append its metadata to the local manifest."""
    global _saved_frames

    timestamp = utc_now()
    day = timestamp.strftime("%Y-%m-%d")
    sample_dir = SAMPLES_DIR / day
    sample_dir.mkdir(parents=True, exist_ok=True)
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)

    sample_id = uuid.uuid4().hex
    filename = f"{timestamp.strftime('%H%M%S_%f')}_{sample_id[:8]}.jpg"
    destination = sample_dir / filename
    temporary = destination.with_suffix(".jpg.tmp")
    temporary.write_bytes(payload)
    temporary.replace(destination)

    record: dict[str, object] = {
        "schema_version": 1,
        "sample_id": sample_id,
        "received_at": timestamp.isoformat(),
        "device_id": device_id,
        "media_type": "image/jpeg",
        "width": width,
        "height": height,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "relative_path": destination.relative_to(DATA_DIR).as_posix(),
        "review_status": "unreviewed",
        "label": None,
    }

    with _state_lock:
        with MANIFEST_PATH.open("a", encoding="utf-8") as manifest:
            manifest.write(json.dumps(record, ensure_ascii=False) + "\n")
        _saved_frames += 1

    return record


@app.get("/", response_class=HTMLResponse)
async def dashboard() -> HTMLResponse:
    try:
        html = DASHBOARD_PATH.read_text(encoding="utf-8")
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Dashboard file is missing.") from exc
    return HTMLResponse(html)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "ovi-capture", "mode": "local"}


@app.get("/api/status")
async def status() -> dict[str, object]:
    with _state_lock:
        return {
            "recording": _recording,
            "last_frame_received_at": _last_frame_received_at,
            "saved_frames": _saved_frames,
            "sample_rate_limit_fps": MAX_SAMPLE_FPS,
            "max_upload_bytes": MAX_UPLOAD_BYTES,
        }


@app.post("/api/capture/start")
async def start_capture() -> dict[str, object]:
    global _recording
    with _state_lock:
        _recording = True
    return {"recording": True, "message": "Local sample recording enabled."}


@app.post("/api/capture/stop")
async def stop_capture() -> dict[str, object]:
    global _recording
    with _state_lock:
        _recording = False
    return {"recording": False, "message": "Local sample recording stopped."}


@app.post("/api/frame")
async def receive_frame(request: Request) -> dict[str, object]:
    """Receive one JPEG frame as the raw request body.

    Required header: Content-Type: image/jpeg
    Optional header: X-Device-ID: a short device label (not a personal identifier)
    """
    global _latest_frame, _last_frame_received_at, _last_saved_monotonic

    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type != "image/jpeg":
        raise HTTPException(status_code=415, detail="Content-Type must be image/jpeg.")

    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail="Frame exceeds the 10 MB upload limit.")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid Content-Length header.")

    payload = await request.body()
    if len(payload) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Frame exceeds the 10 MB upload limit.")

    try:
        width, height = inspect_jpeg(payload)
    except InvalidJpegError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    received_at = utc_now().isoformat()
    device_id = safe_device_id(request.headers.get("x-device-id"))
    with _state_lock:
        _latest_frame = payload
        _last_frame_received_at = received_at
        should_save = _recording and (time.monotonic() - _last_saved_monotonic >= 1.0 / MAX_SAMPLE_FPS)
        if should_save:
            _last_saved_monotonic = time.monotonic()

    sample = None
    if should_save:
        sample = save_sample(payload, width=width, height=height, device_id=device_id)

    return {
        "accepted": True,
        "width": width,
        "height": height,
        "received_at": received_at,
        "saved": sample is not None,
        "sample_id": sample["sample_id"] if sample else None,
    }


async def mjpeg_stream() -> AsyncIterator[bytes]:
    while True:
        with _state_lock:
            frame = _latest_frame
        if frame is not None:
            yield (
                b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                + str(len(frame)).encode()
                + b"\r\n\r\n"
                + frame
                + b"\r\n"
            )
        await asyncio.sleep(0.1)


@app.get("/api/live.mjpg")
async def live_preview() -> StreamingResponse:
    return StreamingResponse(
        mjpeg_stream(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
    )
