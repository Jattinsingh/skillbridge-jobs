@echo off
cd /d "%~dp0"
echo Starting SkillBridge Jobs...
echo.
echo Open this link in your browser:
echo http://127.0.0.1:8000
echo.
start "" "http://127.0.0.1:8000"
"C:\Users\jatin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" app.py
pause
