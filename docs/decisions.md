# Decisions — Reels Workflow

## Decision 1: Local-First Processing

**Context:** Video processing is compute-intensive and involves large files. Cloud processing adds latency and cost.

**Decision:** All processing runs locally using CLI tools (yt-dlp, FFmpeg, Whisper). No cloud dependencies for core pipeline.

**Consequences:**
- ✅ Full privacy (no upload to third parties)
- ✅ No recurring API costs
- ✅ Works offline
- ⚠️ Requires local GPU for fast Whisper transcription

## Decision 2: FFmpeg for Video Processing

**Context:** Need reliable, scriptable video editing with support for trimming, scaling, cropping, and subtitle burning.

**Decision:** FFmpeg as sole video processing engine — CLI-driven, scriptable, widely supported.

**Consequences:**
- ✅ Most powerful open-source video tool
- ✅ Single dependency for all video operations
- ✅ Well-documented and battle-tested
- ⚠️ Complex filter graphs for advanced operations
