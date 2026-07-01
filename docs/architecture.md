# Architecture — YouTube Reels Workflow

## Pipeline Architecture

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ Download  │───▶│ Transcribe│───▶│ AI Select│───▶│ Trim     │───▶│ Reformat │───▶│ Export   │
│ (yt-dlp)  │    │ (Whisper) │    │ (LLM)    │    │ (FFmpeg) │    │ (FFmpeg) │    │ (MP4)    │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
```

## Directory Structure

```
reels-workflow/
├── config/               ← YAML configuration
│   └── config.example.yaml
├── scripts/              ← Pipeline scripts
│   ├── download.sh       ← yt-dlp wrapper
│   ├── transcribe.sh     ← Whisper wrapper
│   ├── trim.sh           ← FFmpeg trim
│   ├── vertical.sh       ← 9:16 aspect ratio
│   └── subtitle.sh       ← SRT burn-in
├── output/               ← Generated content
│   ├── downloads/        ← Raw downloaded videos
│   ├── transcripts/      ← SRT/VTT files
│   ├── clips/            ← Trimmed clips
│   └── reels/            ← Final vertical reels
├── setup.sh              ← Dependency installer
├── WORKFLOW.md           ← Full workflow instructions
├── AGENTS.md             ← AI agent context
└── docs/                 ← Documentation
```

## Technology Stack

| Tool | Purpose | Status |
|------|---------|--------|
| yt-dlp | YouTube video download | ✅ Installed |
| FFmpeg | Video/audio processing | ✅ Installed |
| Whisper | Speech-to-text transcription | ✅ Installed |
| Python 3 | Scripting and AI integration | ✅ Installed |
| LLM (planned) | AI clip selection | 📋 Planned |
