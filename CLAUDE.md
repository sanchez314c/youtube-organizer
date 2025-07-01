# YouTube Organizer — Claude Context

## Project Summary

Single-file Python CLI that audits and cleans up YouTube playlist libraries via the YouTube Data API v3. Full five-stage pipeline: auth → export → analyze → propose → execute.

## Tech Stack

- Python 3.11
- Google API Python Client (`google-api-python-client`)
- Google Auth (`google-auth`, `google-auth-oauthlib`, `google-auth-httplib2`)
- YouTube Data API v3
- No database, no server — all state in local JSON files under `data/`

## Project Structure

```
youtube-organizer/
  yt_organizer.py           # All application code (single file)
  run-source-linux.sh       # Linux run script
  run-source-mac.sh         # Mac run script
  run-source-windows.bat    # Windows run script
  run-day2.sh               # Helper: resume execution after quota reset
  data/
    token.json              # OAuth token (gitignored, auto-managed)
    latest_analysis.json    # Most recent analysis output
    exports/
      latest_export.json    # Current playlist export
      youtube_export_*.json # Timestamped archives
    plans/
      latest_proposal.json  # Current action plan
      proposal_*.json       # Timestamped archives
  docs/
    DOCUMENTATION_INDEX.md
    TECHSTACK.md
  tests/                    # Test files
  resources/icons/          # Icon assets
  legacy/                   # Deprecated files
  archive/                  # Timestamped backup archives
```

## Entry Points

```bash
python yt_organizer.py auth      # OAuth2 authentication
python yt_organizer.py export    # Export all playlists to JSON
python yt_organizer.py analyze   # Detect duplicates and issues
python yt_organizer.py propose   # Generate cleanup action plan
python yt_organizer.py execute   # Run approved actions
python yt_organizer.py status    # Show pipeline state
```

## Environment Variables Required

```
YOUTUBE_CLIENT_ID      # OAuth 2.0 client ID from Google Cloud Console
YOUTUBE_CLIENT_SECRET  # OAuth 2.0 client secret
```

## Key Design Notes

- **Single file** — intentional for a portfolio/personal tool. Keep it that way.
- **Local JSON as state** — no database. Export is the source of truth.
- **Proposal as editable contract** — `latest_proposal.json` can be hand-edited before execute.
- **Quota awareness** — YouTube API gives 10,000 units/day. List=1 unit, write ops=50 units.
- **Rate limit** — 8 requests/second max, enforced via sliding window in `rate_limit()`.

## Data Files to Never Commit

- `data/token.json` — OAuth refresh token, treat like a password
- `data/exports/` — contains your full YouTube library data
- `data/plans/` — contains action plans with personal content
- `data/latest_analysis.json` — derived from exports

## Author

J. Michaels | GitHub: sanchez314c | https://github.com/sanchez314c
