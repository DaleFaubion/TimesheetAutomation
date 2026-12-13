@echo off
setlocal
cd /d "%~dp0.."
echo Creating AFCR Timesheet OCR shortcut on your Desktop...
py -3 create_shortcut.py 2>nul
if %errorlevel% neq 0 (
    python create_shortcut.py
)
pause
