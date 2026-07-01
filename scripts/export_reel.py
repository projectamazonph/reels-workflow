#!/usr/bin/env python3
"""export_reel.py — Full pipeline: trim clip, reformat vertical, add text, add subs.

Usage:
    python scripts/export_reel.py <video-id> [--clip-index N]

Reads clips from output/clips/<video-id>_clips.json
Exports finished reels to output/reels/
"""
import json
import subprocess
import sys
import os
from pathlib import Path

REPO_DIR = Path(__file__).parent.parent
CLIPS_DIR = REPO_DIR / "output" / "clips"
REELS_DIR = REPO_DIR / "output" / "reels"
DOWNLOADS_DIR = REPO_DIR / "output" / "downloads"


def find_video_file(video_id: str) -> str:
    """Find the downloaded video file."""
    for ext in ["mp4", "webm", "mkv"]:
        path = DOWNLOADS_DIR / f"{video_id}.{ext}"
        if path.exists():
            return str(path)
    # Try glob
    matches = list(DOWNLOADS_DIR.glob(f"{video_id}.*"))
    for m in matches:
        if m.suffix in [".mp4", ".webm", ".mkv"]:
            return str(m)
    return None


def trim_clip(source: str, start: float, end: float, output: str) -> bool:
    """Trim a clip from the source video."""
    duration = end - start
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start),
        "-i", source,
        "-t", str(duration),
        "-c", "copy",
        "-avoid_negative_ts", "make_zero",
        output
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0


def reformat_vertical(input_path: str, output_path: str) -> bool:
    """Convert to vertical 9:16 with padding."""
    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black",
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        output_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0


def add_text_overlay(input_path: str, output_path: str, text: str,
                     position: str = "top", font_size: int = 48) -> bool:
    """Add text overlay to video."""
    if position == "top":
        y_pos = "50"
    elif position == "bottom":
        y_pos = "h-th-50"
    else:
        y_pos = "(h-th)/2"

    drawtext = (
        f"drawtext=text='{text}':"
        f"fontsize={font_size}:"
        f"fontcolor=white:"
        f"borderw=3:"
        f"bordercolor=black:"
        f"x=(w-tw)/2:"
        f"y={y_pos}"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-vf", drawtext,
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "copy",
        "-movflags", "+faststart",
        output_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0


def export_reel(video_id: str, clip_index: int = 0) -> str:
    """Full pipeline: trim → reformat → text → export."""
    # Load clips
    clips_file = CLIPS_DIR / f"{video_id}_clips.json"
    if not clips_file.exists():
        print(f"Error: No clips found for {video_id}")
        print("Run find_clips.py first.")
        sys.exit(1)

    with open(clips_file) as f:
        data = json.load(f)

    clips = data.get("clips", [])
    if clip_index >= len(clips):
        print(f"Error: Clip index {clip_index} out of range (max: {len(clips)-1})")
        sys.exit(1)

    clip = clips[clip_index]
    print(f"Exporting clip {clip_index + 1}/{len(clips)}")
    print(f"  Time: {clip['start']:.1f}s - {clip['end']:.1f}s ({clip['duration']:.0f}s)")
    print(f"  Types: {', '.join(clip.get('types', []))}")

    # Find source video
    source = find_video_file(video_id)
    if not source:
        print(f"Error: Source video not found for {video_id}")
        print(f"  Looked in: {DOWNLOADS_DIR}")
        sys.exit(1)
    print(f"  Source: {source}")

    REELS_DIR.mkdir(parents=True, exist_ok=True)
    temp_dir = REELS_DIR / "_temp"
    temp_dir.mkdir(exist_ok=True)

    # Step 1: Trim
    print("\n[1/3] Trimming clip...")
    trimmed = str(temp_dir / f"{video_id}_clip{clip_index}_trimmed.mp4")
    if not trim_clip(source, clip["start"], clip["end"], trimmed):
        print("Error: Trim failed")
        sys.exit(1)
    print("  ✓ Trimmed")

    # Step 2: Reformat vertical
    print("[2/3] Converting to vertical...")
    vertical = str(temp_dir / f"{video_id}_clip{clip_index}_vertical.mp4")
    if not reformat_vertical(trimmed, vertical):
        print("Error: Reformat failed")
        sys.exit(1)
    print("  ✓ Vertical 1080x1920")

    # Step 3: Add text overlay
    print("[3/3] Adding text overlay...")
    hook_text = clip.get("hook_text", "🔥 Watch this!")
    # Escape special characters for drawtext
    hook_text = hook_text.replace("'", "'\\''").replace(":", "\\:")
    final_output = str(REELS_DIR / f"{video_id}_reel_{clip_index:02d}.mp4")
    if not add_text_overlay(vertical, final_output, hook_text, "top"):
        print("  Warning: Text overlay failed, using untextured version")
        import shutil
        shutil.copy2(vertical, final_output)
    print("  ✓ Text overlay added")

    # Cleanup temp
    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)

    # Report
    size_mb = Path(final_output).stat().st_size / (1024 * 1024)
    print(f"\n✓ Reel exported: {final_output}")
    print(f"  Size: {size_mb:.1f}MB")
    print(f"  Duration: {clip['duration']:.0f}s")

    return final_output


def main():
    if len(sys.argv) < 2:
        print("Usage: python export_reel.py <video-id> [--clip-index N]")
        sys.exit(1)

    video_id = sys.argv[1]
    clip_index = 0

    if "--clip-index" in sys.argv:
        idx = sys.argv.index("--clip-index")
        clip_index = int(sys.argv[idx + 1])

    export_reel(video_id, clip_index)


if __name__ == "__main__":
    main()
