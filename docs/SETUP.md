# Masud AI Video Studio Setup Guide

## Prerequisites

- Node.js 18+
- Python 3.11+
- FFmpeg installed locally for render pipeline validation
- Optional: Supabase / Postgres / Render / Cloud storage credentials

## Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173`.

## Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API docs are available at:

- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

## Environment

Copy `.env.example` into `.env` and fill in secret values. Do not expose production credentials in frontend code.

## Demo mode

When AI providers are not configured, the app remains usable in demo mode and clearly shows setup guidance instead of pretending generation succeeded.
