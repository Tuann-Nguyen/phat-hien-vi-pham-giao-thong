@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist ".venv\Scripts\python.exe" (
  echo Missing Python environment. Follow README.md to install dependencies first.
  pause
  exit /b 1
)
echo Traffic Lab: http://127.0.0.1:8000
echo Keep this window open while using the application. Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m uvicorn traffic_violation.app:app --host 127.0.0.1 --port 8000
pause
