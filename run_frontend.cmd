@echo off
setlocal
cd /d "%~dp0Frontend" || exit /b 1

if not exist "node_modules\.bin\nuxt.cmd" (
  echo Frontend dependencies not found. Run npm install in the Frontend directory.
  pause
  exit /b 1
)

echo Starting frontend at http://127.0.0.1:3000
call npm.cmd run dev -- --host 127.0.0.1 --port 3000
if errorlevel 1 (
  echo Frontend stopped with an error.
  pause
  exit /b 1
)
