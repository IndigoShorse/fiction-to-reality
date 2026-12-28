@echo off
setlocal
cd /d "%~dp0Backend" || exit /b 1

if not exist ".venv\Scripts\python.exe" (
  echo Backend virtual environment not found. See Frontend\README.md for setup.
  pause
  exit /b 1
)
if not exist ".env" (
  echo Backend\.env not found. See Frontend\README.md for setup.
  pause
  exit /b 1
)

echo Starting API at http://127.0.0.1:8000
".venv\Scripts\python.exe" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
if errorlevel 1 (
  echo Backend stopped with an error.
  pause
  exit /b 1
)
