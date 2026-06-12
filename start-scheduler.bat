@echo off
TITLE ARIC 360 – Celery Scheduler
color 0B

echo.
echo  Starting ARIC 360 Celery Scheduler...
echo  (Requires Redis running on localhost:6379)
echo.

call backend\venv\Scripts\activate.bat

echo [1/2] Starting Celery Worker...
start "ARIC360-Worker" cmd /k "title ARIC360-Worker && cd /d %~dp0backend && celery -A scheduler worker --loglevel=info -P solo"

timeout /t 2 /nobreak >nul

echo [2/2] Starting Celery Beat (Scheduler Clock)...
start "ARIC360-Beat" cmd /k "title ARIC360-Beat && cd /d %~dp0backend && celery -A scheduler beat --loglevel=info"

echo.
echo  ✅ Scheduler running!
echo  - Worker window: Processes tasks
echo  - Beat window:   Sends tasks every hour
echo.
pause
