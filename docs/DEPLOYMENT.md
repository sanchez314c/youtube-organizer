# Deployment

YouTube Organizer is a local CLI tool. There is no server deployment.

## Installation

### From Source

```bash
git clone https://github.com/sanchez314c/youtube-organizer.git
cd youtube-organizer
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

### With Virtual Environment (recommended)

```bash
git clone https://github.com/sanchez314c/youtube-organizer.git
cd youtube-organizer
python -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

## Requirements

- Python 3.8+
- Google Cloud project with YouTube Data API v3 enabled
- OAuth 2.0 Desktop app credentials
- Environment variables: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`

## Platform-Specific Run Scripts

| Platform | Script | Usage |
|---|---|---|
| Linux | `./run-source-linux.sh [command]` | Checks env vars, activates venv if present |
| macOS | `./run-source-mac.sh [command]` | Same as Linux |
| Windows | `run-source-windows.bat [command]` | Windows equivalent |

All scripts default to the `status` command if no argument is given.

## Multi-Day Execution

If the YouTube API quota (10,000 units/day) is exhausted during execute:

1. Wait for quota reset (midnight Pacific)
2. Run `./run-day2.sh` or `python yt_organizer.py execute`
3. Only remaining approved actions will be processed

## Security Considerations

- `data/token.json` contains OAuth refresh tokens. Keep it out of version control.
- Token file permissions are auto-set to 600 on Unix systems.
- Never share your `YOUTUBE_CLIENT_ID` or `YOUTUBE_CLIENT_SECRET`.
- The `.gitignore` excludes all credential and data files.

## Uninstalling

Delete the project directory. No system-level files are created outside the project folder. Optionally revoke the OAuth token in Google Cloud Console > Credentials.
