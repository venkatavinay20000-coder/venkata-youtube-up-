import os
import sys
import tempfile
import subprocess
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def main():
    approved = os.getenv("APPROVED", "").lower() == "true"
    if not approved:
        raise SystemExit("Upload stopped: APPROVED must be true.")

    drive_file_id = os.getenv("DRIVE_FILE_ID", "").strip()
    title = os.getenv("VIDEO_TITLE", "My approved video").strip()
    description = os.getenv("VIDEO_DESCRIPTION", "").strip()
    tags = [x.strip() for x in os.getenv("VIDEO_TAGS", "").split(",") if x.strip()]
    privacy = os.getenv("PRIVACY_STATUS", "private").strip().lower()

    if not drive_file_id:
        raise SystemExit("Missing DRIVE_FILE_ID.")
    if privacy not in {"private", "unlisted", "public"}:
        raise SystemExit("PRIVACY_STATUS must be private, unlisted, or public.")

    # Download only the Drive file explicitly supplied for this approved run.
    with tempfile.TemporaryDirectory() as tmp:
        video_path = os.path.join(tmp, "approved_video.mp4")
        subprocess.run(
            [sys.executable, "-m", "gdown", "--id", drive_file_id, "-O", video_path],
            check=True
        )

        if not os.path.isfile(video_path) or os.path.getsize(video_path) == 0:
            raise SystemExit("Video download failed or file is empty.")

        creds = Credentials(
            token=None,
            refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
            token_uri="https://oauth2.googleapis.com/token",
            client_id=os.environ["YOUTUBE_CLIENT_ID"],
            client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
            scopes=["https://www.googleapis.com/auth/youtube.upload"],
        )
        youtube = build("youtube", "v3", credentials=creds)

        body = {
            "snippet": {
                "title": title[:100],
                "description": description,
                "tags": tags[:500],
                "categoryId": "22",
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False,
            },
        }

        media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media,
        )
        response = None
        while response is None:
            _, response = request.next_chunk()
        print("Upload complete. Video ID:", response.get("id"))

if __name__ == "__main__":
    main()
