#!/usr/bin/env python3
"""Generate YouTube thumbnails for all 192 videos.

Reads: output/seo-metadata.json
Writes: output/thumbnails/<video_id>.png (1280x720)

Category color schemes:
  Wave Training: Blue gradient + yellow text
  Elite Program: Black + gold text
  PPC Strategy: Dark green + white text
  Sponsored Ads: Red + white text
  1-on-1 Coaching: Purple + white text
  General: Dark gray + blue text
"""
import json, math, re, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# ── Paths ──
SEO_FILE = Path("/storage/emulated/0/Hermes Projects/reels-workflow/output/seo-metadata.json")
OUT_DIR = Path("/storage/emulated/0/Hermes Projects/reels-workflow/output/thumbnails")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ── Fonts ──
FONT_BOLD = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
FONT_REG = "/usr/share/fonts/truetype/freefont/FreeSans.ttf"

def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
    except:
        return ImageFont.load_default()

# ── Dimensions ──
W, H = 1280, 720

# ── Color Schemes ──
SCHEMES = {
    "Wave Training": {
        "bg_top": (20, 25, 70),
        "bg_bot": (10, 15, 50),
        "accent": (245, 197, 24),
        "text_main": (255, 255, 255),
        "text_sub": (200, 200, 220),
        "badge_bg": (245, 197, 24),
        "badge_text": (10, 10, 30),
    },
    "Elite Program": {
        "bg_top": (15, 10, 5),
        "bg_bot": (30, 20, 10),
        "accent": (212, 175, 55),
        "text_main": (255, 255, 255),
        "text_sub": (212, 175, 55),
        "badge_bg": (212, 175, 55),
        "badge_text": (10, 10, 10),
    },
    "PPC Strategy": {
        "bg_top": (10, 40, 15),
        "bg_bot": (5, 25, 10),
        "accent": (0, 200, 80),
        "text_main": (255, 255, 255),
        "text_sub": (150, 255, 180),
        "badge_bg": (0, 200, 80),
        "badge_text": (10, 10, 10),
    },
    "Sponsored Ads": {
        "bg_top": (60, 10, 10),
        "bg_bot": (40, 5, 5),
        "accent": (255, 80, 80),
        "text_main": (255, 255, 255),
        "text_sub": (255, 150, 150),
        "badge_bg": (255, 80, 80),
        "badge_text": (255, 255, 255),
    },
    "1-on-1 Coaching": {
        "bg_top": (30, 15, 50),
        "bg_bot": (20, 10, 35),
        "accent": (180, 120, 255),
        "text_main": (255, 255, 255),
        "text_sub": (200, 180, 255),
        "badge_bg": (180, 120, 255),
        "badge_text": (10, 10, 10),
    },
    "General": {
        "bg_top": (25, 25, 35),
        "bg_bot": (15, 15, 25),
        "accent": (100, 160, 255),
        "text_main": (255, 255, 255),
        "text_sub": (150, 180, 255),
        "badge_bg": (100, 160, 255),
        "badge_text": (10, 10, 10),
    },
}


def gradient_bg(draw, top_color, bot_color):
    """Draw vertical gradient background."""
    for y in range(H):
        ratio = y / H
        r = int(top_color[0] * (1 - ratio) + bot_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bot_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bot_color[2] * ratio)
        draw.line([(0, y), (W, y)], fill=(r, g, b))


def draw_rounded_rect(draw, xy, radius, fill):
    """Draw a rounded rectangle."""
    x0, y0, x1, y1 = xy
    draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
    draw.rectangle([x0, y0 + radius, x1, y1 - radius], fill=fill)
    draw.pieslice([x0, y0, x0 + 2*radius, y0 + 2*radius], 180, 270, fill=fill)
    draw.pieslice([x1 - 2*radius, y0, x1, y0 + 2*radius], 270, 360, fill=fill)
    draw.pieslice([x0, y1 - 2*radius, x0 + 2*radius, y1], 90, 180, fill=fill)
    draw.pieslice([x1 - 2*radius, y1 - 2*radius, x1, y1], 0, 90, fill=fill)


def draw_text_with_shadow(draw, pos, text, fnt, fill, shadow_color=(0,0,0), shadow_offset=3):
    """Draw text with drop shadow."""
    x, y = pos
    # Shadow
    draw.text((x + shadow_offset, y + shadow_offset), text, font=fnt, fill=shadow_color)
    # Main
    draw.text((x, y), text, font=fnt, fill=fill)


def wrap_text(text, fnt, max_width, draw):
    """Wrap text to fit within max_width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=fnt)
        if bbox[2] - bbox[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def generate_thumbnail(video: dict) -> str:
    """Generate a thumbnail for one video."""
    vid_id = video["video_id"]
    category = video["category"]
    scheme = SCHEMES.get(category, SCHEMES["General"])

    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)

    # 1. Gradient background
    gradient_bg(draw, scheme["bg_top"], scheme["bg_bot"])

    # 2. Decorative elements
    # Accent bar at bottom
    draw.rectangle([0, H - 8, W, H], fill=scheme["accent"])

    # Corner accent shape
    for i in range(3):
        offset = i * 40
        draw.polygon([
            (W - 200 + offset, 0),
            (W, 0),
            (W, 200 - offset)
        ], fill=(*scheme["accent"], 30 + i * 10))

    # 3. Category badge (top-left)
    badge_text = category.upper()
    if video.get("wave"):
        badge_text = f"WAVE {video['wave']}"
    elif video.get("elite_tier"):
        badge_text = f"ELITE {video['elite_tier']}"
    elif "1-on-1" in category:
        badge_text = "1-ON-1 COACHING"
    elif "Sponsored" in category:
        badge_text = "SPONSORED ADS"

    badge_font = font(28)
    badge_bbox = draw.textbbox((0, 0), badge_text, font=badge_font)
    badge_w = badge_bbox[2] - badge_bbox[0] + 40
    badge_h = badge_bbox[3] - badge_bbox[1] + 20

    draw_rounded_rect(draw, (40, 40, 40 + badge_w, 40 + badge_h), 8, scheme["badge_bg"])
    draw.text((60, 48), badge_text, font=badge_font, fill=scheme["badge_text"])

    # 4. Session number (large, right side)
    if video.get("session"):
        session_text = str(video["session"])
        session_font = font(200)
        # Semi-transparent effect via lighter color
        session_color = tuple(min(255, c + 80) for c in scheme["bg_top"])
        draw.text((W - 280, 80), session_text, font=session_font, fill=session_color)

    # 5. Main title
    title = video.get("seo_title", video.get("original_title", ""))
    # Remove "| Project Amazon PH" suffix
    title = re.sub(r"\s*\|.*$", "", title).strip()
    # Remove wave/session prefix for cleaner look
    title = re.sub(r"^Amazon PPC Wave \d+ Session \d+\s*-?\s*", "", title).strip()

    title_font = font(56)
    title_lines = wrap_text(title, title_font, W - 160, draw)

    y_start = 180
    for i, line in enumerate(title_lines[:3]):
        draw_text_with_shadow(draw, (80, y_start + i * 70), line, title_font, scheme["text_main"])

    # 6. Subtitle / topic
    topic = video.get("topic", "")
    if topic and topic != title:
        sub_font = font(32, bold=False)
        draw.text((80, y_start + len(title_lines[:3]) * 70 + 20), topic, font=sub_font, fill=scheme["text_sub"])

    # 7. Channel branding (bottom-left)
    brand_font = font(24, bold=False)
    draw.text((80, H - 60), "Project Amazon PH", font=brand_font, fill=scheme["text_sub"])

    # 8. Play button indicator (center)
    cx, cy = W // 2, H // 2 + 80
    r = 35
    draw.polygon([
        (cx - r, cy - r),
        (cx + r, cy),
        (cx - r, cy + r)
    ], fill=(*scheme["accent"], 180))

    # Save
    out_path = OUT_DIR / f"{vid_id}.png"
    img.save(out_path, "PNG", quality=95)
    return str(out_path)


def main():
    with open(SEO_FILE) as f:
        data = json.load(f)

    videos = data["videos"]
    print(f"Generating {len(videos)} thumbnails...")

    success = 0
    errors = 0
    for i, v in enumerate(videos):
        try:
            generate_thumbnail(v)
            success += 1
            if (i + 1) % 20 == 0:
                print(f"  Progress: {i + 1}/{len(videos)}")
        except Exception as e:
            errors += 1
            print(f"  Error: {v['video_id']} — {e}")

    print(f"\nDone: {success} generated, {errors} errors")
    print(f"Output: {OUT_DIR}")


if __name__ == "__main__":
    main()
