#!/usr/bin/env bash
set -euo pipefail

# Ensure logs directory exists (portable, relative to repo)
mkdir -p "./logs"

python app.py ./logs
