"""Thumbnail generator — first AI image + bold title text overlay (1280x720)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def find_font(size: int = 80) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_thumbnail(image_path: str, title: str, out_path) -> str:
    """Generate a 1280x720 JPEG thumbnail from image + title text overlay."""
    W, H = 1280, 720
    if image_path and Path(image_path).exists():
        img = Image.open(image_path).convert("RGB").resize((W, H))
    else:
        img = Image.new("RGB", (W, H), (15, 23, 42))

    # Dark gradient overlay at bottom for text contrast
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    # Solid darker strip from y=540 down
    od.rectangle([(0, 540), (W, H)], fill=(0, 0, 0, 200))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(img)
    font = find_font(72)
    # Word-wrap the title (max ~28 chars per line, 2 lines max)
    title = (title or "").strip()
    lines = []
    cur = ""
    for word in title.split():
        if len(cur) + len(word) + 1 <= 28:
            cur = (cur + " " + word).strip()
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    lines = lines[:2]
    # Vertical center text in the dark strip
    y = 560
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        x = max(20, (W - w) // 2)
        # Shadow
        draw.text((x + 3, y + 3), line, fill=(0, 0, 0), font=font)
        draw.text((x, y), line, fill=(255, 220, 30), font=font)
        y += 80

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path), "JPEG", quality=90)
    print(f"[thumbnail] Wrote {out_path}")
    return str(out_path)


if __name__ == "__main__":
    make_thumbnail("", "Mehnat — ek sachi kahani jo aapko hil degi", "/tmp/thumb_test.jpg")
