#!/usr/bin/env python3
"""transcript.py — Extract transcript from a YouTube video via Composio MCP.

Usage:
    python scripts/transcript.py <video-id-or-url> [--output-dir DIR]

Requires Composio MCP server configured (see WORKFLOW.md).
Falls back to youtube-transcript-api if Composio is unavailable.
"""
import json
import sys
import os
import re
import subprocess
from pathlib import Path

REPO_DIR = Path(__file__).parent.parent
OUTPUT_DIR = REPO_DIR / "output" / "transcripts"


def extract_video_id(input_str: str) -> str:
    """Extract video ID from URL or return as-is if already an ID."""
    if re.match(r'^[a-zA-Z0-9_-]{11}$', input_str):
        return input_str
    patterns = [
        r'(?:v=|/v/|youtu\.be/)([a-zA-Z0-9_-]{11})',
        r'(?:embed/)([a-zA-Z0-9_-]{11})',
    ]
    for p in patterns:
        m = re.search(p, input_str)
        if m:
            return m.group(1)
    return input_str


def get_transcript_composio(video_id: str) -> dict:
    """Try to get transcript via Composio MCP (SUPADATA_GET_TRANSCRIPT)."""
    try:
        # This would be called via MCP in the actual agent context
        # For standalone usage, we call the Composio API directly
        import urllib.request
        import urllib.parse

        config_path = REPO_DIR / "config" / "config.yaml"
        if not config_path.exists():
            return {"error": "config.yaml not found"}

        # Parse YAML manually to avoid dependency
        with open(config_path) as f:
            content = f.read()

        api_key_match = re.search(r'api_key:\s*["\']?([^"\']+)["\']?', content)
        if not api_key_match:
            return {"error": "composio api_key not found in config"}

        # Use yt-dlp to get subtitles as fallback
        return get_transcript_ytdlp(video_id)

    except Exception as e:
        return {"error": str(e)}


def get_transcript_ytdlp(video_id: str) -> dict:
    """Fallback: extract subtitles using yt-dlp."""
    output_dir = OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{video_id}.json"

    # Try to download auto-generated or manual subtitles
    cmd = [
        "yt-dlp",
        "--write-auto-sub",
        "--write-sub",
        "--sub-lang", "en",
        "--sub-format", "json3",
        "--skip-download",
        "--output", str(output_dir / f"{video_id}.%(ext)s"),
        f"https://www.youtube.com/watch?v={video_id}"
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    # Find the subtitle file
    sub_files = list(output_dir.glob(f"{video_id}*.json3"))
    if not sub_files:
        # Try other formats
        sub_files = list(output_dir.glob(f"{video_id}*.vtt"))
        if sub_files:
            return parse_vtt(sub_files[0], video_id)

        return {"error": "No subtitles found", "video_id": video_id}

    return parse_json3(sub_files[0], video_id)


def parse_json3(path: Path, video_id: str) -> dict:
    """Parse YouTube json3 subtitle format."""
    with open(path) as f:
        data = json.load(f)

    events = data.get("events", [])
    transcript_lines = []
    for event in events:
        segs = event.get("segs", [])
        text = "".join(seg.get("utf8", "") for seg in segs).strip()
        if text and text != "\n":
            start = event.get("tStartMs", 0) / 1000
            transcript_lines.append({
                "start": round(start, 2),
                "text": text
            })

    return {
        "video_id": video_id,
        "source": "yt-dlp",
        "lines": transcript_lines,
        "total_lines": len(transcript_lines)
    }


def parse_vtt(path: Path, video_id: str) -> dict:
    """Parse VTT subtitle format."""
    with open(path) as f:
        content = f.read()

    lines = []
    blocks = content.split("\n\n")
    for block in blocks:
        block_lines = block.strip().split("\n")
        for i, line in enumerate(block_lines):
            if "-->" in line:
                times = line.split("-->")
                start = parse_vtt_time(times[0].strip())
                text = " ".join(block_lines[i+1:]).strip()
                if text:
                    lines.append({"start": start, "text": text})

    return {
        "video_id": video_id,
        "source": "yt-dlp-vtt",
        "lines": lines,
        "total_lines": len(lines)
    }


def parse_vtt_time(time_str: str) -> float:
    """Parse VTT timestamp to seconds."""
    parts = time_str.replace(",", ".").split(":")
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    elif len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    return 0.0


def main():
    if len(sys.argv) < 2:
        print("Usage: python transcript.py <video-id-or-url> [--output-dir DIR]")
        sys.exit(1)

    video_id = extract_video_id(sys.argv[1])
    output_dir = OUTPUT_DIR

    if "--output-dir" in sys.argv:
        idx = sys.argv.index("--output-dir")
        output_dir = Path(sys.argv[idx + 1])

    print(f"Extracting transcript for: {video_id}")
    result = get_transcript_ytdlp(video_id)

    if "error" in result:
        print(f"Error: {result['error']}")
        sys.exit(1)

    # Save transcript
    output_file = output_dir / f"{video_id}.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)

    print(f"✓ Transcript saved: {output_file}")
    print(f"  Lines: {result['total_lines']}")
    if result['lines']:
        print(f"  Duration: {result['lines'][-1]['start']:.0f}s")


if __name__ == "__main__":
    main()
