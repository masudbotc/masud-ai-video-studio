#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p /tmp/masud-ai-video-studio

if ! curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
  cd "$ROOT/backend"
  nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 \
    > /tmp/masud-ai-video-studio/backend.log 2>&1 &
fi

if ! curl -fsS http://127.0.0.1:5173/ >/dev/null 2>&1; then
  cd "$ROOT/frontend"
  nohup npm run dev -- --host 0.0.0.0 \
    > /tmp/masud-ai-video-studio/frontend.log 2>&1 &
fi

for attempt in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1 \
    && curl -fsS http://127.0.0.1:5173/ >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

curl -fsS http://127.0.0.1:8000/health >/dev/null
curl -fsS http://127.0.0.1:5173/ >/dev/null
cd "$ROOT/backend"
.venv/bin/python -c "from app.config import settings; print(f'AI provider: {settings.ai_provider}; configured: {bool(settings.openai_api_key if settings.ai_provider == \"openai\" else settings.gemini_api_key)}')"
echo "Video Studio is running on ports 5173 (web) and 8000 (API)."
