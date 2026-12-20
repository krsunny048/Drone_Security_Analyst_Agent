@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto install
py -3.12 -m venv .venv
if errorlevel 1 python -m venv .venv
if not exist ".venv\Scripts\python.exe" goto fail
:install
".venv\Scripts\python.exe" -m pip install -r requirements-video.txt -r requirements-test.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" download_model.py
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -c "import app,cv2,supervision,onnxruntime; print('Video support:',app.vision.available())"
if errorlevel 1 goto fail
echo Setup complete. Run Start-Sentinel.cmd
pause
exit /b 0
:fail
echo Setup failed. Check Python 3.12 and internet access. See TRANSFER.md.
pause
exit /b 1
