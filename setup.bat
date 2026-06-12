@echo off
TITLE ARIC 360 – First-Time Setup
color 0A

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║          ARIC 360 – COMPLIANCE INTELLIGENCE          ║
echo  ║              First-Time Setup Script                 ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

:: ── Check Python ──────────────────────────────────────────────────────────────
echo [1/5] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.11+ from https://www.python.org
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do echo        Found: %%i
echo        OK

:: ── Create Virtual Environment ────────────────────────────────────────────────
echo.
echo [2/5] Creating Python virtual environment...
if not exist "backend\venv" (
    python -m venv backend\venv
    echo        Created: backend\venv
) else (
    echo        Already exists: backend\venv
)
echo        OK

:: ── Install Python Dependencies ───────────────────────────────────────────────
echo.
echo [3/5] Installing Python dependencies...
call backend\venv\Scripts\activate.bat
pip install -r backend\requirements.txt --quiet --no-warn-script-location
if errorlevel 1 (
    echo WARNING: Some packages may have failed. Check output above.
) else (
    echo        OK
)

:: ── Create .env from example ──────────────────────────────────────────────────
echo.
echo [4/5] Setting up environment configuration...
if not exist "backend\.env" (
    copy "backend\.env.example" "backend\.env" >nul
    echo        Created: backend\.env
    echo.
    echo  ════════════════════════════════════════════════════════
    echo   ACTION REQUIRED: Open backend\.env and fill in:
    echo   - GEMINI_API_KEY (get from https://aistudio.google.com)
    echo   - SMTP_USER and SMTP_PASSWORD (Gmail App Password)
    echo   - Department email addresses
    echo  ════════════════════════════════════════════════════════
) else (
    echo        .env already exists – skipping
)
echo        OK

:: ── Seed Database ─────────────────────────────────────────────────────────────
echo.
echo [5/5] Seeding database with demo data...
echo        (This will start the server briefly to seed data)

:: Start server in background briefly
start /B "" backend\venv\Scripts\uvicorn.exe backend.main:app --host 127.0.0.1 --port 8000 >nul 2>&1
timeout /t 4 /nobreak >nul

:: Call seed endpoint
curl -s -X POST http://127.0.0.1:8000/api/admin/seed >nul 2>&1
if errorlevel 0 (
    echo        Database seeded with demo data
) else (
    echo        Could not auto-seed. Run manually: POST /api/admin/seed
)

:: Stop background server
taskkill /F /IM uvicorn.exe >nul 2>&1
echo        OK

:: ── Done ──────────────────────────────────────────────────────────────────────
echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║                  SETUP COMPLETE! ✓                   ║
echo  ║                                                      ║
echo  ║  Run start.bat to launch ARIC 360                    ║
echo  ║                                                      ║
echo  ║  Default Login:                                      ║
echo  ║    Email:    admin@abcbank.com                       ║
echo  ║    Password: admin123                                ║
echo  ╚══════════════════════════════════════════════════════╝
echo.
pause
