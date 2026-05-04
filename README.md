# YouTube Organizer

A CLI tool that audits and cleans up your YouTube playlist library. It connects to the YouTube Data API v3, exports everything, finds the mess (duplicates, dead videos, empty playlists, naming garbage), proposes fixes, and executes them with your approval.

## What it does

If you've been collecting YouTube playlists for years, you've probably got:
- The same video saved in five different playlists
- Empty playlists from abandoned projects
- Playlists with "Copy of" in the name
- Deleted/private videos sitting as dead entries
- Two playlists named basically the same thing

This tool finds all of that and cleans it up.

## Features

- **Export** - Pulls down all your playlists and their contents to JSON
- **Analyze** - Detects within-playlist duplicates, cross-playlist duplicates, similar playlist names, empty playlists, naming issues (all-caps, all-lowercase, copy names, generic names), and dead video entries
- **Propose** - Generates a JSON plan of recommended actions (remove dupes, rename playlists, merge similar ones, delete empties)
- **Execute** - Runs approved actions with interactive approval (batch or per-action), respecting YouTube API rate limits and quota budgets
- **Status** - Shows auth state, export freshness, analysis summary, and proposal approval status

## Tech Stack

- Python 3
- Google API Python Client (`google-api-python-client`)
- Google Auth libraries (`google-auth`, `google-auth-oauthlib`)
- YouTube Data API v3
- No database, no server, just local JSON files

## Installation

### Prerequisites

- Python 3.10+
- A Google Cloud project with the YouTube Data API v3 enabled
- OAuth 2.0 credentials (Desktop app type)

### Setup

```bash
# Clone and enter the project
cd youtube-organizer

# Install dependencies
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2

# Set your OAuth credentials (from Google Cloud Console)
export YOUTUBE_CLIENT_ID="your-client-id.apps.googleusercontent.com"
export YOUTUBE_CLIENT_SECRET="your-client-secret"
```

## Usage

Run commands in order the first time. After that you can re-run individual steps.

```bash
# 1. Authenticate (opens browser for Google OAuth consent)
python yt_organizer.py auth

# 2. Export all your playlists to JSON
python yt_organizer.py export

# 3. Analyze for issues
python yt_organizer.py analyze

# 4. Generate a cleanup proposal
python yt_organizer.py propose

# 5. Review and execute (interactive approval)
python yt_organizer.py execute

# Check where you are at any point
python yt_organizer.py status
```

### Approval flow

When you run `execute`, any unapproved actions get reviewed interactively. You get three options per action type:

- `y` - approve all actions of that type in one shot
- `n` - reject all actions of that type
- `review` - go through each action individually

You can also pre-approve actions by editing `data/plans/latest_proposal.json` and setting `"approved": true` or `"approved": false` on each action before running execute.

## Configuration

No config file. Two environment variables required:

| Variable | Description |
|---|---|
| `YOUTUBE_CLIENT_ID` | OAuth 2.0 client ID from Google Cloud Console |
| `YOUTUBE_CLIENT_SECRET` | OAuth 2.0 client secret |

The token gets saved to `data/token.json` after first auth and refreshes automatically.

## Data Files

All data lives in `data/`:

```
data/
  token.json              # OAuth token (auto-managed)
  latest_analysis.json    # Most recent analysis results
  exports/
    latest_export.json    # Most recent full export
    youtube_export_*.json # Timestamped export archives
  plans/
    latest_proposal.json  # Current action plan
    proposal_*.json       # Timestamped plan archives
```

## API Quota

YouTube Data API has a 10,000 unit daily quota. This tool tracks usage and prints it after each operation:

- List calls: 1 unit each
- Insert/Update/Delete calls: 50 units each

The proposal shows estimated quota usage before you execute anything. If you hit the limit mid-run, just wait for the quota to reset (midnight Pacific) and re-run execute. It only processes approved actions that haven't already been completed.

## License

MIT
