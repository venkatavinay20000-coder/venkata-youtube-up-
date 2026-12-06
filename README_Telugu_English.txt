YouTube upload automation starter (phone-friendly setup)

WHAT THIS DOES
- Uploads one Google Drive MP4 to the connected YouTube channel.
- It runs only when you manually start the GitHub Actions workflow and set "approved" to true.
- The default privacy is PRIVATE. Test with private first.

WHAT THIS DOES NOT DO
- It does not generate videos with AI.
- It does not automatically watch a Drive folder or publish videos without you starting the workflow.
- Free AI video generation and unlimited uploads are not guaranteed.

FILES
- upload_video.py: uploads the selected MP4.
- .github/workflows/upload.yml: manual approval workflow.
- README_Telugu_English.txt: this guide.

IMPORTANT SECURITY
- Never put passwords, OAuth tokens, or client secrets in repository files.
- Add YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, and YOUTUBE_REFRESH_TOKEN only under:
  Repository > Settings > Secrets and variables > Actions > New repository secret
- Do not send these values to anyone, including in screenshots or chat.
- A Drive file shared as "Anyone with the link" can be accessed by anyone who gets the link. Share only the approved video and change access after the upload if appropriate.

REQUIREMENTS BEFORE IT CAN RUN
1. Google Cloud project with YouTube Data API v3 enabled.
2. OAuth credentials and a refresh token with YouTube upload permission.
3. GitHub repository with Actions enabled.
4. Approved MP4 in Google Drive, with its file ID.

NOTE ABOUT GOOGLE OAUTH
If the OAuth consent screen is in Testing mode, refresh tokens for external users can expire after 7 days. Publishing/verification requirements depend on the app and scopes. This setup needs a valid refresh token and may require reauthorization.

TEST
- Keep privacy_status as private.
- After successful upload, open YouTube Studio and verify the video.
