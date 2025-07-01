# AGENTS.md — YouTube Organizer

## Agent Guidance

This is a single-file Python CLI project. All application logic lives in `yt_organizer.py`. Keep it that way — do not split into modules without explicit instruction.

## Repository Layout

```
yt_organizer.py           # Entire application (5-stage pipeline)
run-source-linux.sh       # Linux launch script
run-source-mac.sh         # Mac launch script
run-source-windows.bat    # Windows launch script
run-day2.sh               # Resume after YouTube API quota reset
data/                     # Runtime state (JSON files)
docs/                     # Documentation
tests/                    # Test files
resources/icons/          # Icon/asset files
legacy/                   # Archived/deprecated code
archive/                  # Backup archives
```

## Pipeline Stages

| Command | Description | API Calls |
|---|---|---|
| `auth` | Google OAuth2, saves `data/token.json` | None (browser flow) |
| `export` | Pulls all playlists + items to JSON | List calls (1 unit each) |
| `analyze` | Detects 6 issue categories from JSON | None |
| `propose` | Generates JSON action plan | None |
| `execute` | Runs approved actions interactively | Write ops (50 units each) |
| `status` | Shows pipeline state | None |

## When Making Changes

1. Read `yt_organizer.py` in full before editing — it is ~1,100 lines
2. The proposal file (`data/plans/latest_proposal.json`) is an editable contract — do not auto-overwrite it
3. Never commit `data/token.json` — it is an OAuth refresh token
4. Rate limiting is handled by `rate_limit()` — do not bypass it
5. Quota tracking uses the global `QUOTA_COST_TRACKER` — update it for any new API write operations

## Testing

Run from project root with venv active:

```bash
source venv/bin/activate
python yt_organizer.py status
```

There is no automated test suite yet. Manual validation via `status` command.

## Dependencies

```
google-api-python-client
google-auth
google-auth-oauthlib
google-auth-httplib2
```

Install: `pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2`

## Environment Variables

```
YOUTUBE_CLIENT_ID      # Required: OAuth client ID from Google Cloud Console
YOUTUBE_CLIENT_SECRET  # Required: OAuth client secret
```

## Author

J. Michaels | GitHub: sanchez314c | https://github.com/sanchez314c
