#!/usr/bin/env python3
"""reformat.py — Convert a landscape video clip to vertical 9:16 format.

Usage:
    python scripts/reformat.py <input.mp4> [output.mp4] [--resolution 1080x1920]

Two modes:
  - Pad: Adds black bars (or blurred background) to fill 9:16
  - Crop: Crops center to fill 9:16

Default: Pad mode (preserves full frame)
"""
import json
import subprocess
import sys
from pathlib import Path

REPO_DIR = Path(__file__).parent.parent
CONFIG_PATH = REPO_DIR / "config" / "config.yaml"

# Default settings
DEFAULTS = {
    "resolution": "1080x1920",
    "pad_color": "black",
    "mode": "pad",  # pad or crop
}


def load_config() -> dict:
    """Load config or use defaults."""
    if CONFIG_PATH.exists():
        try:
            import yaml
            with open(CONFIG_PATH) as f:
                cfg = yaml.safe_load(f) or {}
            return cfg.get("reels", DEFAULTS)
        except ImportError:
            pass
    return DEFAULTS


def get_video_info(path: str) -> dict:
    """Get video dimensions and duration."""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_streams", "-show_format",
        path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    data = json.loads(result.stdout)

    video_stream = None
    for stream in data.get("streams", []):
        if stream.get("codec_type") == "video":
            video_stream = stream
            break

    if not video_stream:
        raise ValueError("No video stream found")

    return {
        "width": int(video_stream["width"]),
        "height": int(video_stream["height"]),
        "duration": float(data["format"]["duration"]),
        "codec": video_stream["codec_name"],
    }


def reformat_vertical(input_path: str, output_path: str = None,
                      resolution: str = "1080x1920", mode: str = "pad") -> str:
    """Convert video to vertical 9:16 format."""
    input_path = str(Path(input_path).resolve())

    if output_path is None:
        p = Path(input_path)
        output_path = str(p.parent / f"{p.stem}_vertical.mp4")

    info = get_video_info(input_path)
    target_w, target_h = map(int, resolution.split("x"))
    target_ratio = target_w / target_h  # 0.5625 for 9:16
    source_ratio = info["width"] / info["height"]

    print(f"Source: {info['width']}x{info['height']} ({source_ratio:.3f})")
    print(f"Target: {target_w}x{target_h} ({target_ratio:.3f})")
    print(f"Mode: {mode}")

    if mode == "crop":
        # Crop to fill 9:16, then resize
        if source_ratio > target_ratio:
            # Source is wider — crop sides
            crop_h = info["height"]
            crop_w = int(crop_h * target_ratio)
            x_offset = (info["width"] - crop_w) // 2
            vf = f"crop={crop_w}:{crop_h}:{x_offset}:0,scale={target_w}:{target_h}"
        else:
            # Source is taller — crop top/bottom
            crop_w = info["width"]
            crop_h = int(crop_w / target_ratio)
            y_offset = (info["height"] - crop_h) // 2
            vf = f"crop={crop_w}:{crop_h}:0:{y_offset},scale={target_w}:{target_h}"
    else:
        # Pad: Scale to fit, then add padding
        if source_ratio > target_ratio:
            # Source is wider — fit to width, pad height
            scale_w = target_w
            scale_h = int(target_w / source_ratio)
        else:
            # Source is taller — fit to height, pad width
            scale_h = target_h
            scale_w = int(target_h * source_ratio)

        vf = (
            f"scale={scale_w}:{scale_h}:force_original_aspect_ratio=decrease,"
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:color=black"
        )

    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        output_path
    ]

    print(f"Running: ffmpeg ...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        sys.exit(1)

    # Get output info
    out_info = get_video_info(output_path)
    size_mb = Path(output_path).stat().st_size / (1024 * 1024)

    print(f"✓ Output: {output_path}")
    print(f"  Resolution: {out_info['width']}x{out_info['height']}")
    print(f"  Duration: {out_info['duration']:.1f}s")
    print(f"  Size: {size_mb:.1f}MB")

    return output_path


def main():
    if len(sys.argv) < 2:
        print("Usage: python reformat.py <input.mp4> [output.mp4] [--mode pad|crop]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = None
    mode = "pad"
    resolution = "1080x1920"

    # Parse args
    args = sys.argv[2:]
    i = 0
    while i < len(args):
        if args[i] == "--mode" and i + 1 < len(args):
            mode = args[i + 1]
            i += 2
        elif args[i] == "--resolution" and i + 1 < len(args):
            resolution = args[i + 1]
            i += 2
        elif not args[i].startswith("--"):
            output_path = args[i]
            i += 1
        else:
            i += 1

    reformat_vertical(input_path, output_path, resolution, mode)


if __name__ == "__main__":
    main()
