#!/usr/bin/env bash
set -euo pipefail
# Ensure logs directory exists and run the app with a consistent relative path
mkdir -p ./logs
python app.py ./logs
