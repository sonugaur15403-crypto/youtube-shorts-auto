"""Main pipeline entry point.

Steps:
  1. Pick trending topic (or fallback to curated pool)
  2. Build Hindi motivational script
  3. Synthesize voiceover (gTTS)
  4. Generate AI images (Pollinations)
  5. Compose final video (moviepy)
  6. Upload to YouTube (or skip in dry-run)

Usage:
  python main.py             # full pipeline with upload
  python main.py --dry-run   # skip upload, just generate the video locally
"""
import sys
import argparse
from datetime import datetime
from pathlib import Path

from config import OUT_DIR, TARGET_DURATION, YOUTUBE_TAGS, YOUTUBE_PRIVACY, YOUTUBE_CATEGORY

from src.topic import pick_topic
from src.script import build_script
from src.tts import synthesize
from src.images import gen_batch
from src.compose import compose
from src.thumbnail import make_thumbnail
from src.upload import upload_video


def run(dry_run: bool = False) -> str | None:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    work = OUT_DIR / stamp
    work.mkdir(parents=True, exist_ok=True)
    print(f"=== Pipeline started — output dir: {work} ===\n")

    print("[1/6] Picking topic...")
    topic = pick_topic()
    print(f"   Topic: {topic}\n")

    print("[2/6] Building script...")
    s = build_script(topic)
    print(f"   Title: {s['title']}")
    print(f"   Lines: {len(s['lines'])}\n")

    print("[3/6] Synthesizing voiceover...")
    audio_path = synthesize(s["body"], work / "voice.mp3")
    print()

    print("[4/6] Generating images...")
    images = gen_batch(topic, work / "images", lines=s["lines"])
    print(f"   Generated: {len(images)} images\n")

    print("[5/6] Composing video...")
    video_path, dur = compose(work / "video.mp4", audio_path, images, TARGET_DURATION)
    print()

    thumb_path = make_thumbnail(images[0] if images else None, s["title"], work / "thumbnail.jpg")
    description = (
        f"{s['title']}\n\n{s['body']}\n\n"
        f"#shorts #motivation #hindi #inspiration #kahani #zindagi\n"
        f"Topic: {topic}\n"
    )

    if dry_run:
        print("[6/6] DRY-RUN: skipping upload.")
        print(f"\n=== DONE (dry-run) ===")
        print(f"Video: {video_path}")
        print(f"Thumbnail: {thumb_path}")
        print(f"Title: {s['title']}")
        return None

    print("[6/6] Uploading to YouTube...")
    try:
        vid = upload_video(
            video_path=video_path,
            title=s["title"],
            description=description,
            tags=YOUTUBE_TAGS + [topic, "shorts"],
            thumbnail_path=thumb_path,
            category=YOUTUBE_CATEGORY,
            privacy=YOUTUBE_PRIVACY,
        )
        print(f"\n=== DONE — uploaded: https://youtu.be/{vid} ===")
        return vid
    except Exception as e:
        print(f"\n=== UPLOAD FAILED ===")
        print(f"Error: {e}")
        print(f"Video is still saved at: {video_path}")
        print("You can upload it manually to YouTube Studio.")
        raise


def main():
    parser = argparse.ArgumentParser(description="YouTube Shorts auto-pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Skip the YouTube upload step")
    args = parser.parse_args()
    run(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
