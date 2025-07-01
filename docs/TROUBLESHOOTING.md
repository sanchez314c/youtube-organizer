# Troubleshooting

## Common Issues

### "YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET must be set"

The environment variables are not set in your current shell session.

```bash
export YOUTUBE_CLIENT_ID="your-client-id.apps.googleusercontent.com"
export YOUTUBE_CLIENT_SECRET="your-client-secret"
```

Add these to `~/.bashrc` or `~/.zshrc` to persist across sessions.

### "Not authenticated. Run: python yt_organizer.py auth"

No `data/token.json` exists. Run the auth command first. This requires a browser for the Google OAuth consent screen.

### "Token expired (will auto-refresh)" in status

Normal behavior. The tool refreshes expired tokens automatically when you run any command that needs API access.

### Token refresh fails

Delete `data/token.json` and re-run `python yt_organizer.py auth`. This can happen if the OAuth credentials were revoked in Google Cloud Console.

### "Access blocked: App has not completed the Google verification process"

Your OAuth consent screen is in Testing mode. Add your Google account email to the test users list:

1. Go to Google Cloud Console > OAuth consent screen
2. Under "Test users", add your email
3. Try authenticating again

### Export shows fewer videos than playlist counts

YouTube's API returns fewer items than the reported `itemCount` when videos are deleted or set to private. The analysis step detects these as dead entries.

### Quota exceeded (403 error)

YouTube gives 10,000 API units per day, resetting at midnight Pacific. Write operations cost 50 units each. If you hit the limit:

1. Wait for quota reset (midnight Pacific)
2. Run `python yt_organizer.py execute` or `./run-day2.sh`
3. Only remaining approved actions will execute

### Merge failed partway through

The execute step doesn't roll back. Check the error log to identify which action failed. Re-run execute to process remaining actions. Already-completed merges won't re-run because the source playlist was deleted.

### 404 errors during execute

If a playlist or video was deleted between the export and execute steps, the API returns 404. These are caught per-action and logged. They don't stop the run.

### Unicode errors on Windows

All JSON I/O uses explicit UTF-8 encoding. If you see encoding errors, make sure you're running Python 3.8+ and your terminal supports UTF-8.

## Diagnostic Commands

```bash
# Check Python version
python3 --version

# Check if dependencies are installed
python3 -c "import googleapiclient; import google.auth; print('OK')"

# Check environment variables
echo $YOUTUBE_CLIENT_ID
echo $YOUTUBE_CLIENT_SECRET

# Check token file permissions
ls -la data/token.json

# Syntax check the script
python3 -c "import ast; ast.parse(open('yt_organizer.py').read()); print('Syntax OK')"

# Full pipeline status
python3 yt_organizer.py status
```
