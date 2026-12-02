#!/bin/bash
# Start the KPRA RAG FastAPI backend on http://127.0.0.1:8000
# Docs: http://127.0.0.1:8000/docs
# Uses the repo virtualenv at ../.venv when it exists, else system python.
set -e
cd "$(dirname "$0")"
if [ -x "../.venv/bin/uvicorn" ]; then
  exec ../.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000
else
  exec python3 -m uvicorn app:app --host 127.0.0.1 --port 8000
fi
