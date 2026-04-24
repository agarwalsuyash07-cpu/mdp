#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

echo "==> AquaLens Development Environment"
echo ""

# Resolve venv bin paths — Windows (Scripts/) vs Unix (bin/)
if [ -f "$BACKEND/.venv/Scripts/python.exe" ]; then
  VENV_PYTHON="$BACKEND/.venv/Scripts/python.exe"
  VENV_PIP="$BACKEND/.venv/Scripts/pip.exe"
  VENV_UVICORN="$BACKEND/.venv/Scripts/uvicorn.exe"
elif [ -f "$BACKEND/.venv/Scripts/python" ]; then
  VENV_PYTHON="$BACKEND/.venv/Scripts/python"
  VENV_PIP="$BACKEND/.venv/Scripts/pip"
  VENV_UVICORN="$BACKEND/.venv/Scripts/uvicorn"
else
  VENV_PYTHON="$BACKEND/.venv/bin/python"
  VENV_PIP="$BACKEND/.venv/bin/pip"
  VENV_UVICORN="$BACKEND/.venv/bin/uvicorn"
fi

# Backend setup
if [ ! -d "$BACKEND/.venv" ]; then
  echo "==> Creating Python virtual environment..."
  python -m venv "$BACKEND/.venv"
fi

# Re-resolve after potential venv creation
if [ -f "$BACKEND/.venv/Scripts/python.exe" ]; then
  VENV_PYTHON="$BACKEND/.venv/Scripts/python.exe"
  VENV_PIP="$BACKEND/.venv/Scripts/pip.exe"
  VENV_UVICORN="$BACKEND/.venv/Scripts/uvicorn.exe"
elif [ -f "$BACKEND/.venv/Scripts/python" ]; then
  VENV_PYTHON="$BACKEND/.venv/Scripts/python"
  VENV_PIP="$BACKEND/.venv/Scripts/pip"
  VENV_UVICORN="$BACKEND/.venv/Scripts/uvicorn"
fi

echo "==> Installing Python dependencies..."
# cd first so pip/python receive a relative path — avoids /mnt/c/ translation issues on WSL
cd "$BACKEND"
"$VENV_PIP" install -q -r requirements.txt
cd "$ROOT"

# Train models if not present
if [ ! -f "$BACKEND/app/ml/models/classifier.pkl" ]; then
  echo "==> Training ML models (first run — may take ~60s)..."
  cd "$BACKEND"
  "$VENV_PYTHON" scripts/train_models.py
  cd "$ROOT"
fi

# Frontend setup
if [ ! -d "$FRONTEND/node_modules" ]; then
  echo "==> Installing frontend dependencies..."
  cd "$FRONTEND"
  npm install
  cd "$ROOT"
fi

echo "==> Starting backend (port 8000)..."
cd "$BACKEND"
"$VENV_UVICORN" app.main:app --reload --port 8000 2>&1 &
BACKEND_PID=$!

echo "==> Starting frontend (port 5173)..."
cd "$FRONTEND"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:5173"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "  Press Ctrl+C to stop."

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT INT TERM
wait
