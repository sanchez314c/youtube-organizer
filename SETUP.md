# Setup Guide

## Prerequisites

- Python 3.8 or newer
- A Google account with YouTube playlists you want to clean up
- Access to Google Cloud Console (free)

## Step 1: Google Cloud Project

You need OAuth 2.0 credentials. This takes about 5 minutes.

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use an existing one)
3. Enable the **YouTube Data API v3**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "YouTube Data API v3"
   - Click Enable
4. Create OAuth credentials:
   - Navigate to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Application type: **Desktop app**
   - Give it any name
   - Download the JSON or copy the Client ID and Client Secret

If prompted to configure the OAuth consent screen first, choose "External", fill in the required fields (app name, your email), and add your email as a test user. You don't need to publish the app.

## Step 2: Install Dependencies

```bash
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

Or if you're in a venv:

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

## Step 3: Set Environment Variables

```bash
export YOUTUBE_CLIENT_ID="123456789-abc.apps.googleusercontent.com"
export YOUTUBE_CLIENT_SECRET="GOCSPX-your-secret-here"
```

Add these to your `.bashrc`, `.zshrc`, or `.env` file if you want them to persist. Don't put them in the code or commit them anywhere.

## Step 4: Authenticate

```bash
python yt_organizer.py auth
```

This opens a browser window. Sign into your Google account and grant the permissions. The tool needs read and write access to your YouTube account to export playlists and execute changes.

After approving, the token is saved to `data/token.json`. You won't need to authenticate again unless the token is revoked or deleted.

## Step 5: Run the Pipeline

```bash
python yt_organizer.py export    # Fetch all playlists (~minutes depending on library size)
python yt_organizer.py analyze   # Find issues (instant, no API calls)
python yt_organizer.py propose   # Generate action plan (instant, no API calls)
python yt_organizer.py execute   # Review and apply changes
```

## Troubleshooting

### "YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET must be set"
The environment variables aren't set. Export them in your current shell session or add them to your shell config.

### "Token expired" at startup
Normal. The tool auto-refreshes expired tokens. If refresh fails (e.g., token was revoked), delete `data/token.json` and re-run `auth`.

### "Access blocked: App has not completed the Google verification process"
Your OAuth consent screen is in "Testing" mode, which is fine, but your Google account might not be on the test users list. Go to Cloud Console > OAuth consent screen > Test users and add your email.

### Export shows fewer videos than expected
YouTube's API returns fewer items than the `itemCount` field suggests when videos are deleted or private. This is expected. The analysis step flags these dead entries.

### Quota exceeded during execute
YouTube gives you 10,000 API units per day, resetting at midnight Pacific time. Delete/insert operations cost 50 units each. If you hit the limit, just wait for reset and run `execute` again. The `run-day2.sh` script is there for exactly this situation.

### A playlist merge failed partway through
The execute step doesn't roll back. Check the error output to see which action failed. You can re-run execute and it will prompt you to approve the remaining unapproved actions. Already-completed actions in `latest_proposal.json` aren't re-run unless you manually set them back to `"approved": true`.

## Keeping credentials out of git

Add these to `.gitignore`:

```
data/token.json
data/exports/
data/plans/
data/latest_analysis.json
```

The `data/token.json` file contains your OAuth refresh token. Treat it like a password.
