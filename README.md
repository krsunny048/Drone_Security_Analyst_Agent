# Sentinel AI 2.0

A local-first investigation console for synthetic patrols and optional CPU video processing. Open http://127.0.0.1:8080 and /docs for API exploration.

## Start

In the project directory use Python 3.12 and run these commands.

    python -m pip install -r requirements.txt
    python -m uvicorn app:app --port 8080

On Windows Start-Sentinel.cmd runs the second command. Keep one worker. The built React UI is bundled. No credentials, external requests, GPU or Node runtime are needed for the simulation. Local sessions rely on a browser cookie. Use the same hostname throughout.

## Demonstrate

Let Midnight patrol complete. Inspect Evidence 10. In Frame Explorer filter truck for nine observations. Object Intelligence shows two explicit T1 entries. Ask AI Analyst whether a vehicle returned. Replay with six-second dwell and compare. In Missions try Combined emergency or Custom observations. Each JSON item represents one second.

    [{"description":"P3 person enters","location":"Restricted zone","battery":9}]

Use Clear or ID, optional attributes, person/car/truck and enters/present/exits. Separate multiple observations with |. Review System Settings before starting a new mission. Use the experiment lab to measure the comparison on demand.

## Real aerial demonstrations

Open Missions → Aerial demo missions. Select a detector and click Nexus road traffic, Pedestrian activity or Parking area. Inference starts on click. Wait for completion and use Play, the timeline and Inspect. The telemetry CSV link exports the processed samples. Full source-aligned simulated readings are in datasets/telemetry. Bring your own media under Analyze your video.

See [source terms and reproduction](docs/FOOTAGE.md) and [measured comparison](docs/AERIAL_BENCHMARK.md). The three clips stay local under CC BY-NC-SA 3.0. No raw or adapted video is in the public deployment bundle. Strict pedestrian localization was poor. A predicted class or a duration rule is not evidence that a person is a security threat.

## Optional local video

Install requirements-video.txt and run python download_model.py before starting. The current workspace already has the CPU model and tracker installed. The distributable source omits the weight file. The downloader verifies its checksum. Set ENABLE_VIDEO=0 to disable uploads. Use trusted footage you have permission to analyze. Upload MP4, AVI or MOV up to 150 MB, 120 seconds and 4K. Sample at 1–10 FPS with a maximum of 120 indexed samples. Supplied telemetry is a JSON array like the following.

    [{"seconds":0,"location":"Launch pad","altitudeM":3,"battery":86}]

Timestamps must increase. A reading expires after two seconds. Without readings the application labels telemetry simulated. Video timestamps use processing start plus media offset. The downloaded YOLOX Tiny ONNX artifact is from https://github.com/Megvii-BaseDetection/YOLOX/releases/tag/0.1.1rc0. ByteTrack comes from supervision 0.25.1. No third-party footage is bundled.

## Reproduce

Install requirements-test.txt then run python -m pytest -q. With Node 22 run npm ci and npm run build. Start the backend, then npm test with Chrome installed. Set CHROME_PATH if Chrome is elsewhere. Run python lab.py for measurements. Use node capture.mjs to rebuild visuals and python report.py to generate the editable report and PDF after installing python-docx. Record.cmd serves the narration tool. See PRESENTATION.md.

## Release

See docs/DEPLOYMENT.md. Sentinel-Deploy.zip contains the single-service simulation. Sentinel-Frontend.zip contains the prebuilt UI for an optional reverse proxy deployment. Sentinel-Presentation.zip includes a silent rehearsal and local recorder. The user requested local packages only. No hosting or submission has taken place.
