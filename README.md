# Offline Visual Intelligence

An offline-first, data-driven multimodal AI platform for first-person vision, voice, local memory, and future wearable and robotics integration.

> **Current stage:** Phone + laptop prototype. Smart glasses are a future hardware target, not the current build.

## Vision

Build a local-first system that can observe the user's environment, interpret visual and audio input, preserve useful context, and improve through carefully curated real-world datasets.

The long-term goal is a reusable intelligence platform that can run across:
- A phone used as the camera, microphone, and speaker.
- A laptop or local compute unit that runs the AI pipeline.
- Future smart-glasses hardware.
- Future robotics applications such as ROOTRONIX, through a separate and safety-constrained interface.

This project is not tied to a single assistant persona or device.

## Core principles

- **Offline-first:** Runtime inference and personal data storage should work without cloud services. Internet may be used to install dependencies and download model weights; offline operation must be tested after setup.
- **Local ownership:** Captured data and memory stay under the user's control.
- **Modular design:** Capture devices, AI models, memory, and user interfaces communicate through clear interfaces.
- **Data-driven improvement:** Store useful observations, model outputs, corrections, and labels so datasets can be curated and evaluated.
- **Human review:** New training data is reviewed and labelled; collecting data alone does not automatically train or improve a model.
- **Privacy by design:** Use explicit capture controls, visible recording state, retention settings, and consent-aware recording. Avoid collecting private conversations or identifiable data without appropriate permission.
- **Safety separation:** In robotics deployments, AI may propose high-level interpretations or intents, but deterministic controllers and hardware safety interlocks must govern physical actuation.

## Initial architecture

```text
             PHONE (initial capture device)
          Camera + Microphone + Speaker
                       |
             Local Wi-Fi / USB
              (no internet needed)
                       |
                       v
              LAPTOP (local compute)
          +---------------------------+
          | Live video receiver       |
          | Vision / speech pipeline  |
          | Local AI inference        |
          | Local API and dashboard   |
          +---------------------------+
              |                 |
              v                 v
        DATA COLLECTION     EXOCORTEX
        Raw samples,        Personal/context
        events, labels,     memory and retrieval
        model evaluations
              |
              v
        Curated datasets
              |
              v
        Offline evaluation /
        optional model training
```

The live preview and AI analysis are separate workloads. The video can be displayed continuously while inference runs on selected frames or at a configurable rate to manage latency, heat, and GPU memory.

## Planned modules

| Module | Responsibility | Initial status |
|---|---|---|
| Device capture | Receive phone camera/audio streams | Planned |
| Live preview | Display the incoming camera feed on laptop | Planned |
| Vision | Object detection, OCR, scene understanding | Planned |
| Voice | Local speech-to-text and text-to-speech | Planned |
| Reasoning | Local language / vision-language models | Planned |
| Data engine | Capture events, frame samples, model outputs and corrections | Planned |
| EXOCORTEX | Searchable personal and contextual memory | Planned |
| Dataset tools | Review, label, export and version samples | Planned |
| Evaluation | Measure model quality against held-out examples | Planned |
| Device adapters | Connect future glasses and robotics hardware | Planned |

## Development roadmap

### Phase 1 — Phone-to-laptop data capture
- Establish a local-only connection between phone and laptop.
- Display the phone camera feed on the laptop.
- Add deliberate start/stop controls and a visible capture state.
- Save selected frames and metadata to local storage.
- Document supported phone platforms and connection methods.

### Phase 2 — First offline perception
- Add a lightweight local object-detection pipeline.
- Store timestamped predictions and confidence values.
- Allow the user to flag incorrect or uncertain results.
- Keep live preview responsive while limiting inference frequency.

### Phase 3 — Dataset collection and review
- Build a dataset format with sample IDs, timestamps, source device, labels, and provenance.
- Add a local review workflow for accepting, correcting, or deleting samples.
- Support export and dataset versioning.
- Keep personal memory separate from model-training datasets.

### Phase 4 — Voice and local reasoning
- Add local speech recognition and speech output.
- Connect a local language model through a replaceable model adapter.
- Add visual question answering when hardware and model memory allow.

### Phase 5 — EXOCORTEX memory
- Store user-approved facts and useful interaction summaries.
- Add search and retrieval with source/context references.
- Provide controls to inspect, edit, and delete memories.

### Phase 6 — Evaluation and model improvement
- Create repeatable evaluation sets and metrics.
- Use reviewed, consented, properly labelled examples for fine-tuning where appropriate.
- Compare model versions before replacing a working model.
- Do not treat stored memories as automatic training data.

### Phase 7 — Future device integration
- Build a glasses adapter for compatible camera/audio hardware.
- Build a ROOTRONIX adapter for agricultural perception.
- Keep robot motion, spraying, and other physical controls behind independent deterministic safety systems, interlocks, and human approval where required.

## Hardware target for initial development

The current intended development machine is an MSI Crosshair 16 HX AI D2XWFKG-067IN with:
- Intel Core Ultra 9 275HX
- NVIDIA GeForce RTX 5060 Laptop GPU, 8 GB GDDR7
- 16 GB DDR5 RAM (planned upgrade recommended)
- 1 TB NVMe SSD

The first prototype should be designed to fit within the available 8 GB GPU memory and 16 GB system RAM, with configurable smaller models and CPU fallbacks. Hardware specifications are a starting point, not a guarantee that every model will run at real-time speed.

## Proposed technology direction

Technology choices will be validated with small benchmarks before being locked in.

- **Core backend:** Python
- **Local API:** FastAPI
- **Video handling:** OpenCV
- **Phone capture:** Android CameraX (if Android is the selected phone platform)
- **Local transport:** HTTP/WebSocket or another measured local-only transport
- **Storage:** SQLite plus filesystem-based media storage
- **Vision:** A replaceable detector/model adapter
- **Speech:** Local STT/TTS components
- **Model runtime:** A local runtime such as llama.cpp or Ollama, selected after hardware tests

No cloud inference API should be required for normal runtime.

## Repository structure (target)

```text
offline-visual-intelligence/
├── README.md
├── docs/
│   ├── architecture.md
│   ├── data-governance.md
│   └── development-roadmap.md
├── apps/
│   ├── laptop/
│   └── phone/
├── services/
│   ├── capture/
│   ├── vision/
│   ├── voice/
│   └── memory/
├── data/
│   ├── samples/
│   ├── annotations/
│   └── manifests/
├── tests/
└── scripts/
```

The layout above is a target structure and will be introduced incrementally as working code is added.

## Data and privacy

Before enabling capture, the application should make it clear what is being recorded and where it is stored. The user should be able to pause or stop capture, inspect and delete stored samples, configure retention, and export their data. Do not record bystanders' private conversations or upload captured media without appropriate consent.

Training datasets should include provenance and review status. Keep raw captures, curated examples, personal memories, and evaluation sets logically separate.

## Open-source references

Existing projects may be studied for compatible components and design ideas. Their code, models, assets, and dependencies must be checked individually for license compatibility before reuse. This repository does not claim ownership of third-party work.

## Contributing and development status

This repository is at the architecture and prototype stage. Planned features are not yet implemented unless explicitly marked otherwise in the code and documentation.

Development should proceed in small, testable milestones. Each module should have documented inputs, outputs, configuration, and tests.

## License

This project is intended to use the Apache License 2.0. See [LICENSE](LICENSE) once the license file is added.
