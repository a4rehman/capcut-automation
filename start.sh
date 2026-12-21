#!/usr/bin/env bash
# One-command local start for macOS/Linux: installs dependencies on first run,
# then starts the backend (port 8000) and frontend (port 3000). Ctrl+C stops both.
set -euo pipefail
cd "$(dirname "$0")"

command -v python3 >/dev/null || { echo "Python 3.10+ is required: https://www.python.org/downloads/"; exit 1; }
command -v npm >/dev/null || { echo "Node.js 20+ is required: https://nodejs.org/"; exit 1; }

if [ ! -d venv ]; then
  echo "Creating Python environment..."
  python3 -m venv venv
fi
# shellcheck disable=SC1091
source venv/bin/activate
pip install -q -r backend/requirements.txt

if [ ! -d frontend/node_modules ]; then
  echo "Installing frontend packages..."
  (cd frontend && npm ci)
fi

uvicorn backend.main:app --host 127.0.0.1 --port 8000 &
BACKEND=$!
(cd frontend && npm run dev) &
FRONTEND=$!
trap 'kill $BACKEND $FRONTEND 2>/dev/null' EXIT INT TERM

echo
echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "Press Ctrl+C to stop."
wait
