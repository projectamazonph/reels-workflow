# WORKFLOW.md — Agent Instructions for YouTube Reels Pipeline

**Read this file end-to-end before starting.** This document tells you exactly how to set up and run the YouTube reels creation workflow.

---

## Overview

This workflow converts long-form YouTube training videos (30-60 min) into short-form vertical reels (15-60 sec) suitable for YouTube Shorts, Instagram Reels, and TikTok.

**Pipeline:** Download → Transcript → Find Clips → Trim → Vertical Reformat → Text Overlay → Export

---

## Phase 1: Setup (One-time)

### 1.1 Install Dependencies

```bash
cd /path/to/reels-workflow
chmod +x setup.sh
./setup.sh
```

This installs:
- ffmpeg (video processing)
- yt-dlp (YouTube download)
- Python 3 with venv
- Node.js dependencies

### 1.2 Configure API Keys

```bash
cp config/config.example.yaml config/config.yaml
```

Edit `config/config.yaml` with:
- `composio.api_key` — From composio.dev dashboard
- `composio.user_id` — Your Composio user ID
- `youtube.channel_id` — Your YouTube channel ID

### 1.3 Verify Setup

```bash
# Check ffmpeg
ffmpeg -version

# Check yt-dlp
yt-dlp --version

# Check Python venv
source .venv/bin/activate
python --version
```

---

## Phase 2: Process a Single Video

For each YouTube video you want to turn into reels:

### Step 1: Download the video

```bash
./scripts/download.sh "https://www.youtube.com/watch?v=VIDEO_ID"
```

Or with just the video ID:
```bash
./scripts/download.sh "VIDEO_ID"
```

Output: `output/downloads/VIDEO_ID.mp4`

### Step 2: Extract transcript

```bash
python scripts/transcript.py VIDEO_ID
```

Output: `output/transcripts/VIDEO_ID.json`

The transcript file contains timestamped lines:
```json
{
  "video_id": "abc123",
  "lines": [
    {"start": 0.5, "text": "Welcome to this session"},
    {"start": 3.2, "text": "Today we'll cover PPC optimization"}
  ]
}
```

### Step 3: Find highlight clips

```bash
python scripts/find_clips.py VIDEO_ID --max-clips 5
```

Output: `output/clips/VIDEO_ID_clips.json`

The clip finder analyzes the transcript for:
- **Key teaching moments** — "The #1 mistake sellers make..."
- **Actionable tips** — "Always check your ACOS before..."
- **Common mistakes** — "People usually do this wrong..."
- **Quick wins** — "In 3 easy steps..."
- **Memorable quotes** — "The difference between..."

Each clip has a start time, end time, score, and hook text.

### Step 4: Review clip candidates

Read the clips JSON and decide which ones to export:
```bash
cat output/clips/VIDEO_ID_clips.json | python -m json.tool
```

Or list them:
```bash
python scripts/find_clips.py VIDEO_ID
```

### Step 5: Export reels

Export a specific clip:
```bash
python scripts/export_reel.py VIDEO_ID --clip-index 0
```

This runs the full pipeline:
1. Trims the clip from source video
2. Converts to vertical 1080x1920
3. Adds hook text overlay
4. Exports final reel

Output: `output/reels/VIDEO_ID_reel_00.mp4`

---

## Phase 3: Batch Processing

### Process a Wave (multiple videos)

```bash
./scripts/batch.sh --wave 18
```

Available waves: 1, 2, 3, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18

### Process specific videos

```bash
./scripts/batch.sh VIDEO_ID_1 VIDEO_ID_ID_2 VIDEO_ID_3
```

---

## Phase 4: Customization

### Change text overlay

Edit `config/config.yaml`:
```yaml
reels:
  hook_text: "🔥 Your custom hook!"
  cta_text: "Follow for more!"
```

Or pass per-clip in the clips JSON:
```json
{
  "hook_text": "Custom text for this specific clip"
}
```

### Change resolution

```yaml
reels:
  resolution: "720x1280"  # Smaller file size
  # or
  resolution: "1080x1920" # Full HD (default)
```

### Change video quality

```yaml
reels:
  video_bitrate: "4M"      # Higher quality, larger files
  # or
  video_bitrate: "1M"      # Lower quality, smaller files
```

### Add subtitles

To burn subtitles from the transcript into the reel, you'll need to create an SRT file from the transcript JSON. The `export_reel.py` script handles this automatically if subtitles are available.

---

## Phase 5: Using with Composio MCP

If you have Composio MCP configured, you can use these tools:

### Search for tools
```
mcp_composio_COMPOSIO_SEARCH_TOOLS with query "youtube transcript"
```

### Execute YouTube tools
```
mcp_composio_COMPOSIO_MULTI_EXECUTE_TOOL with:
  tool_slug: "SUPADATA_GET_TRANSCRIPT"
  arguments: {"videoId": "VIDEO_ID"}
```

### Manage connections
```
mcp_composio_COMPOSIO_MANAGE_CONNECTIONS with:
  toolkits: ["youtube"]
```

---

## Troubleshooting

### "No subtitles found"
- Video may not have auto-generated captions
- Try a different video or manually create subtitles

### "Source video not found"
- Run `download.sh` first
- Check `output/downloads/` for the file

### "FFmpeg error"
- Ensure ffmpeg is installed: `ffmpeg -version`
- Check disk space: `df -h`
- Try re-encoding: the script uses `-c copy` first, falls back to re-encode

### "Text overlay special characters fail"
- The script escapes colons and quotes automatically
- If issues persist, use simpler text without special characters

### Large file sizes
- Increase CRF value in export script (default 23, try 28)
- Reduce resolution to 720x1280
- Lower video_bitrate in config

---

## Output Structure

```
output/
├── downloads/
│   └── VIDEO_ID.mp4          ← Raw download
├── transcripts/
│   └── VIDEO_ID.json         ← Timestamped transcript
├── clips/
│   └── VIDEO_ID_clips.json   ← Clip candidates
└── reels/
    └── VIDEO_ID_reel_00.mp4  ← Final vertical reel
    └── VIDEO_ID_reel_01.mp4  ← Second reel from same video
```

---

## Key Video IDs for Project Amazon PH

### Wave 18 (Most Recent)
| Title | Video ID |
|-------|----------|
| Wave 18 - Session 1 | P__A2Vpz0mo |
| Wave 18 - Session 2 | 1oPkcgZL3rw |
| Wave 18 - Session 3 | auJCZ3G3has |
| Wave 18 - Session 4 | MknMh68tFus |
| Wave 18 - Session 5 | c24PTBckT0M |
| Wave 18 - Session 6 | ERjH18jc1EI |
| Wave 18 - Session 7 | DvEEIrH1UVw |

### Wave 17
| Title | Video ID |
|-------|----------|
| Wave 17 - Session 1 | CPEDLTrhI1c |
| Wave 17 - Session 2 | 3MjD-OjnIk4 |
| Wave 17 - Session 3 | Qm_fvgTvfbk |
| Wave 17 - Session 4 | IiKHdlt3dQg |
| Wave 17 - Session 5 | 2uJ0KA8Axp0 |
| Wave 17 - Session 6 | EwnVwwWsICY |
| Wave 17 - Session 7 | yfv-CcCt9ww |
| Wave 17 - Session 8 | OA-YsLxZoCI |

---

## Status

- [x] Scripts created
- [x] Config template ready
- [x] Setup script ready
- [ ] First pilot run (Wave 18)
- [ ] Quality review
- [ ] Scale to all waves
