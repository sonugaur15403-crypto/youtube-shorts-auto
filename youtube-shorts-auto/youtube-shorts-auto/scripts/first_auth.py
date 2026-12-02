"""Run this ONCE locally to authorize and save token.json.

After running, copy token.json's content as the YT_TOKEN GitHub Secret.

Pre-requisite: place client_secret.json (downloaded from Google Cloud Console)
in repo root.

Usage:
    python scripts/first_auth.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from google_auth_oauthlib.flow import InstalledAppFlow
from config import YOUTUBE_SCOPES, CLIENT_SECRET_FILE, TOKEN_FILE


def main():
    if not CLIENT_SECRET_FILE.exists():
        print(f"ERROR: {CLIENT_SECRET_FILE} not found.")
        print("Download OAuth client_secret.json from Google Cloud Console")
        print("(Credentials → Create OAuth client ID → Desktop app → Download JSON)")
        print(f"and place it at: {CLIENT_SECRET_FILE}")
        sys.exit(1)

    print(f"Starting OAuth flow with scopes: {YOUTUBE_SCOPES}")
    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET_FILE), YOUTUBE_SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")

    TOKEN_FILE.write_text(creds.to_json())
    print(f"\nToken saved to: {TOKEN_FILE}")
    print("\nNext step:")
    print("  1. cat the file content")
    print("  2. Add it as a GitHub Repository Secret named YT_TOKEN")
    print("  3. Also add client_secret.json content as GitHub Secret YT_CLIENT_SECRET")
    print("\nDone. Now you can delete token.json from disk after adding the secret.")


if __name__ == "__main__":
    main()
