#!/usr/bin/env bash
# batch.sh — Run full reel pipeline on multiple videos
# Usage: ./scripts/batch.sh <video-id-1> <video-id-2> ...
#    Or: ./scripts/batch.sh --wave <wave-number>
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SCRIPTS="$REPO_DIR/scripts"

# Wave mappings (wave number → video IDs)
declare -A WAVES
WAVES[18]="P__A2Vpz0mo 1oPkcgZL3rw auJCZ3G3has MknMh68tFus c24PTBckT0M ERjH18jc1EI DvEEIrH1UVw"
WAVES[17]="CPEDLTrhI1c 3MjD-OjnIk4 Qm_fvgTvfbk IiKHdlt3dQg 2uJ0KA8Axp0 EwnVwwWsICY yfv-CcCt9ww OA-YsLxZoCI"

VIDEO_IDS=()

# Parse args
if [ "${1:-}" = "--wave" ] && [ -n "${2:-}" ]; then
    WAVE_NUM="$2"
    if [ -n "${WAVES[$WAVE_NUM]+x}" ]; then
        VIDEO_IDS=(${WAVES[$WAVE_NUM]})
        echo "Processing Wave $WAVE_NUM: ${#VIDEO_IDS[@]} videos"
    else
        echo "Unknown wave: $WAVE_NUM"
        echo "Available waves: ${!WAVES[*]}"
        exit 1
    fi
else
    VIDEO_IDS=("$@")
fi

if [ ${#VIDEO_IDS[@]} -eq 0 ]; then
    echo "Usage: batch.sh <video-id-1> <video-id-2> ..."
    echo "       batch.sh --wave <wave-number>"
    exit 1
fi

TOTAL_CLIPS=0
TOTAL_REELS=0

for VID in "${VIDEO_IDS[@]}"; do
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  Processing: $VID"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    # Step 1: Transcript
    echo "[1/4] Extracting transcript..."
    python3 "$SCRIPTS/transcript.py" "$VID" || { echo "  Skipped (no subs)"; continue; }

    # Step 2: Find clips
    echo "[2/4] Finding clips..."
    python3 "$SCRIPTS/find_clips.py" "$VID" --max-clips 5 || continue

    # Count clips
    CLIPS_FILE="$REPO_DIR/output/clips/${VID}_clips.json"
    if [ ! -f "$CLIPS_FILE" ]; then
        echo "  No clips found, skipping"
        continue
    fi
    CLIP_COUNT=$(python3 -c "import json; print(json.load(open('$CLIPS_FILE'))['total_clips'])")
    echo "  Found $CLIP_COUNT clips"
    TOTAL_CLIPS=$((TOTAL_CLIPS + CLIP_COUNT))

    # Step 3: Export each clip as a reel
    echo "[3/4] Exporting reels..."
    for i in $(seq 0 $((CLIP_COUNT - 1))); do
        echo "  Exporting clip $((i+1))/$CLIP_COUNT..."
        python3 "$SCRIPTS/export_reel.py" "$VID" --clip-index "$i" || echo "  Failed clip $i"
    done

    # Count exported reels
    REEL_COUNT=$(ls "$REPO_DIR/output/reels/${VID}_reel_"*.mp4 2>/dev/null | wc -l)
    TOTAL_REELS=$((TOTAL_REELS + REEL_COUNT))

    echo "[4/4] Done: $REEL_COUNT reels exported"
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Batch Complete!"
echo "  Videos: ${#VIDEO_IDS[@]}"
echo "  Clips: $TOTAL_CLIPS"
echo "  Reels: $TOTAL_REELS"
echo "  Output: $REPO_DIR/output/reels/"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
