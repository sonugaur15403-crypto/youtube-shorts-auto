# Setup guide (extra detail beyond README)

## A. First-time Google Cloud setup (~10 min)

1. Go to https://console.cloud.google.com/
2. Create a new project (e.g. `yt-shorts-bot`)
3. **APIs & Services → Library** → search "YouTube Data API v3" → **Enable**
4. **APIs & Services → OAuth consent screen**
   - User type: External → Create
   - App name: anything, e.g. "YT Shorts Bot"
   - User support email: your email
   - Developer contact: your email
   - Save → Save again
5. **APIs & Services → Credentials**
   - Create Credentials → OAuth client ID
   - Application type: **Desktop app**
   - Name: anything
   - Create
6. Click **Download JSON** → save file as `client_secret.json` (in repo root)

## B. First-time authorization (run on your local laptop, once)

```bash
cd youtube-shorts-auto
pip install -r requirements.txt
python scripts/first_auth.py
```

Browser opens → log in with the Google account that owns your YouTube channel → Allow.
On success:

```
Token saved to: /path/to/youtube-shorts-auto/token.json
```

If your channel is new or hasn't been verified, YouTube may put the first upload in "draft" mode for review. Be patient — usually 1-2 days.

## C. GitHub Secrets

In your repo: **Settings → Secrets and variables → Actions → New repository secret**

Add 2 secrets:

### `YT_CLIENT_SECRET`
- Local: `cat client_secret.json | pbcopy` (mac) or `cat client_secret.json | clip` (Windows) or `cat client_secret.json` and copy
- Paste the FULL JSON content (including the outer `{ }`) as the secret value

### `YT_TOKEN`
- Local: `cat token.json | pbcopy`
- Paste the FULL JSON content

## D. Verify the GitHub Action

1. Push everything to GitHub
2. Repo → **Actions** tab → "Daily YouTube Upload" workflow
3. Click **Run workflow** (manual trigger) for first test
4. Watch the logs — should see "Video uploaded: https://youtu.be/XXXX"

If it fails:
- Check if `YT_CLIENT_SECRET` or `YT_TOKEN` are missing → set them
- If token expired → re-run `first_auth.py` locally, update `YT_TOKEN` secret
- If upload quota exceeded → daily 10,000 units, each upload ~1600 units (≈ 6 uploads/day max)

## E. Customizing schedule

Edit `.github/workflows/daily.yml`:

```yaml
cron: "0 4 * * *"   # daily 9:30 AM IST
cron: "0 14 * * *"  # daily 7:30 PM IST (UTC 14:00)
cron: "0 4,16 * * *" # twice a day
```

## F. Customizing scripts

Edit `src/script.py` → `TEMPLATES` list. Each template:

```python
{
    "title": "...{kw}...",  # {kw} = topic word
    "lines": ["...", "...", ...]  # narration lines, ~5-8 short lines
}
```

Keep total length under 60 seconds when read out loud (each line ~5-8 words).

## G. Customizing images

Edit `src/images.py` → `IMAGE_PROMPT_BASE` and per-image prompts. Add/remove moods, themes, etc.

If Pollinations is slow/down, you can switch to a different free image API by editing `IMAGE_API` in `config.py`.

## H. Cost / Quota

- gTTS: free, no daily limit
- Pollinations: free, ~50 images/minute rate limit (no auth)
- Google Trends RSS: free
- YouTube Data API: free tier, 10,000 units/day
  - Video upload: ~1600 units
  - Thumbnail set: ~50 units
  - Per daily run: ~1650 units (way under quota)
- GitHub Actions: 2000 minutes/month free for public repos, 3000 for private

## I. Manual run on your own machine

If GitHub Actions fails or you want to test:

```bash
# dry run — generates video but doesn't upload
python main.py --dry-run

# full run — generates + uploads
python main.py
```

Output files are saved to `out/<timestamp>/`:
- `video.mp4` — the final short
- `voice.mp3` — raw voiceover
- `thumbnail.jpg` — auto thumbnail
- `images/` — source AI images
