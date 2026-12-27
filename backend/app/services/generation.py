import json
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx

from app.config import settings


def generate_demo_story(prompt: str) -> dict[str, Any]:
    sentences = [part.strip() for part in re.split(r"(?<=[.!?।])\s+", prompt) if part.strip()]
    if not sentences:
        sentences = [prompt.strip() or "Create a short video"]
    chunks = [sentences[index:index + 2] for index in range(0, min(len(sentences), 8), 2)]
    scene_titles = ["Opening", "The Challenge", "The Idea", "The Benefit", "Next Step", "Conclusion"]
    scenes = [
        {
            "id": index,
            "title": scene_titles[min(index - 1, len(scene_titles) - 1)],
            "duration": 5,
            "visual": " ".join(chunk)[:160],
            "caption": " ".join(chunk)[:180]
        }
        for index, chunk in enumerate(chunks or [[prompt]], 1)
    ]

    return {
        "prompt": prompt,
        "summary": "A storyboard generated from the supplied script.",
        "script": " ".join(sentences),
        "scenes": scenes,
        "status": "automatic"
    }


def generate_story(prompt: str) -> dict[str, Any]:
    if not settings.enable_ai_generation:
        return generate_demo_story(prompt)

    system_prompt = (
        "Create a concise short-form video storyboard. Return strict JSON with keys "
        "summary, script, scenes. Each scene has title, duration (3-8 seconds), "
        "visual, and caption."
    )
    if settings.ai_provider == "gemini" and settings.gemini_api_key:
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
            headers={"x-goog-api-key": settings.gemini_api_key},
            json={
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            },
            timeout=45,
        )
        response.raise_for_status()
        content = response.json()["candidates"][0]["content"]["parts"][0]["text"]
    elif settings.ai_provider == "openai" and settings.openai_api_key:
        response = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": settings.openai_model,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=45,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
    else:
        return generate_demo_story(prompt)

    result = json.loads(content)
    normalized = []
    for index, scene in enumerate(result.get("scenes", [])[:8], 1):
        normalized.append({
            "id": index,
            "title": str(scene.get("title", f"Scene {index}"))[:100],
            "duration": max(3, min(10, int(scene.get("duration", 5)))),
            "visual": str(scene.get("visual", "Cinematic scene"))[:300],
            "caption": str(scene.get("caption", ""))[:300],
        })
    if not normalized:
        raise ValueError("AI provider returned no scenes")
    return {
        "prompt": prompt,
        "summary": str(result.get("summary", ""))[:500],
        "script": str(result.get("script", prompt))[:10000],
        "scenes": normalized,
        "status": "ai",
    }


def _download_pexels_video(query: str, target: Path, width: int) -> bool:
    if settings.stock_media_provider != "pexels" or not settings.pexels_api_key:
        return False
    response = httpx.get(
        "https://api.pexels.com/videos/search",
        headers={"Authorization": settings.pexels_api_key},
        params={"query": query[:100], "per_page": 5, "orientation": "portrait" if width < 1000 else "landscape"},
        timeout=20,
    )
    response.raise_for_status()
    videos = response.json().get("videos", [])
    for video in videos:
        files = sorted(
            video.get("video_files", []),
            key=lambda item: abs(int(item.get("width", width)) - width),
        )
        for file in files:
            link = file.get("link", "")
            if not link.startswith("https://"):
                continue
            if urlsplit(link).hostname not in {"videos.pexels.com", "images.pexels.com"}:
                continue
            downloaded = 0
            with httpx.stream("GET", link, follow_redirects=True, timeout=60) as asset:
                asset.raise_for_status()
                with target.open("wb") as file:
                    for chunk in asset.iter_bytes():
                        downloaded += len(chunk)
                        if downloaded > 40 * 1024 * 1024:
                            file.close()
                            target.unlink(missing_ok=True)
                            break
                        file.write(chunk)
                if 0 < downloaded <= 40 * 1024 * 1024:
                    return True
    return False


def _make_voiceover(script: str, target: Path, language: str | None, voice_name: str | None) -> None:
    if not script.strip():
        raise RuntimeError("A script is required to generate narration")

    is_bengali = (language or "").lower().startswith("bn")
    if is_bengali:
        voice = voice_name if voice_name and voice_name.startswith("bn-BD-") else "bn-BD-PradeepNeural"
        mp3_target = target.with_suffix(".mp3")
        edge = subprocess.run(
            [sys.executable, "-m", "edge_tts", "--voice", voice,
             "--text", script[:10000], "--write-media", str(mp3_target)],
            capture_output=True, timeout=120,
        )
        if edge.returncode == 0 and mp3_target.exists() and mp3_target.stat().st_size:
            convert = subprocess.run(
                [settings.ffmpeg_path, "-y", "-i", str(mp3_target),
                 "-ar", "24000", "-ac", "1", str(target)],
                capture_output=True, timeout=60,
            )
            mp3_target.unlink(missing_ok=True)
            if convert.returncode == 0 and target.exists() and target.stat().st_size:
                return

    executable = shutil.which("espeak-ng") or shutil.which("espeak")
    if not executable:
        raise RuntimeError("Bangla neural TTS failed and espeak-ng fallback is unavailable. Install edge-tts with internet access or espeak-ng.")
    voice = "bn" if is_bengali else (voice_name if voice_name in {"en", "en-us"} else "en")
    result = subprocess.run(
        [executable, "-v", voice, "-s", "145", "-w", str(target), script[:10000]],
        capture_output=True, timeout=60,
    )
    if result.returncode != 0 or not target.exists() or target.stat().st_size == 0:
        raise RuntimeError(f"Could not synthesize narration in the selected language ({voice})")


def render_mp4(
    scenes: list[dict[str, Any]],
    aspect_ratio: str,
    quality: str,
    script: str = "",
    language: str | None = None,
    voice_name: str | None = None,
) -> tuple[Path, str | None]:
    if not settings.enable_real_render:
        return Path(), "MP4 rendering is disabled; set ENABLE_REAL_RENDER=true"
    if not scenes:
        return Path(), "A storyboard is required before rendering"
    storage_dir = Path("storage/videos")
    storage_dir.mkdir(parents=True, exist_ok=True)
    output = storage_dir / f"{uuid.uuid4().hex}.mp4"

    dimensions = {
        "720p": {"9:16": "720x1280", "1:1": "720x720", "16:9": "1280x720"},
        "1080p": {"9:16": "1080x1920", "1:1": "1080x1080", "16:9": "1920x1080"},
        "4K": {"9:16": "2160x3840", "1:1": "2160x2160", "16:9": "3840x2160"},
    }
    size = dimensions.get(quality, dimensions["720p"]).get(aspect_ratio, "1280x720")
    width, height = (int(value) for value in size.split("x"))
    durations = [max(3, min(10, int(scene["duration"]))) for scene in scenes]
    try:
        with tempfile.TemporaryDirectory(prefix="masud-video-") as workdir:
            work = Path(workdir)
            command = [settings.ffmpeg_path, "-y"]
            filters = []
            total_duration = 0

            for index, (scene, duration) in enumerate(zip(scenes, durations)):
                asset = work / f"scene-{index}.mp4"
                if _download_pexels_video(str(scene.get("visual", "")), asset, width):
                    command.extend(["-i", str(asset)])
                else:
                    command.extend([
                        "-f", "lavfi", "-t", str(duration), "-i",
                        f"color=c=0x111827:s={size}:r=30",
                    ])

                caption = str(scene.get("caption", "")).replace("\x00", "")[:300]
                caption_path = work / f"caption-{index}.txt"
                caption_path.write_text(caption, encoding="utf-8")
                filters.append(
                    f"[{index}:v]scale={width}:{height}:force_original_aspect_ratio=increase,"
                    f"crop={width}:{height},fps=30,trim=duration={duration},"
                    f"setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={duration},"
                    f"drawtext=textfile='{caption_path}':"
                    f"fontcolor=white:fontsize={max(28, width // 24)}:"
                    f"x=(w-text_w)/2:y=h-text_h-80:box=1:boxcolor=black@0.55:boxborderw=16"
                    f"[v{index}]"
                )
                total_duration += duration

            joined = "".join(f"[v{i}]" for i in range(len(scenes)))
            filters.append(f"{joined}concat=n={len(scenes)}:v=1:a=0[outv]")
            narration = work / "narration.wav"
            _make_voiceover(script, narration, language, voice_name)
            command.extend(["-i", str(narration)])
            command.extend(["-filter_complex", ";".join(filters), "-map", "[outv]"])
            command.extend(["-map", f"{len(scenes)}:a:0", "-af", "apad", "-c:a", "aac"])
            command.extend([
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-pix_fmt", "yuv420p",
                "-t", str(total_duration),
                "-movflags", "+faststart",
                str(output),
            ])
            subprocess.run(command, check=True, capture_output=True, timeout=240)
        return output, None
    except (
        httpx.HTTPError,
        FileNotFoundError,
        RuntimeError,
        subprocess.CalledProcessError,
        subprocess.TimeoutExpired,
        ValueError,
    ) as exc:
        output.unlink(missing_ok=True)
        detail = exc.stderr.decode(errors="replace")[-1200:] if isinstance(exc, subprocess.CalledProcessError) and exc.stderr else str(exc)
        return output, f"Video production failed: {detail}"
