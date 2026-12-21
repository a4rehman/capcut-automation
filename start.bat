@echo off
REM One-click local start for Windows: installs dependencies on first run,
REM then starts the backend (port 8000) and frontend (port 3000).
setlocal
cd /d "%~dp0"

where python >nul 2>nul || (echo Python 3.10+ is required: https://www.python.org/downloads/ & pause & exit /b 1)
where npm >nul 2>nul || (echo Node.js 20+ is required: https://nodejs.org/ & pause & exit /b 1)

if not exist venv (
  echo Creating Python environment...
  python -m venv venv || (pause & exit /b 1)
)
call venv\Scripts\activate.bat
pip install -q -r backend\requirements.txt || (pause & exit /b 1)

if not exist frontend\node_modules (
  echo Installing frontend packages...
  pushd frontend
  call npm ci || (popd & pause & exit /b 1)
  popd
)

start "AutoTrend backend" cmd /k "venv\Scripts\activate.bat && uvicorn backend.main:app --host 127.0.0.1 --port 8000"
start "AutoTrend frontend" cmd /k "cd frontend && npm run dev"

echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo Close the two new windows to stop the app.
timeout /t 5 >nul
start "" http://localhost:3000
