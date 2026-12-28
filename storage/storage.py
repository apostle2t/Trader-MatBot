"""
Saves the result of each step so that we don't process the same video twice.

data/<video_id>/description_<key>.md   what Gemini saw in the video
data/<video_id>/rules.json             the latest structured strategy notes

The key changes when the video prompt or model changes, so editing either one
makes the video get processed again.
"""
import hashlib
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def getVideoId(url: str) -> str:
    parsed = urlparse(url)
    parts = [p for p in parsed.path.split("/") if p]

    if parsed.hostname == "youtu.be":
        video_id = parts[0] if parts else ""
    elif len(parts) >= 2 and parts[0] in {"shorts", "embed", "live"}:
        video_id = parts[1]
    else:
        video_id = parse_qs(parsed.query).get("v", [""])[0]

    # The id becomes a folder name, so only accept the real YouTube format
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError(f"Could not find a video id in {url}")

    return video_id


def descriptionPath(url: str, prompt: str, model: str) -> Path:
    key = hashlib.sha256(f"{model}\n{prompt}".encode()).hexdigest()[:8]
    return DATA_DIR / getVideoId(url) / f"description_{key}.md"


def rulesPath(url: str) -> Path:
    return DATA_DIR / getVideoId(url) / "rules.json"


def save(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
