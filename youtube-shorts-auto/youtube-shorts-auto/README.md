# YouTube Shorts Auto — Daily Hindi Motivational Shorts Pipeline

> Ek baar setup karo, phir roz ek nayi motivational short auto-generate ho ke YouTube par upload ho jaayegi. Bina khuch karne. Bina kisi paid API ke.

## Kya kya hota hai

```
Google Trends RSS (India)  ──▶  Trending topic pick
        │
        ▼
Hindi motivational script template  ──▶  ~45 second narration
        │
        ▼
gTTS Hindi voiceover (free, no key)  ──▶  voice.mp3
        │
        ▼
Pollinations AI images (free, no key) ──▶  5 vertical 1080x1920 images
        │
        ▼
ffmpeg / moviepy compose ──▶  final 1080x1920 video (Shorts format)
        │
        ▼
YouTube Data API v3 ──▶  auto-upload with title, description, tags, thumbnail
```

Sab kuch ek hi `python main.py` run me hota hai. GitHub Action roz 9:30 AM IST par ise khud chalata hai.

## Zaroort cheezein

- Python 3.10+ (local test ke liye)
- ffmpeg (system me install)
- YouTube channel + Google Cloud project (upload ke liye)
- GitHub account (automation ke liye)

**Koi paid API nahi chahiye.** gTTS, Pollinations, Google Trends RSS — sab free.

## Step 1: Local par try karo (recommended)

```bash
git clone https://github.com/<your-username>/youtube-shorts-auto.git
cd youtube-shorts-auto
pip install -r requirements.txt
sudo apt install ffmpeg   # ya brew install ffmpeg

# Dry-run: video ban ke out/ me aayega, YouTube par upload nahi hoga
python main.py --dry-run
```

`out/<timestamp>/video.mp4` khul ke dekho. Pasand aaye to Step 2 par jao.

## Step 2: YouTube API setup (ek baar)

1. https://console.cloud.google.com/ par jaake naya project banao (jaise "yt-shorts-bot")
2. Sidebar me **APIs & Services → Library →** search "YouTube Data API v3" → **Enable**
3. **APIs & Services → OAuth consent screen** → External → fill karo (app name, email) → Save
4. **APIs & Services → Credentials → Create Credentials → OAuth client ID → Application type: Desktop app** → Create
5. **Download JSON** button daba ke `client_secret_*.json` file download karo
6. Us file ko rename karke repo root me `client_secret.json` naam se rakh do

## Step 3: Pehli baar authorize (sirf ek baar, local par)

```bash
python scripts/first_auth.py
```

Browser khulega → apne YouTube channel wala Google account se login karo → Allow karo. Terminal me likha aayega:

```
Token saved to: /path/to/token.json
```

## Step 4: GitHub Secrets add karo

Repo par jaake **Settings → Secrets and variables → Actions → New repository secret**. Do secrets add karo:

| Name | Value |
|------|-------|
| `YT_CLIENT_SECRET` | `client_secret.json` ki **poori content** (cat karke paste) |
| `YT_TOKEN` | `token.json` ki **poori content** (cat karke paste) |

Agar kabhi token expire ho jaaye (refresh token valid 7 din), Step 3 dobara karke `YT_TOKEN` update kar dena.

## Step 5: Daily cron enable kar do

`.github/workflows/daily.yml` already present hai. Cron schedule `0 4 * * *` UTC = **9:30 AM IST** roz.

Manually test karne ke liye: repo par jaake **Actions tab → Daily YouTube Upload → Run workflow** daba do.

## Customization

- **Schedule badalna**: `.github/workflows/daily.yml` me `cron:` line edit kar do
- **Script templates badalna**: `src/script.py` me `TEMPLATES` list edit/add kar do
- **Image style badalna**: `src/images.py` me prompt template edit kar do
- **Topic source badalna**: `src/topic.py` me RSS URL badal do (ya `FALLBACK_TOPICS` edit karke fixed list daal do)
- **Length badalna**: `config.py` me `TARGET_DURATION` (seconds)

## Common issues

| Problem | Solution |
|---------|----------|
| `gTTS` fail | Internet check karo; ya `lang="en"` try karo |
| Pollinations timeout | `src/images.py` me timeout 60 se badha do |
| Upload quota exceed | YouTube API daily 10,000 units — har upload ~1600 units, so daily 6 uploads max |
| Token expire | Step 3 dobara karo, `YT_TOKEN` update karo |
| ffmpeg not found | `sudo apt install ffmpeg` / `brew install ffmpeg` |

## License

MIT — karo jo chahe, bebas.

## Disclaimer

Sirf apne original content ke liye use karo. Kisi aur ke video clips ya copyrighted material ko bina permission ke auto-upload mat karo. Trending topics use karke apni original Hindi narration bana rahe ho — yeh fair use ke andar aata hai, par kabhi kabhi YouTube copyright strike laga sakta hai. Apni responsibility.
