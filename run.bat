@echo off
REM Ensure logs directory exists and run app with a consistent argument
if not exist logs mkdir logs
python app.py logs
