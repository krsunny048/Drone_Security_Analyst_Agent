@echo off
cd /d "%~dp0"
setlocal
set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
"%PYTHON%" -m uvicorn app:app --host 127.0.0.1 --port 8080
pause
