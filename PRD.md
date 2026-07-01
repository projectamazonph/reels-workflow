# PRD — YouTube Reels Workflow

**Version:** 1.0 | **Status:** Approved | **Last Updated:** 2026-07-02

---

## Product Overview

An automated pipeline that converts long-form YouTube training videos (30–60 min) into short-form vertical reels (15–60 sec) optimized for YouTube Shorts, Instagram Reels, and TikTok. The pipeline handles download, transcription, AI-powered clip selection, trimming, vertical reformatting, subtitle overlay, and export.

**Core Value Proposition:** One long video → multiple short-form clips with zero manual editing.

---

## Pipeline Stages

```
Download → Transcript → AI Clip Selection → Trim → Vertical Reformat → Subtitles → Export
```

| Stage | Description | Status |
|-------|-------------|--------|
| **Download** | yt-dlp downloads full video + audio | ✅ Built |
| **Transcript** | Whisper/ASR generates timestamped transcript | ✅ Built |
| **AI Clip Selection** | AI identifies best 15-60 sec clips based on content | 🟡 In Progress |
| **Trim** | FFmpeg trims clips to selected segments | ✅ Built |
| **Vertical Reformat** | 9:16 aspect ratio with smart cropping | ✅ Built |
| **Text Overlay** | Burn subtitles + captions onto video | ✅ Built |
| **Export** | Output optimized for Shorts/Reels/TikTok | ✅ Built |

---

## Target Audience

- **Content creators** repurposing long-form YouTube into short-form
- **Coaches/trainers** with video libraries wanting Shorts/Reels presence
- **Social media managers** scaling content output

---

## Feature List

| Feature | Status |
|---------|--------|
| YouTube video download (yt-dlp) | ✅ |
| Audio extraction + Whisper transcription | ✅ |
| FFmpeg-based trimming | ✅ |
| Vertical crop to 9:16 | ✅ |
| SRT subtitle burning | ✅ |
| Text overlay with styling | ✅ |
| Output optimized for Shorts/Reels/TikTok | ✅ |
| Channel guide (content strategy) | ✅ |
| Content calendar for reel scheduling | ✅ |

---

## Technical Stack

| Layer | Technology |
|-------|-----------|
| **Download** | yt-dlp |
| **Transcription** | Whisper (local or API) |
| **Video Processing** | FFmpeg |
| **AI Clip Selection** | LLM (planned) |
| **Config** | YAML |
| **Output** | MP4 (vertical, 1080×1920) |
