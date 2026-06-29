#!/usr/bin/env python3
"""find_clips.py — Analyze transcript and identify highlight clips for reels.

Usage:
    python scripts/find_clips.py <video-id> [--max-clips N] [--min-duration S] [--max-duration S]

Reads transcript from output/transcripts/<video-id>.json
Writes clip candidates to output/clips/<video-id>_clips.json
"""
import json
import sys
import re
from pathlib import Path

REPO_DIR = Path(__file__).parent.parent
TRANSCRIPT_DIR = REPO_DIR / "output" / "transcripts"
CLIPS_DIR = REPO_DIR / "output" / "clips"

# Clip detection patterns — keywords that signal high-value moments
CLIP_SIGNALS = {
    "key_teaching_moment": [
        r"the (?:number one|biggest|most important|main) (?:thing|mistake|factor|reason)",
        r"always (?:make sure|remember|check|do|use)",
        r"never (?:do|make|use|skip)",
        r"here'?s (?:what|how|why|the)",
        r"the (?:secret|trick|hack|strategy|formula)",
        r"this is (?:why|how|what) (?:you|we|they)",
    ],
    "actionable_tip": [
        r"(?:you should|you need to|make sure you|don'?t forget to)",
        r"step (?:one|two|three|1|2|3)",
        r"first,? (?:you|we|go|check|look)",
        r"then (?:you|we|go|check|look|just)",
        r"(?:pro tip|quick tip|important tip)",
    ],
    "common_mistake": [
        r"(?:the )?(?:biggest|most common|worst|typical) mistake",
        r"people (?:always|usually|often|tend to) (?:make|do|think|assume)",
        r"don'?t (?:ever|make the mistake|fall for|do this)",
        r"(?:wrong|incorrect|bad) (?:way|approach|strategy|idea)",
    ],
    "quick_win": [
        r"(?:quick|easy|simple|fast) (?:way|fix|solution|win|result)",
        r"in (?:under )?\d+ (?:minutes?|seconds?|steps?|clicks?)",
        r"(?:immediately|instantly|right away) (?:see|get|notice|start)",
    ],
    "memorable_quote": [
        r"(?:if you|when you) (?:don'?t|do|can'?t|stop)",
        r"(?:the difference between|what separates)",
        r"(?:money|revenue|profit|sales) (?:comes from|is made|grows)",
    ]
}


def find_clips(video_id: str, max_clips: int = 10,
               min_duration: float = 15, max_duration: float = 60) -> list:
    """Analyze transcript and find clip candidates."""
    transcript_file = TRANSCRIPT_DIR / f"{video_id}.json"
    if not transcript_file.exists():
        print(f"Error: Transcript not found: {transcript_file}")
        print("Run transcript.py first.")
        sys.exit(1)

    with open(transcript_file) as f:
        data = json.load(f)

    lines = data.get("lines", [])
    if not lines:
        print("Error: Empty transcript")
        return []

    # Score each position in the transcript
    candidates = []
    for i, line in enumerate(lines):
        text = line["text"].lower()
        score = 0
        matched_types = []

        for clip_type, patterns in CLIP_SIGNALS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    score += 2
                    if clip_type not in matched_types:
                        matched_types.append(clip_type)

        # Also score based on context (surrounding lines)
        context_start = max(0, i - 2)
        context_end = min(len(lines), i + 3)
        context_text = " ".join(l["text"].lower() for l in lines[context_start:context_end])

        for clip_type, patterns in CLIP_SIGNALS.items():
            for pattern in patterns:
                if re.search(pattern, context_text, re.IGNORECASE):
                    score += 1
                    break

        if score >= 2:
            candidates.append({
                "position": i,
                "start_line": line["start"],
                "text": line["text"],
                "score": score,
                "types": matched_types
            })

    # Sort by score descending
    candidates.sort(key=lambda x: x["score"], reverse=True)

    # Convert to clip segments with time ranges
    clips = []
    used_ranges = []

    for cand in candidates[:max_clips * 2]:  # Check more candidates
        # Find good start/end around this line
        start_time = cand["start_line"]
        end_time = start_time + 30  # Default 30s clip

        # Extend to nearby sentences
        for j in range(cand["position"], min(cand["position"] + 15, len(lines))):
            if lines[j]["start"] - start_time >= max_duration:
                end_time = lines[j]["start"]
                break
            end_time = lines[j]["start"]

        # Trim to max duration
        if end_time - start_time > max_duration:
            end_time = start_time + max_duration

        # Ensure minimum duration
        if end_time - start_time < min_duration:
            end_time = start_time + min_duration

        # Check overlap with existing clips
        overlap = False
        for (us, ue) in used_ranges:
            if start_time < ue and end_time > us:
                overlap = True
                break

        if not overlap:
            clips.append({
                "start": round(start_time, 2),
                "end": round(end_time, 2),
                "duration": round(end_time - start_time, 2),
                "hook_text": cand["text"][:80],
                "score": cand["score"],
                "types": cand["types"]
            })
            used_ranges.append((start_time, end_time))

        if len(clips) >= max_clips:
            break

    # Sort by start time
    clips.sort(key=lambda x: x["start"])
    return clips


def main():
    if len(sys.argv) < 2:
        print("Usage: python find_clips.py <video-id> [--max-clips N]")
        sys.exit(1)

    video_id = sys.argv[1]
    max_clips = 10

    if "--max-clips" in sys.argv:
        idx = sys.argv.index("--max-clips")
        max_clips = int(sys.argv[idx + 1])

    print(f"Finding clips for: {video_id}")
    clips = find_clips(video_id, max_clips=max_clips)

    if not clips:
        print("No clip candidates found.")
        sys.exit(0)

    # Save clips
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    output_file = CLIPS_DIR / f"{video_id}_clips.json"
    with open(output_file, "w") as f:
        json.dump({
            "video_id": video_id,
            "total_clips": len(clips),
            "clips": clips
        }, f, indent=2)

    print(f"✓ Found {len(clips)} clip candidates")
    print(f"  Saved: {output_file}")
    print()
    for i, clip in enumerate(clips, 1):
        mins = int(clip["start"] // 60)
        secs = int(clip["start"] % 60)
        print(f"  {i}. [{mins:02d}:{secs:02d}] ({clip['duration']:.0f}s) — {clip['hook_text'][:60]}...")
        print(f"     Types: {', '.join(clip['types'])}")


if __name__ == "__main__":
    main()
