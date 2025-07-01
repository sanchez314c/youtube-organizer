# API Reference

## CLI Commands

YouTube Organizer is a command-line tool. All commands are invoked via:

```bash
python yt_organizer.py <command>
```

### Commands

| Command | Description | Requires Auth | API Calls |
|---|---|---|---|
| `auth` | Authenticate with Google OAuth 2.0 | No (creates auth) | Channel list (verify) |
| `export` | Export all playlists to JSON | Yes | List calls (1 unit each) |
| `analyze` | Detect issues in exported data | No | None (reads local JSON) |
| `propose` | Generate cleanup action plan | No | None (reads local JSON) |
| `execute` | Run approved cleanup actions | Yes | Write ops (50 units each) |
| `status` | Show pipeline state | No | None |

### No arguments (no command)

Prints the usage docstring and exits with code 0.

### Unknown command

Prints the command and usage docstring, exits with code 1.

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `YOUTUBE_CLIENT_ID` | Yes | OAuth 2.0 client ID from Google Cloud Console |
| `YOUTUBE_CLIENT_SECRET` | Yes | OAuth 2.0 client secret from Google Cloud Console |

Both must be set before running `auth` or any command that requires API access.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | Success |
| 1 | Missing environment variables, missing auth, missing data files, or unknown command |

## Data Files

All output is written to the `data/` directory relative to `yt_organizer.py`:

| File | Written By | Read By |
|---|---|---|
| `data/token.json` | `auth` | `export`, `execute` |
| `data/exports/youtube_export_*.json` | `export` | — |
| `data/exports/latest_export.json` | `export` | `analyze`, `propose` |
| `data/latest_analysis.json` | `analyze` | `propose`, `status` |
| `data/analysis_*.json` | `analyze` | — |
| `data/plans/latest_proposal.json` | `propose` | `execute`, `status` |
| `data/plans/proposal_*.json` | `propose` | — |

## YouTube Data API v3 Operations Used

| Operation | Method | Quota Cost |
|---|---|---|
| List playlists | `playlists().list(mine=True)` | 1 unit |
| List playlist items | `playlistItems().list()` | 1 unit |
| List channel details | `channels().list(mine=True)` | 1 unit |
| Delete playlist item | `playlistItems().delete()` | 50 units |
| Insert playlist item | `playlistItems().insert()` | 50 units |
| Update playlist | `playlists().update()` | 50 units |
| Delete playlist | `playlists().delete()` | 50 units |

## Rate Limiting

All API calls pass through `rate_limit()` which enforces a maximum of 8 requests per second using a sliding window. If the window is saturated, the function sleeps until a slot opens.

## Quota Tracking

All API calls pass through `track_quota(operation)` which accumulates cost in `QUOTA_COST_TRACKER`. The daily limit is 10,000 units.
