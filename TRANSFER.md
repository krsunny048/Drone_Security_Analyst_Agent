# Move Sentinel to another laptop

Sentinel-Laptop.zip is a personal local copy with three noncommercial Stanford clips, their license and annotations, telemetry, ONNX weights, built UI, source and documentation. Keep it private. See docs/FOOTAGE.md before using the material elsewhere. The separate Sentinel-Source.zip excludes the footage and weights. No prior mission database, passwords, virtual environment or Node modules are copied.

## Windows

1. Install 64-bit Python 3.12 with the Python launcher. Extract all files to a writable folder such as C:\Sentinel. Do not run from inside the archive.
2. With internet access, double-click Setup-Windows.cmd once. It installs packages in .venv and checks the model files.
3. Double-click Start-Sentinel.cmd. Leave the terminal open. Visit http://127.0.0.1:8080 in Chrome or Edge. Stop with Ctrl+C.
4. Choose Missions and select Parking area. For testing, open PowerShell in the extracted folder and run .\.venv\Scripts\python.exe -m pytest -q.

## macOS or Linux

Use Python 3.12 and a supported CPU. In the extracted folder run

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements-video.txt -r requirements-test.txt
    python download_model.py
    python -m uvicorn app:app --port 8080

Open the same localhost URL. These platform instructions have not been tested here.

## Simulation only

Install just requirements.txt in the virtual environment and start the server. No API keys or GPU are required. If a laptop cannot install the optional video packages this mode still works.

## Rebuild

The compiled dist folder is included. Node is only required for frontend changes or browser tests. After editing the UI install Node 22 and run npm ci followed by npm run build. Recreate your private transfer ZIP from the project root with python pack_laptop.py. On Windows with the included environment use .\.venv\Scripts\python.exe pack_laptop.py.

