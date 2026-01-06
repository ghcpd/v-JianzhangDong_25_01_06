@echo off
REM Ensure logs directory exists (Windows-friendly)
if not exist "%~dp0logs" mkdir "%~dp0logs"
python "%~dp0app.py" .\logs
