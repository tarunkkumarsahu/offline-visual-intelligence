# Phase 1: Local frame receiver

## What is implemented

The laptop service accepts one JPEG frame per HTTP request, updates an in-memory latest-frame buffer for the dashboard, and serves that frame as an MJPEG preview. It stores samples only while recording is explicitly enabled. Sampling is capped by OVI_SAMPLE_FPS (default: 2 frames/second, maximum: 10).

Each saved frame is written beneath data/samples/YYYY-MM-DD/. A matching JSON object is appended to data/manifests/frames.jsonl, including a generated sample ID, UTC receive time, device label, dimensions, SHA-256 digest, relative path, and review status. The service does not upload data to a cloud service and does not train a model.

## Requirements

- Python 3.10 or newer
- A laptop reachable from the camera sender over a local network or USB network connection

## Run on the laptop

From the repository root:

~~~bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

python -m pip install -r requirements.txt
uvicorn apps.laptop.capture_service.main:app --host 0.0.0.0 --port 8000
~~~

Open http://127.0.0.1:8000 on the laptop. To use another device, find the laptop's local-network IP and use http://<laptop-ip>:8000 for the dashboard/API network path. Allow port 8000 only on the trusted private network in the operating-system firewall; do not expose this service to the public internet.

## Send a frame

Send raw JPEG bytes (not multipart form data):

~~~bash
curl -X POST http://127.0.0.1:8000/api/frame \
  -H "Content-Type: image/jpeg" \
  -H "X-Device-ID: phone-prototype" \
  --data-binary @sample.jpg
~~~

The endpoint returns whether the frame was accepted and whether it was saved. While recording is off, frames update the live preview but are not persisted.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Laptop dashboard |
| GET | /health | Health check |
| GET | /api/status | Recording and receiver status |
| POST | /api/capture/start | Enable local sample recording |
| POST | /api/capture/stop | Disable local sample recording |
| POST | /api/frame | Receive one JPEG frame |
| GET | /api/live.mjpg | MJPEG live preview |

## Configuration

- OVI_DATA_DIR: change the local data directory (default: repository data/).
- OVI_SAMPLE_FPS: maximum persisted sample rate (default: 2, clamped to 0.1–10).
- Uploads are limited to 10 MB per frame. Only decodable JPEG images are accepted.

## Phone sender status

The receiver API is device-agnostic, but this commit does not yet include a phone camera sender. The sender implementation depends on whether the phone is Android or iPhone and on the preferred connection method. The next device adapter will capture frames with explicit user permission and send them to /api/frame over the local-only connection.

## Privacy and limitations

Recording must be started deliberately from the dashboard. Stop recording when finished. Captured images may contain bystanders or sensitive material; obtain appropriate consent and delete samples that should not be retained. Do not use this development server on an untrusted network or expose it publicly. This phase is a local prototype, not a hardened production service.
