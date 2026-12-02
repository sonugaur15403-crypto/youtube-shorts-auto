"""Central config for the YouTube Shorts auto pipeline."""
import os
from pathlib import Path

# === Paths ===
ROOT = Path(__file__).parent.resolve()
ASSET_DIR = ROOT / "assets"
OUT_DIR = ROOT / "out"
DATA_DIR = ROOT / "data"
for d in (ASSET_DIR, OUT_DIR, DATA_DIR):
    d.mkdir(parents=True, exist_ok=True)

# === Secrets (from env / GitHub Secrets) ===
YT_CLIENT_SECRET_ENV = os.environ.get("YT_CLIENT_SECRET", "")  # full JSON string
YT_TOKEN_ENV = os.environ.get("YT_TOKEN", "")                   # full JSON string

# Local fallback paths (only used in first_auth / local run)
CLIENT_SECRET_FILE = ROOT / "client_secret.json"
TOKEN_FILE = ROOT / "token.json"

# === Video Settings ===
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
FPS = 30
TARGET_DURATION = 45  # seconds (Shorts < 60s)

# === TTS ===
TTS_LANG = "hi"
TTS_TLD = "co.in"  # Indian accent

# === Image Generation ===
IMAGE_API = "https://image.pollinations.ai/prompt/{prompt}?width=1080&height=1920&nologo=true&seed={seed}"
IMAGE_COUNT = 5
IMAGE_TIMEOUT = 60
IMAGE_PROMPT_BASE = (
    "cinematic motivational background, dramatic lighting, vertical poster, "
    "highly detailed, no text, no watermark"
)

# === Topic Source ===
TRENDS_RSS = "https://trends.google.com/trending/rss?geo=IN"
TRENDS_TIMEOUT = 15
FALLBACK_TOPICS = [
    "Mehnat", "Sapne", "Himmat", "Vishwas", "Pareshani",
    "Safalta", "Sankalp", "Tyag", "Taqat", "Manzil",
    "Akele chalna", "Sabr ka phal", "Nakaamayi se seekhna",
    "Apne aap par vishwas", "Zindagi ka maqsad",
    "Chote kadam badi manzil", "Haar na manna",
    "Mehnat ka phal", "Apne sapne sach karna",
]

# === YouTube Upload ===
YOUTUBE_SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
YOUTUBE_CATEGORY = 22  # People & Blogs
YOUTUBE_PRIVACY = "public"  # public / unlisted / private
YOUTUBE_TAGS = ["motivation", "hindi motivation", "shorts", "inspirational", "kahani", "zindagi"]
