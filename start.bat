@echo off
TITLE ARIC 360 – Starting Platform
color 0A

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║            ARIC 360 – STARTING PLATFORM              ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

:: ── Activate venv ─────────────────────────────────────────────────────────────
if not exist "backend\venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)
call backend\venv\Scripts\activate.bat

:: ── Start FastAPI Backend ──────────────────────────────────────────────────────
echo [1/2] Starting FastAPI backend on http://127.0.0.1:8000 ...
start "ARIC360 Backend" cmd /k "title ARIC360-Backend && cd /d %~dp0backend && uvicorn main:app --host 127.0.0.1 --port 8000 --reload"

:: Wait for backend to start
timeout /t 3 /nobreak >nul

:: ── Open Frontend in Browser ───────────────────────────────────────────────────
echo [2/2] Opening ARIC 360 in your browser...
start "" "%~dp0frontend\index.html"

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║               ARIC 360 IS RUNNING!                   ║
echo  ║                                                      ║
echo  ║  Backend API:  http://127.0.0.1:8000                 ║
echo  ║  API Docs:     http://127.0.0.1:8000/docs            ║
echo  ║  Frontend:     file:///d:/aric360/frontend/index.html ║
echo  ║                                                      ║
echo  ║  Login:  admin@abcbank.com / admin123                ║
echo  ║          cco@abcbank.com   / cco123                  ║
echo  ║                                                      ║
echo  ║  Close this window to stop the backend server        ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

:: ── Optional: Start Celery Worker (requires Redis) ─────────────────────────────
echo  NOTE: To enable background scheduling (hourly scraping), run:
echo        start-scheduler.bat (requires Redis to be running)
echo.
pause
