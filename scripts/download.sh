#!/usr/bin/env bash
# download.sh — Download a YouTube video for reel processing
# Usage: ./scripts/download.sh <youtube-url-or-id> [output-dir]
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CONFIG="$REPO_DIR/config/config.yaml"
DEFAULT_OUTPUT="$REPO_DIR/output/downloads"

URL="${1:?Usage: download.sh <youtube-url-or-id> [output-dir]}"
OUTPUT_DIR="${2:-$DEFAULT_OUTPUT}"

mkdir -p "$OUTPUT_DIR"

echo "Downloading: $URL"
yt-dlp \
    --format "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best" \
    --merge-output-format mp4 \
    --output "$OUTPUT_DIR/%(id)s.%(ext)s" \
    --write-info-json \
    --write-thumbnail \
    --no-overwrites \
    "$URL"

# Find the downloaded file
VIDEO_ID=$(yt-dlp --get-id "$URL" 2>/dev/null || echo "")
if [ -n "$VIDEO_ID" ] && [ -f "$OUTPUT_DIR/$VIDEO_ID.mp4" ]; then
    echo ""
    echo "✓ Downloaded: $OUTPUT_DIR/$VIDEO_ID.mp4"
    echo "  Size: $(du -h "$OUTPUT_DIR/$VIDEO_ID.mp4" | cut -f1)"
    echo "  Duration: $(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$OUTPUT_DIR/$VIDEO_ID.mp4" 2>/dev/null | xargs printf '%.0f')s"
else
    # Fallback: find the most recent mp4
    LATEST=$(ls -t "$OUTPUT_DIR"/*.mp4 2>/dev/null | head -1)
    if [ -n "$LATEST" ]; then
        echo "✓ Downloaded: $LATEST"
    else
        echo "✗ Download failed"
        exit 1
    fi
fi
