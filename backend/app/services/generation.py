from pathlib import Path
from typing import Any
import subprocess
import textwrap
import uuid

from app.config import settings


def generate_demo_story(prompt: str) -> dict[str, Any]:
    scenes = [
        {
            "id": 1,
            "title": "Opening Hook",
            "duration": 4,
            "visual": "Modern office and skyline",
            "caption": "Turn your ideas into videos."
        },
        {
            "id": 2,
            "title": "Problem Statement",
            "duration": 6,
            "visual": "Laptop and productivity dashboard",
            "caption": "Teams need faster content production."
        },
        {
            "id": 3,
            "title": "Solution Showcase",
            "duration": 7,
            "visual": "AI dashboard mockup",
            "caption": "Create polished videos from script to MP4."
        },
        {
            "id": 4,
            "title": "Call to Action",
            "duration": 5,
            "visual": "Close-up creative studio shot",
            "caption": "Export and share your visual story."
        }
    ]

    return {
        "prompt": prompt,
        "summary": "A polished concept video for a modern AI studio workflow.",
        "script": "Welcome to Masud AI Video Studio. In a few taps, turn a simple idea into a compelling story. "
                  "Our AI-generated workflow organizes scripts, visuals, subtitles, music, and voiceover into a finished video.",
        "scenes": scenes,
        "status": "demo"
    }


def generate_story(prompt: str) -> dict[str, Any]:
    if not settings.enable_ai_generation or not settings.openai_api_key:
        return generate_demo_story(prompt)

    import httpx

    system_prompt = (
        "Create a concise short-form video storyboard. Return strict JSON with keys "
        "summary, script, scenes. Each scene has title, duration (3-8 seconds), "
        "visual, and caption."
    )
    try:
        response = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.openai_model,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.7,
            },
            timeout=30,
        )
        response.raise_for_status()
        import json
        result = json.loads(response.json()["choices"][0]["message"]["content"])
        normalized = []
        for index, scene in enumerate(result.get("scenes", []), 1):
            normalized.append({
                "id": index,
                "title": str(scene.get("title", f"Scene {index}")),
                "duration": max(3, min(8, int(scene.get("duration", 5)))),
                "visual": str(scene.get("visual", "Cinematic abstract visual")),
                "caption": str(scene.get("caption", "")),
            })
        if not normalized:
            return generate_demo_story(prompt)
        return {
            "prompt": prompt,
            "summary": str(result.get("summary", "")),
            "script": str(result.get("script", prompt)),
            "scenes": normalized,
            "status": "ai",
        }
    except Exception:
        return generate_demo_story(prompt)


def render_mp4(scenes: list[dict[str, Any]], aspect_ratio: str, quality: str) -> tuple[Path, str | None]:
    storage_dir = Path("storage/videos")
    storage_dir.mkdir(parents=True, exist_ok=True)
    output = storage_dir / f"{uuid.uuid4().hex}.mp4"

    size_by_aspect = {
        "9:16": "1080x1920",
        "1:1": "1080x1080",
        "16:9": "1920x1080",
    }
    size = size_by_aspect.get(aspect_ratio, "1920x1080")
    width, height = size.split("x")
    total_duration = max(5, sum(int(scene["duration"]) for scene in scenes))

    safe_text = textwrap.shorten(
        " | ".join(str(scene["caption"]) for scene in scenes),
        width=180,
        placeholder="...",
    ).replace("'", "").replace(":", "\\:")

    command = [
        settings.ffmpeg_path,
        "-y",
        "-f", "lavfi",
        "-i", f"color=c=0x111827:s={size}:r=30:d={total_duration}",
        "-vf",
        f"drawtext=text='{safe_text}':fontcolor=white:fontsize={48 if height == '1920' else 42}:"
        f"x=(w-text_w)/2:y=(h-text_h)/2",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-t", str(total_duration),
        "-movflags", "+faststart",
        str(output),
    ]

    try:
        subprocess.run(command, check=True, capture_output=True, timeout=120)
        return output, None
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        return output, f"FFmpeg render failed: {exc}"
