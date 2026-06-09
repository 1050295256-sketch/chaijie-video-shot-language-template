#!/usr/bin/env python3
"""Extract metadata and visual frames for short-video shot-language analysis."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path


MAX_DURATION_SECONDS = 20.0


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=True)


def require_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"Missing required tool: {name}")


def is_url(value: str) -> bool:
    parsed = urllib.parse.urlparse(value)
    return parsed.scheme in {"http", "https"}


def download_url(url: str, tmpdir: Path) -> Path:
    parsed = urllib.parse.urlparse(url)
    suffix = Path(parsed.path).suffix or ".mp4"
    target = tmpdir / f"input{suffix}"
    urllib.request.urlretrieve(url, target)
    return target


def probe(video_path: Path) -> dict:
    result = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(video_path),
        ]
    )
    return json.loads(result.stdout)


def get_duration(metadata: dict) -> float:
    duration = metadata.get("format", {}).get("duration")
    if duration is not None:
        return float(duration)
    for stream in metadata.get("streams", []):
        if stream.get("duration") is not None:
            return float(stream["duration"])
    raise SystemExit("Could not determine video duration.")


def extract_frames(video_path: Path, frames_dir: Path, interval: float) -> None:
    frames_dir.mkdir(parents=True, exist_ok=True)
    pattern = frames_dir / "frame_%04d.jpg"
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(video_path),
            "-vf",
            f"fps=1/{interval}",
            "-q:v",
            "2",
            str(pattern),
        ]
    )


def summarize_metadata(metadata: dict, source: str, duration: float) -> dict:
    video_stream = next((s for s in metadata.get("streams", []) if s.get("codec_type") == "video"), {})
    return {
        "source": source,
        "duration_seconds": round(duration, 3),
        "width": video_stream.get("width"),
        "height": video_stream.get("height"),
        "r_frame_rate": video_stream.get("r_frame_rate"),
        "codec_name": video_stream.get("codec_name"),
        "visual_analysis_only": True,
        "audio_ignored": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract frames from a video under 20 seconds.")
    parser.add_argument("input", help="Local video path or public direct video URL")
    parser.add_argument("--output", default="work/video-shot-analysis", help="Output directory")
    parser.add_argument("--interval", type=float, default=1.0, help="Frame interval in seconds")
    args = parser.parse_args()

    if args.interval <= 0:
        raise SystemExit("--interval must be greater than 0")

    require_tool("ffprobe")
    require_tool("ffmpeg")

    output_dir = Path(args.output).expanduser().resolve()
    frames_dir = output_dir / "frames"
    output_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        if is_url(args.input):
            video_path = download_url(args.input, tmpdir)
        else:
            video_path = Path(args.input).expanduser().resolve()
            if not video_path.exists():
                raise SystemExit(f"Input file not found: {video_path}")

        metadata = probe(video_path)
        duration = get_duration(metadata)
        if duration > MAX_DURATION_SECONDS:
            raise SystemExit(
                f"Video is {duration:.2f}s, which exceeds the {MAX_DURATION_SECONDS:.0f}s limit. "
                "Ask the user for a trimmed video or a specific segment."
            )

        extract_frames(video_path, frames_dir, args.interval)
        summary = summarize_metadata(metadata, args.input, duration)
        (output_dir / "metadata.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps({"output": str(output_dir), "frames": str(frames_dir)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
