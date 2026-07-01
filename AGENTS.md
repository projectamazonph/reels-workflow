# AGENTS.md — YouTube Reels Workflow

> **Automated YouTube→Reels pipeline** — turns long-form training videos into short-form vertical reels with AI clip selection, trimming, subtitles, and export.

## Identity

| Field | Value |
|-------|-------|
| **Owner** | Ryan Roland Dabao |
| **Purpose** | Repurpose YouTube training content into short-form social media reels |
| **Pipeline** | Download → Transcript → AI Clip Selection → Trim → Vertical Reformat → Subtitles → Export |

## Tech Stack

| Tool | Purpose |
|------|---------|
| **Python 3** | Pipeline orchestration |
| **FFmpeg** | Video processing (trim, reformat, subtitles) |
| **yt-dlp** | YouTube video downloading |
| **Whisper** (or equiv) | Audio transcription |
| **OpenAI/LLM** | AI clip selection from transcript |

## Directory Structure

```
reels-workflow/
├── config/               ← Pipeline configuration
├── scripts/              ← Python automation scripts
├── templates/            ← Video/reel templates
├── output/               ← Generated reels
├── setup.sh              ← Environment setup
├── requirements.txt      ← Python dependencies
└── WORKFLOW.md           ← Detailed pipeline documentation
```

## Pipeline Steps

1. **Download** — `yt-dlp` fetches the source video
2. **Transcribe** — Audio → text via Whisper
3. **AI Select** — LLM picks best clips based on transcript content
4. **Trim** — FFmpeg cuts selected segments
5. **Reformat** — Horizontal → 9:16 vertical with padding/blur
6. **Subtitle** — Burn SRT subtitles onto the reel
7. **Export** — Final reel output to `output/`

## Guardrails

### DO NOT
- ❌ Redownload already-processed videos without checking `output/` first
- ❌ Use copyrighted music without checking licensing
- ❌ Commit raw video files (use `.gitignore` for `.mp4`, `.mov`, etc.)

### DO
- ✅ Check `WORKFLOW.md` for the detailed step-by-step before running the pipeline
- ✅ Verify FFmpeg is available (`ffmpeg -version`)
- ✅ Run `setup.sh` on fresh environments
- ✅ Organize output by source video name

## Key Files

| File | Purpose |
|------|---------|
| `WORKFLOW.md` | Detailed pipeline documentation |
| `scripts/` | Python automation scripts |
| `config/` | Pipeline settings and parameters |
| `templates/` | Reusable video/reel templates |
| `requirements.txt` | Python dependencies |
| `setup.sh` | One-command environment setup |

---

*Updated: 2026-07-02 | Part of Ryan's Hermes Agent workspace*
