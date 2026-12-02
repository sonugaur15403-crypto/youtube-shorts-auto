"""Image generation for the Shorts video.

Two modes (configurable via env):
  - IMAGE_MODE=poster (default): PIL-generated text-on-gradient motivational posters.
    No external API, no key, 100% reliable. Perfect for the "Stories/Quotes" niche.
  - IMAGE_MODE=pollinations: AI images via Pollinations. Set POLLINATIONS_TOKEN env
    var (free signup at pollinations.ai) — otherwise returns 402.

In poster mode, each image shows one line from the script over a cinematic
gradient, with subtle texture. The video then becomes a "narrated poem" style
which is extremely popular for Hindi motivational shorts.
"""
import os
import math
import random
import urllib.request
import urllib.parse
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from config import IMAGE_COUNT

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"

# === Config ===
IMAGE_MODE = os.environ.get("IMAGE_MODE", "poster").strip().lower()  # poster | pollinations
POLLINATIONS_TOKEN = os.environ.get("POLLINATIONS_TOKEN", "")
POLLINATIONS_URL = "https://image.pollinations.ai/prompt/{prompt}?width=1080&height=1920&nologo=true&seed={seed}&token={token}"
POLLINATIONS_TIMEOUT = 60

# Video dimensions
W, H = 1080, 1920

# === Color palettes for posters ===
PALETTES = [
    # (top_color, bottom_color, text_color, accent_color)
    ((25, 25, 112),   (5, 5, 30),     (255, 255, 255), (255, 220, 50)),    # midnight gold
    ((70, 30, 100),   (20, 10, 40),   (255, 240, 220), (255, 130, 200)),  # purple sunset
    ((20, 50, 90),    (5, 15, 35),    (255, 255, 255), (100, 200, 255)),  # deep ocean
    ((80, 20, 20),    (20, 5, 5),     (255, 255, 240), (255, 180, 100)),  # fire ember
    ((15, 60, 30),    (5, 20, 10),    (240, 255, 240), (180, 255, 130)),  # forest dawn
    ((60, 60, 60),    (10, 10, 10),   (255, 255, 255), (255, 100, 100)),  # steel rose
    ((40, 20, 60),    (10, 5, 20),    (255, 230, 255), (200, 100, 255)),  # royal violet
]


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in candidates:
        if c and Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _word_wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def _make_poster(text: str, out_path, palette_idx: int, subtitle: str = "") -> str:
    """Generate one text-on-gradient poster."""
    top_c, bot_c, txt_c, acc_c = PALETTES[palette_idx % len(PALETTES)]
    img = Image.new("RGB", (W, H), top_c)

    # Vertical gradient: top_color -> bot_color
    for y in range(H):
        t = y / H
        r = int(top_c[0] * (1 - t) + bot_c[0] * t)
        g = int(top_c[1] * (1 - t) + bot_c[1] * t)
        b = int(top_c[2] * (1 - t) + bot_c[2] * t)
        ImageDraw.Draw(img).line([(0, y), (W, y)], fill=(r, g, b))

    # Subtle radial vignette / glow at center
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(400, 0, -8):
        alpha = int(20 * (1 - r / 400))
        gd.ellipse([(W//2 - r, H//2 - r), (W//2 + r, H//2 + r)], fill=(acc_c[0], acc_c[1], acc_c[2]))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    img = Image.blend(img, glow, 0.18)

    draw = ImageDraw.Draw(img)

    # Decorative top accent bar
    draw.rectangle([(W//2 - 80, 220), (W//2 + 80, 226)], fill=acc_c)

    # Main text (auto-sized to fit)
    text = text.strip()
    font_size = 110
    font = _font(font_size, bold=True)
    max_text_w = W - 160
    while font_size > 40:
        lines = _word_wrap(draw, text, font, max_text_w)
        total_h = len(lines) * (font_size + 18)
        if total_h < H * 0.55:
            break
        font_size -= 8
        font = _font(font_size, bold=True)
    else:
        lines = _word_wrap(draw, text, font, max_text_w)

    # Draw shadow + main text, centered
    y = (H - len(lines) * (font_size + 18)) // 2
    for ln in lines:
        bbox = draw.textbbox((0, 0), ln, font=font)
        w = bbox[2] - bbox[0]
        x = (W - w) // 2
        # shadow
        draw.text((x + 5, y + 5), ln, fill=(0, 0, 0), font=font)
        draw.text((x, y), ln, fill=txt_c, font=font)
        y += font_size + 18

    # Subtitle (smaller, accent color) — e.g. channel name or topic
    if subtitle:
        sub_font = _font(48, bold=False)
        bbox = draw.textbbox((0, 0), subtitle, font=sub_font)
        sw = bbox[2] - bbox[0]
        sx = (W - sw) // 2
        draw.text((sx + 3, H - 240 + 3), subtitle, fill=(0, 0, 0), font=sub_font)
        draw.text((sx, H - 240), subtitle, fill=acc_c, font=sub_font)

    # Bottom watermark accent line
    draw.rectangle([(80, H - 180), (W - 80, H - 176)], fill=acc_c)

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path), "JPEG", quality=88)
    return str(out_path)


def _make_pollinations(prompt: str, out_path, seed: int = None, retries: int = 2) -> str:
    """Generate one AI image via Pollinations (needs POLLINATIONS_TOKEN)."""
    if not POLLINATIONS_TOKEN:
        raise RuntimeError("POLLINATIONS_TOKEN env var not set — required for pollinations mode")
    if seed is None:
        seed = random.randint(1, 99999)
    url = POLLINATIONS_URL.format(
        prompt=urllib.parse.quote(prompt[:500]),
        seed=seed,
        token=POLLINATIONS_TOKEN,
    )
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=POLLINATIONS_TIMEOUT) as r:
                data = r.read()
            if len(data) < 1000:
                raise ValueError(f"too small: {len(data)}")
            Path(out_path).write_bytes(data)
            print(f"[images] pollinations OK {out_path} ({len(data)} bytes)")
            return str(out_path)
        except Exception as e:
            last = e
            print(f"[images] pollinations attempt {attempt+1} failed: {e}")
            import time
            time.sleep(3)
    raise RuntimeError(f"pollinations failed: {last}")


def gen_batch(topic: str, dir_, lines: list[str] = None, channel_name: str = "MOTIVATION DAILY") -> list[str]:
    """Generate IMAGE_COUNT images.
    
    In poster mode: one poster per script line (falls back to repeated topic if lines too few).
    In pollinations mode: AI background images.
    """
    dir_ = Path(dir_)
    dir_.mkdir(parents=True, exist_ok=True)
    paths = []

    if IMAGE_MODE == "pollinations":
        prompts = [
            f"cinematic motivational background, {topic}, dramatic lighting, vertical poster, no text, no watermark",
            f"epic landscape, {topic} mood, golden hour, lone figure silhouette, no text",
            f"abstract emotional scene, {topic}, deep colors, cinematic, no text",
            f"powerful nature scene, {topic}, mountains and sky, no text",
            f"warm intimate moment, {topic}, cinematic color grade, no text",
        ][:IMAGE_COUNT]
        for i, p in enumerate(prompts):
            out = dir_ / f"img_{i:02d}.jpg"
            try:
                _make_pollinations(p, out)
                paths.append(str(out))
            except Exception as e:
                print(f"[images] skipping {i}: {e}")
    else:
        # Poster mode: text-on-gradient
        if not lines:
            lines = [topic, topic, topic, topic, topic]
        # Cycle lines if fewer than IMAGE_COUNT
        while len(lines) < IMAGE_COUNT:
            lines = lines + lines
        lines = lines[:IMAGE_COUNT]
        for i, ln in enumerate(lines):
            out = dir_ / f"img_{i:02d}.jpg"
            _make_poster(ln, out, palette_idx=i, subtitle=channel_name)
            print(f"[images] poster {i+1}/{IMAGE_COUNT}: {out}")
            paths.append(str(out))

    if not paths:
        raise RuntimeError("no images generated")
    return paths


if __name__ == "__main__":
    ps = gen_batch("Himmat", "/tmp/test_imgs", lines=["Himmat rakho, manzil mil jaayegi", "Girna seekhna hai", "Aaj karo, kal nahi"])
    print("Generated:", ps)
