"""YouTube Data API v3 upload — uses OAuth2 token (pre-generated in first_auth.py).

In GitHub Actions, the token + client_secret are reconstructed from GitHub Secrets.
"""
import json
import os
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from config import YOUTUBE_SCOPES, YOUTUBE_CATEGORY, YOUTUBE_PRIVACY, YOUTUBE_TAGS
from config import YT_CLIENT_SECRET_ENV, YT_TOKEN_ENV, CLIENT_SECRET_FILE, TOKEN_FILE


def _load_token() -> dict:
    """Load OAuth token JSON: prefer env (GitHub Actions), else local file."""
    if YT_TOKEN_ENV:
        return json.loads(YT_TOKEN_ENV)
    if TOKEN_FILE.exists():
        return json.loads(TOKEN_FILE.read_text())
    raise RuntimeError(
        "No YouTube token. Run `python scripts/first_auth.py` locally first, "
        "then set YT_TOKEN GitHub Secret (or place token.json in repo root)."
    )


def get_service():
    creds = Credentials.from_authorized_user_info(_load_token(), YOUTUBE_SCOPES)
    return build("youtube", "v3", credentials=creds, static_discovery=False)


def upload_video(
    video_path: str,
    title: str,
    description: str,
    tags: list[str] = None,
    thumbnail_path: str = None,
    category: int = YOUTUBE_CATEGORY,
    privacy: str = YOUTUBE_PRIVACY,
) -> str:
    """Upload `video_path` to YouTube. Returns video ID."""
    service = get_service()

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags or YOUTUBE_TAGS,
            "categoryId": str(category),
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
            "embeddable": True,
        },
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/*")
    req = service.videos().insert(part="snippet,status", body=body, media_body=media)

    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"[upload] {int(status.progress() * 100)}%")

    vid = resp["id"]
    print(f"[upload] Video uploaded: https://youtu.be/{vid}")

    if thumbnail_path and Path(thumbnail_path).exists():
        try:
            service.thumbnails().set(
                videoId=vid,
                media_body=MediaFileUpload(thumbnail_path, mimetype="image/jpeg"),
            ).execute()
            print(f"[upload] Thumbnail set")
        except Exception as e:
            print(f"[upload] Thumbnail set failed (channel not verified?): {e}")

    return vid


if __name__ == "__main__":
    # Test only token load, no real upload
    print("Token loaded:", bool(_load_token()))
