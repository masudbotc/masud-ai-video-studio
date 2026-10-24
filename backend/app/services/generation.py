from typing import Any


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
