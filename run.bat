@echo off
REM Ensure logs directory exists and run the app with a consistent relative path
if not exist "./logs" mkdir "./logs"
python app.py ./logs
