# Android app — first camera-streaming milestone

This is the native Android client for Offline Visual Intelligence. It uses CameraX and sends JPEG frames to the existing laptop receiver.

## Current scope

- Native Android project (Kotlin + CameraX).
- Camera permission is requested only after the user taps **Start Vision**.
- Frames are sent to the laptop's `POST /api/frame` endpoint approximately every 700 ms while the app is open.
- **Stop Vision** stops frame capture and sending.
- The app does not record audio, run a wake-word listener, or continue camera capture after the activity is closed in this first milestone.

## Build

1. Install Android Studio (current stable) and Android SDK 35.
2. Open this `apps/android` folder as a project in Android Studio.
3. Allow Gradle to sync and download the AndroidX CameraX dependencies.
4. Connect an Android phone with USB debugging enabled, or use an emulator with a camera.
5. Press Run.

## Connect to the laptop

1. Start the existing FastAPI capture service on the laptop, listening on `0.0.0.0:8000`.
2. Put the phone and laptop on the same Wi-Fi network, or connect the phone to the laptop's hotspot. Internet access is not required.
3. Find the laptop's local IPv4 address (for example, `192.168.1.25`).
4. In the app, replace the example URL with `http://LAPTOP_IP:8000`.
5. Tap **Start Vision** and check that the status says **Laptop connected**.

Allow the port through the laptop firewall on the private network if Android cannot connect. Do not expose the capture service directly to the public internet.

## Next milestones

1. Add an Android foreground camera service with a persistent notification and explicit start/stop controls for longer sessions.
2. Add voice input/output and a user-configured wake word (for example, “Hey Jarvis”).
3. Add local speech recognition and local AI inference on the laptop.
4. Add session controls, battery/network safeguards, and a visible capture indicator.
5. Add iOS and desktop camera adapters using the same frame protocol.

The wake-word assistant and background camera service are **not implemented yet**. This folder is the first runnable app foundation, not a finished assistant.
