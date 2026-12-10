# Offline Visual Intelligence

An offline-first, data-driven multimodal AI platform for first-person vision, voice, local memory, and future wearable and robotics integration.

> **Current stage:** Phase 1 local receiver and redesigned dashboard implemented. The phone camera sender is the next device-specific task. Smart glasses remain a future hardware target.

## Vision

Build a local-first system that can observe the user's environment, interpret visual and audio input, preserve useful context, and improve through carefully curated real-world datasets.

The long-term goal is a reusable intelligence platform that can run across:
- A phone used as the camera, microphone, and speaker.
- A laptop or local compute unit that runs the AI pipeline.
- Future smart-glasses hardware.
- Future robotics applications such as ROOTRONIX, through a separate and safety-constrained interface.

## What works now

The first laptop-side capture service:
- Receives individual JPEG frames over a local HTTP endpoint.
- Displays the latest received frame in a redesigned dark operations dashboard using an MJPEG preview.
- Provides Live View, Archives, Devices, and Analytics dashboard sections backed by local APIs.
- Shows real connection state, capture totals, sample metadata, and recent dataset frames.
- Saves selected frames only after recording is explicitly started.
- Limits persisted sampling to a configurable rate (2 frames/second by default).
- Stores image files and a JSONL metadata manifest locally.
- Validates JPEG payloads and enforces upload and image-size limits.

**Not implemented yet:** phone camera sender, object detection, speech, LLM reasoning, EXOCORTEX memory, dataset labelling UI, model training, and glasses/robot adapters. This receiver is the first foundation, not the complete system.

## Initial architecture

~~~text
PHONE CAMERA (sender adapter - next)
          |
          | local Wi-Fi / USB network
          | JPEG frames over HTTP
          v
LAPTOP — FastAPI capture service
  |-- Browser live preview (MJPEG)
  |-- Opt-in local sample recording
  |-- JPEG validation and sample-rate limit
  '-- Local JSONL manifest + image files
          |
          +----> Future vision / voice / reasoning modules
          |
          '---> EXOCORTEX (separate personal memory store)

Curated, reviewed samples -> evaluation -> optional model fine-tuning
~~~

Live preview and AI analysis will be separate workloads. The preview can remain responsive while inference runs on selected frames to manage latency, heat, and GPU memory.

## Quick start

Python 3.10 or newer is required.

~~~bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn apps.laptop.capture_service.main:app --host 0.0.0.0 --port 8000
~~~

Open http://127.0.0.1:8000 on the laptop. The dashboard provides Start and Stop controls. See docs/phase-1-capture.md for API details and how to send a JPEG frame.

Use this service only on a trusted private network. Do not expose port 8000 to the public internet.

## Data collection model

Two stores will remain logically separate:

- **EXOCORTEX memory:** user-approved facts, useful interaction summaries, and searchable context.
- **Training/evaluation datasets:** reviewed examples, labels, model predictions, corrections, and provenance used to measure or improve models.

Collecting data does not automatically train or improve an AI model. Samples need review, labels where applicable, and repeatable evaluation before they are used for training.

## Core principles

- **Offline-first:** runtime inference and personal data storage should work without cloud services. Internet may be used to install dependencies and download model weights; disconnected operation must be tested after setup.
- **Local ownership:** captured data and memory stay under the user's control.
- **Modular design:** capture devices, AI models, memory, and user interfaces communicate through clear interfaces.
- **Human review:** training examples are reviewed and labelled; raw capture is not automatically training data.
- **Privacy by design:** use explicit capture controls, visible recording state, retention settings, and consent-aware recording. Avoid collecting private conversations or identifiable data without appropriate permission.
- **Safety separation:** in robotics deployments, AI may propose high-level interpretations or intents, but deterministic controllers and hardware safety interlocks govern physical actuation.

## Roadmap

| Phase | Scope | Status |
|---|---|---|
| 1 | Laptop receiver, premium dashboard, live preview, opt-in local sample storage | **Implemented; phone sender next** |
| 2 | Offline object detection, OCR, timestamped predictions | Planned |
| 3 | Dataset review, correction, labels, export and versioning | Planned |
| 4 | Local speech recognition, speech output and reasoning | Planned |
| 5 | EXOCORTEX searchable personal/contextual memory | Planned |
| 6 | Evaluation and optional model fine-tuning | Planned |
| 7 | Smart-glasses and ROOTRONIX device adapters | Future |

## Hardware target

The intended development machine is an MSI Crosshair 16 HX AI D2XWFKG-067IN:
- Intel Core Ultra 9 275HX
- NVIDIA GeForce RTX 5060 Laptop GPU, 8 GB GDDR7
- 16 GB DDR5 RAM (a 32 GB or larger upgrade is recommended for heavier workloads)
- 1 TB NVMe SSD

The first AI models must be benchmarked against the available 8 GB GPU memory and 16 GB system RAM. Specifications do not guarantee that every model will run at real-time speed.

## Development details

- Backend: Python + FastAPI
- Image validation: Pillow
- Initial transport: HTTP JPEG frames on a trusted local network
- Sample storage: local files + JSONL manifest
- Planned storage evolution: SQLite metadata and a searchable index where useful
- Vision, speech, and language-model runtimes will be selected after local hardware benchmarks.

## Repository structure

~~~text
offline-visual-intelligence/
├── apps/laptop/capture_service/  # Phase 1 FastAPI receiver + dashboard
├── docs/                         # Implementation notes
├── tests/                        # Automated tests
├── data/                         # Local captures (git-ignored)
├── requirements.txt
└── README.md
~~~

## Open-source references

Existing projects may be studied for compatible components and design ideas. Check the license of each source file, dependency, model, and asset before reuse. This repository does not claim ownership of third-party work.

## License

Licensed under the Apache License 2.0. See the LICENSE file.
