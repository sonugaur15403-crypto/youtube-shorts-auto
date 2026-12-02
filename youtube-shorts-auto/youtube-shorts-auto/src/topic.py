"""Topic picker — fetches daily trending searches from Google Trends RSS (India).

Falls back to a curated motivational word pool if RSS is unreachable or if all
trends are in non-Latin scripts (Tamil/Telugu/Bengali etc.) that wouldn't fit
the Hindi narration.

No API key needed.
"""
import urllib.request
import xml.etree.ElementTree as ET
import random
import re

from config import TRENDS_RSS, TRENDS_TIMEOUT, FALLBACK_TOPICS

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def _clean(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def _is_latin(text: str) -> bool:
    """True if text is mostly Latin/numbers/spaces (Hindi-channel-friendly)."""
    if not text:
        return False
    latin_chars = sum(1 for c in text if c.isascii() and (c.isalnum() or c.isspace()))
    return latin_chars / len(text) >= 0.8


def fetch_trending(limit: int = 30, latin_only: bool = True) -> list[str]:
    """Returns up to `limit` trending topics. Filters to Latin-script if requested."""
    try:
        req = urllib.request.Request(TRENDS_RSS, headers={"User-Agent": UA, "Accept": "application/rss+xml"})
        with urllib.request.urlopen(req, timeout=TRENDS_TIMEOUT) as r:
            raw = r.read().decode("utf-8", errors="ignore")
        root = ET.fromstring(raw)
        items = root.findall(".//item")
        out = []
        for it in items:
            title = it.findtext("title")
            if not title:
                continue
            t = _clean(title)
            if len(t) < 3:
                continue
            if latin_only and not _is_latin(t):
                continue
            out.append(t)
            if len(out) >= limit:
                break
        return out
    except Exception as e:
        print(f"[topic] RSS fetch failed: {e}")
        return []


def pick_topic() -> str:
    """Pick one trending topic. Falls back to curated pool if none usable."""
    trends = fetch_trending(latin_only=True)
    if trends:
        choice = random.choice(trends[:20])
        print(f"[topic] Picked from {len(trends)} Latin trends: {choice!r}")
        return choice
    choice = random.choice(FALLBACK_TOPICS)
    print(f"[topic] No usable trends — fallback: {choice!r}")
    return choice


if __name__ == "__main__":
    all_trends = fetch_trending(latin_only=False)
    latin_trends = fetch_trending(latin_only=True)
    print(f"All trends: {len(all_trends)}, Latin-only: {len(latin_trends)}")
    print("Sample Latin:", latin_trends[:10])
    print("Picked:", pick_topic())
