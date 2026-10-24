# Deployment Guide

## Option 1: Free / low-cost MVP

### Frontend
- Vercel or Netlify
- Build command: `npm install && npm run build`
- Publish directory: `frontend/dist`

### Backend
- Render or Railway
- Runtime: Python
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

### Database
- SQLite for local dev
- Postgres (Supabase or Neon) for production

### Storage
- Supabase Storage or S3-compatible storage for generated video files

## Option 2: Full SaaS setup

- Frontend: Vercel
- Backend: Railway / Fly.io / DigitalOcean App Platform
- Database: Supabase Postgres
- Background workers: Celery or queue worker service
- Render engine: FFmpeg worker container or managed service

## Security checklist

- Store API keys in environment variables only
- Set secure CORS rules
- Enable rate limits for generation endpoints
- Use signed auth tokens and hashed passwords in production
