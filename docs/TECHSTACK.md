# Tech Stack

## Language

| Component | Version | Notes |
|---|---|---|
| Python | 3.11 (min 3.8) | Standard library + Google API clients |

## Dependencies

| Package | Purpose | Install |
|---|---|---|
| `google-api-python-client` | YouTube Data API v3 client | pip |
| `google-auth` | OAuth 2.0 credentials management | pip |
| `google-auth-oauthlib` | Browser-based OAuth flow | pip |
| `google-auth-httplib2` | HTTP transport for Google Auth | pip |

Install all:
```bash
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

## External APIs

| API | Version | Auth | Quota |
|---|---|---|---|
| YouTube Data API v3 | v3 | OAuth 2.0 | 10,000 units/day |

### Quota Costs

| Operation | Cost |
|---|---|
| List (read) | 1 unit |
| Insert | 50 units |
| Update | 50 units |
| Delete | 50 units |

## Standard Library Usage

| Module | Used For |
|---|---|
| `os`, `sys` | Environment variables, exit codes |
| `json` | Reading/writing all data files |
| `re` | Playlist name normalization |
| `time` | Rate limiting (sliding window) |
| `hashlib` | Duplicate detection hashing |
| `datetime` | Timestamps on all output files |
| `pathlib` | File/directory management |
| `collections` | `defaultdict`, `Counter` for analysis |

## Data Storage

No database. All state in local JSON files under `data/`:

| File | Purpose |
|---|---|
| `data/token.json` | OAuth refresh token (auto-managed) |
| `data/latest_analysis.json` | Most recent analysis output |
| `data/exports/latest_export.json` | Current full playlist export |
| `data/exports/youtube_export_*.json` | Timestamped export archives |
| `data/plans/latest_proposal.json` | Current action plan |
| `data/plans/proposal_*.json` | Timestamped plan archives |

## Architecture Pattern

Linear pipeline, single-file, no framework:

```
YouTube Data API v3
        │
        ▼
  yt_organizer.py  (all code)
  auth → export → analyze → propose → execute
        │
        ▼
   data/ (JSON state)
```

## Development Tools

| Tool | Purpose |
|---|---|
| Python 3.11 | Runtime |
| venv | Virtual environment isolation |
| Google Cloud Console | OAuth credentials management |

## Platform Support

| Platform | Script | Status |
|---|---|---|
| Linux | `run-source-linux.sh` | Primary development platform |
| macOS | `run-source-mac.sh` | Supported |
| Windows | `run-source-windows.bat` | Supported |
