
import os
import sys
import tempfile
from pathlib import Path

import gdown
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


def required_env(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required setting: {name}")
    return value


def main():
    # 1. Mandatory manual approval
    approved = os.getenv("APPROVED", "").strip().lower()

    if approved != "true":
        raise SystemExit("Upload stopped: approval is required.")

    # 2. Never allow public uploads in this testing version
    privacy = os.getenv("PRIVACY_STATUS", "private").strip().lower()

    if privacy != "private":
        raise SystemExit("Upload stopped: only PRIVATE uploads are allowed.")

    # 3. Read configuration
    drive_file_id = required_env("DRIVE_FILE_ID")
    title = os.getenv("VIDEO_TITLE", "My approved video").strip()
    description = os.getenv("VIDEO_DESCRIPTION", "").strip()

    tags = [
        tag.strip()
        for tag in os.getenv("VIDEO_TAGS", "").split(",")
        if tag.strip()
    ]

    client_id = required_env("YOUTUBE_CLIENT_ID")
    client_secret = required_env("YOUTUBE_CLIENT_SECRET")
    refresh_token = required_env("YOUTUBE_REFRESH_TOKEN")

    # 4. Download approved video from Google Drive
    with tempfile.TemporaryDirectory() as temp_dir:
        video_path = Path(temp_dir) / "approved_video.mp4"

        downloaded = gdown.download(
            id=drive_file_id,
            output=str(video_path),
            quiet=False
        )

        if not downloaded or not video_path.is_file():
            raise SystemExit("Google Drive video download failed.")

        if video_path.stat().st_size == 0:
            raise SystemExit("Downloaded video is empty.")

        # 5. Connect to YouTube using OAuth
        credentials = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
            scopes=[
                "https://www.googleapis.com/auth/youtube.upload"
            ]
        )

        youtube = build(
            "youtube",
            "v3",
            credentials=credentials
        )

        # 6. Prepare PRIVATE upload
        body = {
            "snippet": {
                "title": title[:100],
                "description": description,
                "tags": tags[:500],
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": "private"
            }
        }

        media = MediaFileUpload(
            str(video_path),
            mimetype="video/mp4",
            chunksize=5 * 1024 * 1024,
            resumable=True
        )

        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media
        )

        # 7. Upload with progress
        response = None

        while response is None:
            status, response = request.next_chunk()

            if status:
                print(
                    f"Upload progress: {int(status.progress() * 100)}%"
                )

        print("PRIVATE upload successful.")
        print("Video ID:", response["id"])


if __name__ == "__main__":
    main()
