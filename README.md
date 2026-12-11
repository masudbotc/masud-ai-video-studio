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
- One-click automatic storyboard, stock-footage, subtitle, and voiceover production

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

### GitHub Codespaces (recommended for Android)

Create a Codespace from `main`. The dev container installs Node.js, Python dependencies, FFmpeg, and eSpeak-ng, then starts the web app and API automatically. Open the forwarded **Video Studio** port (5173). Add Codespaces user secrets `AI_PROVIDER`, `OPENAI_API_KEY`, and/or `GEMINI_API_KEY`, grant this repository access, then rebuild the Codespace after the devcontainer setup is added. Secret values are injected as environment variables and never need to be written in `.env` or printed in the terminal.

The Codespaces `postStartCommand` reports readiness. If the browser does not open, use the **Ports** tab and open port 5173. Backend logs are at `/tmp/masud-ai-video-studio/backend.log`.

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

Copy `.env.example` to `backend/.env` and add free provider keys if you want to enable them.

```bash
cp .env.example backend/.env
```

### Free automatic-production providers

- Add a free Gemini API key to `GEMINI_API_KEY` for AI-written scripts and scenes. Free quotas and availability depend on Google's current terms; `ENABLE_AI_GENERATION=true` and `AI_PROVIDER=gemini` are the defaults. OpenAI (a potentially paid provider) is never selected unless `AI_PROVIDER=openai` is explicitly set.
- Add a free Pexels API key to `PEXELS_API_KEY` to search and include stock footage. Pexels applies request limits.
- Install FFmpeg and `espeak-ng` (or `espeak`) on the backend host for MP4 rendering and local narration (Ubuntu/Debian: `sudo apt install ffmpeg espeak-ng`). No paid provider is required; without a Pexels key, the app renders captioned backgrounds instead of stock footage.
- API keys must stay in the backend `.env`; do not put them in frontend environment variables or commit them.

## Accounts and Android/LAN access

- Users must create an account or sign in. Passwords are hashed and projects/video downloads are scoped to the signed-in user.
- Existing projects from before accounts were added are left unassigned and hidden rather than being exposed to the first account.
- Before a public deployment, set `ENVIRONMENT=production` and a randomly generated `SECRET_KEY` of at least 32 characters. Example: `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- To test from an Android phone on the same Wi-Fi, set `VITE_API_BASE_URL` in `frontend/.env` to the computer's LAN IP and port `8000`; set `FRONTEND_URL` in `backend/.env` to the frontend's LAN origin. Start Vite with `npm run dev -- --host 0.0.0.0` and FastAPI with `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`. Allow these ports through the computer's firewall.
- Do not use the development server or SQLite/local video folder as a public production deployment. Configure Supabase, HTTPS/domain, SMTP, backups, and a production host before accepting public users.

## Free production deployment

1. Create a Supabase project. Set `DATABASE_URL` to the Supabase PostgreSQL connection URL and install `psycopg[binary]` from `backend/requirements.txt`.
2. Create a private Supabase Storage bucket (default: `videos`) and set `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, and `STORAGE_BUCKET` in `backend/.env`.
3. Set a strong 32+ character `SECRET_KEY`, `ENVIRONMENT=production`, `FRONTEND_URL=https://your-domain`, and optional `ADDITIONAL_FRONTEND_ORIGINS`.
4. Add `GEMINI_API_KEY`, `PEXELS_API_KEY`, and SMTP variables when those providers are used.
5. Copy `frontend/.env.example` to `frontend/.env`; for same-domain Docker deployment leave `VITE_API_BASE_URL=` empty.
6. Set `DOMAIN=your-domain` and run `docker compose up -d --build`. Caddy provisions HTTPS automatically when the domain points to the server.

The backend uses a database-backed render queue and a worker thread. Run only one worker process on the current configuration. Database/project state and the render queue survive restarts; local fallback video files should be backed up or migrated to Supabase.

Run `scripts/backup.sh` for a timestamped SQLite/Postgres and local-video backup. Set `DATABASE_URL` and `BACKUP_DIR` for PostgreSQL/Supabase exports.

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
