# Masud AI Video Studio API

## Overview

The API exposes project management, auth demo endpoints, and generation status for the Masud AI Video Studio dashboard.

## Base URL

- Local: `http://localhost:8000`
- Production: Set your own backend domain

## Authentication

### POST /api/auth/signup

Request body:

```json
{
  "email": "user@example.com",
  "password": "supersecurepass"
}
```

Response:

```json
{
  "message": "Sign up successful",
  "user": {
    "email": "user@example.com",
    "plan": "free"
  },
  "demo_mode": true
}
```

### POST /api/auth/signin

Request body:

```json
{
  "email": "user@example.com",
  "password": "supersecurepass"
}
```

Response:

```json
{
  "message": "Sign in successful",
  "user": {
    "email": "user@example.com",
    "plan": "free"
  },
  "token": "demo-jwt-token"
}
```

## Projects

### GET /api/projects

Returns the current list of project entries.

### POST /api/projects

Request body:

```json
{
  "name": "Product Launch Reel",
  "mode": "text",
  "script": "Your script here",
  "status": "draft"
}
```

### PATCH /api/projects/{project_id}

Update project metadata or status.

### DELETE /api/projects/{project_id}

Delete a project.

## Health and config

### GET /health

Returns service health.

### GET /api/config/status

Returns provider configuration status and whether demo mode is active.

## Rendering flow

Real AI rendering should use the following sequence:

1. Validate input
2. Generate or summarize the script
3. Split the script into scenes
4. Select visual prompts
5. Generate voiceover using configured TTS provider
6. Generate subtitles and sync with visuals
7. Merge audio, visuals, and subtitles with FFmpeg
8. Store MP4 output and return download URL

## Notes

- AI providers remain optional and should be configured via environment variables.
- If no services are configured, show a clear warning and rely on demo mode.
