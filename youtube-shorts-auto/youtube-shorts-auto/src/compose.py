"""Video composer — combines voiceover + AI images into a 1080x1920 vertical Short.

Uses moviepy for simplicity (wraps ffmpeg). Each image is shown for an equal
slice of the audio duration. Subtle Ken Burns zoom added for visual interest.
"""
from pathlib import Path
from moviepy.editor import (
    ImageClip,
    AudioFileClip,
    concatenate_videoclips,
)
from config import VIDEO_WIDTH, VIDEO_HEIGHT, FPS, TARGET_DURATION


def compose(video_out, audio_path: str, image_paths: list[str], target_duration: int = TARGET_DURATION) -> tuple[str, float]:
    """Compose the final video. Returns (output_path, actual_duration)."""
    if not image_paths:
        raise ValueError("need at least one image")

    audio = AudioFileClip(audio_path)
    if audio.duration > target_duration:
        audio = audio.subclip(0, target_duration)
    duration = float(audio.duration)

    per = duration / len(image_paths)

    clips = []
    for i, p in enumerate(image_paths):
        if not Path(p).exists():
            print(f"[compose] missing image, skipping: {p}")
            continue
        # Ken Burns zoom: subtle 0% -> 5% zoom over each slice
        clip = (
            ImageClip(str(p))
            .set_duration(per)
            .resize((VIDEO_WIDTH, VIDEO_HEIGHT))
            .resize(lambda t: 1 + 0.05 * t / per)
        )
        clips.append(clip)

    if not clips:
        raise RuntimeError("no usable images")

    # Sequential concatenation so each image gets its own time slice
    video = concatenate_videoclips(clips, method="compose").set_audio(audio)
    # Sanity: video duration should match audio
    print(f"[compose] video={video.duration:.2f}s audio={audio.duration:.2f}s")

    Path(video_out).parent.mkdir(parents=True, exist_ok=True)
    video.write_videofile(
        str(video_out),
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast",
        threads=2,
        ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
    )
    print(f"[compose] Wrote {video_out} ({duration:.1f}s, {len(clips)} images)")
    return str(video_out), duration


if __name__ == "__main__":
    from src.tts import synthesize
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        a = synthesize("Test voiceover. Ye ek test hai. Hindi me.", Path(d) / "v.mp3")
        # Need real images for this test; skip if not present
        from src.images import gen_batch
        imgs = gen_batch("Himmat", Path(d) / "imgs")
        out, dur = compose(Path(d) / "out.mp4", a, imgs)
        print("Wrote", out, dur)
