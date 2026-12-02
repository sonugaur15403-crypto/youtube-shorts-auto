"""TTS — Hindi voiceover via gTTS (free, no API key)."""
from gtts import gTTS
from config import TTS_LANG, TTS_TLD


def synthesize(text: str, out_path) -> str:
    """Synthesize `text` to mp3 at `out_path`. Returns path."""
    tts = gTTS(text=text, lang=TTS_LANG, tld=TTS_TLD, slow=False)
    tts.save(str(out_path))
    print(f"[tts] Saved {out_path} ({len(text)} chars)")
    return str(out_path)


if __name__ == "__main__":
    from pathlib import Path
    out = Path("/tmp/test_voice.mp3")
    synthesize("Namaste. Ye ek test hai. Hindi me bol raha hoon.", out)
    print("OK", out, out.stat().st_size, "bytes")
