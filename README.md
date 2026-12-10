# Masud AI Video Studio

Masud AI Video Studio is a modern AI video creation MVP inspired by the workflow and usability of premium SaaS tools like Fliki AI. It includes a polished dashboard, project management, text/url/blog-to-video workflows, rendering status, demo generation flow, and extensible backend hooks for AI providers and FFmpeg.

## Features

- Premium SaaS dashboard and responsive layout
- Create Video modes: Text to Video, URL to Video, Blog to Video
- Script editor with live character count and storyboard generation
- Voice selection for English and Bengali with preview controls
- Subtitle editing, background music selection, and volume control
- Aspect ratio and export settings
- Project save and continue editing
- User profile, settings, templates, stock media, and brand kit pages
- Demo-ready backend API with clear configuration status
- Clear messages when AI services are not configured
- SQLite-backed projects, scenes, and render status
- Automatic storyboard generation in demo or OpenAI mode
- Background FFmpeg MP4 rendering with downloadable output

## Tech stack

- Frontend: React, TypeScript, Tailwind CSS
- Backend: FastAPI, SQLAlchemy, Pydantic
- Storage: SQLite for local dev, Postgres-ready schema
- Rendering: FFmpeg-ready workflow and local demo pipeline
- Auth: Supabase-ready or secure JWT-ready implementation

## Repository structure

- `frontend/` — React + Vite app
- `backend/` — FastAPI API server
- `database/` — SQL schema and migration files
- `docs/` — API documentation and deployment notes

## Quick start

### 1) Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit http://localhost:5173

### 2) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Visit http://localhost:8000/docs

## Environment variables

Copy `.env.example` to `.env` and fill in the providers you want to enable.

```bash
cp .env.example .env
```

## Local development notes

- The app works in demo mode without external APIs.
- If AI services are not configured, the UI still allows creation workflows and shows clear setup messaging.
- Actual video generation is only enabled when valid provider credentials and render services are configured.

## Free / low-cost deployment

Recommended stack:

- Frontend: Vercel / Netlify
- Backend: Railway / Render / Fly.io / DigitalOcean App Platform
- Database: Supabase or Neon Postgres
- Storage: Supabase Storage or S3-compatible storage
- Render service: FFmpeg on a dedicated worker or managed render service

## Testing checklist

- Sign in / sign up flow
- Text-to-video generation with demo mode
- URL validation and demo extraction status
- Blog-to-video input handling
- Voice selection and playback UI
- Subtitle editing
- Music selection and volume controls
- Timeline and scene editing
- Export settings validation
- Responsive behavior on mobile/tablet/desktop
- Usage counter and remaining credits
- Failure state and retry UX

## Deployment and security

- Keep secrets in environment variables and never commit API keys.
- Use secure session handling and signed auth tokens.
- Validate uploaded files, URLs, and the rendering queue before processing.

## License

MIT
