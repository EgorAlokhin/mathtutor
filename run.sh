#!/usr/bin/env bash
# Set up (first run) and launch the MathTutor dev server.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  echo "Creating virtual environment..."
  python3 -m venv --system-site-packages .venv
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -r requirements.txt
fi

if [ ! -f .env ]; then
  echo "ERROR: no .env file. Copy .env.example to .env and add your keys." >&2
  exit 1
fi

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"
echo "Starting MathTutor on http://${HOST}:${PORT}"
exec .venv/bin/uvicorn app.main:app --reload --host "$HOST" --port "$PORT"
