# Development Plan — YouTube Reels Workflow

**Version:** 1.0 | **Status:** Active | **Last Updated:** 2026-07-02

---

## Architecture Overview

```
Input: Long YouTube video (30-60 min)
       │
       ▼
┌──────────────────┐
│  Phase 1: DL     │  yt-dlp → download video + audio
└──────────────────┘
       │
       ▼
┌──────────────────┐
│  Phase 2: Trans  │  Whisper → timestamped transcript
└──────────────────┘
       │
       ▼
┌──────────────────┐
│  Phase 3: Select │  AI → identify best 15-60 sec clips
└──────────────────┘
       │
       ▼
┌──────────────────┐
│  Phase 4: Trim   │  FFmpeg → cut clips to duration
└──────────────────┘
       │
       ▼
┌──────────────────┐
│  Phase 5: Format │  FFmpeg → vertical 9:16 crop
└──────────────────┘
       │
       ▼
┌──────────────────┐
│  Phase 6: Sub    │  FFmpeg → burn SRT subtitles + overlay
└──────────────────┘
       │
       ▼
Output: 5-10 vertical reels (15-60 sec each)
```

## Phase 1: Core Pipeline

**Status:** ✅ COMPLETE

| Stage | Tool | Status |
|-------|------|--------|
| YouTube download | yt-dlp | ✅ |
| Audio extraction | FFmpeg | ✅ |
| Transcription | Whisper | ✅ |
| Video trimming | FFmpeg | ✅ |
| Vertical reformat | FFmpeg | ✅ |
| Subtitle burn | FFmpeg | ✅ |
| Config system | YAML | ✅ |

## Phase 2: AI Clip Selection

**Status:** 🟡 IN PROGRESS

| Task | Priority |
|------|----------|
| AI model integration for clip selection | High |
| Transcript analysis for highlight detection | High |
| Auto-detect clip boundaries (sentences, topics) | High |
| Confidence scoring for recommended clips | Medium |

## Phase 3: Auto-Scheduling & Publishing

**Status:** 📋 PLANNED

| Task | Priority |
|------|----------|
| Content calendar integration | Medium |
| Batch processing for multiple videos | High |
| Auto-publish to YouTube Shorts / IG Reels | Low |
| Analytics dashboard (clip performance) | Low |
