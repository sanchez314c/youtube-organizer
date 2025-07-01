# Architecture

## Overview

Single-file Python CLI with a linear five-stage pipeline. No server, no database, no dependencies beyond the Google API client libraries. All state lives in local JSON files under `data/`.

```
YouTube Data API v3
        │
        ▼
  yt_organizer.py
  ┌─────────────────────────────────────────┐
  │  auth → export → analyze → propose → execute  │
  └─────────────────────────────────────────┘
        │
        ▼
   data/ (JSON files)
```

## Pipeline Stages

### 1. Auth (`auth`)
- Reads `YOUTUBE_CLIENT_ID` and `YOUTUBE_CLIENT_SECRET` from environment
- Runs Google OAuth 2.0 InstalledAppFlow (opens browser)
- Saves token to `data/token.json`
- Subsequent runs refresh the token automatically if expired

### 2. Export (`export`)
- Paginates through all user-owned playlists (50 per page)
- For each playlist, fetches all items (also paginated, 50 per page)
- Separately fetches the Liked Videos system playlist via channel `contentDetails`
- Writes timestamped JSON to `data/exports/` and overwrites `latest_export.json`
- Records API call count and quota units consumed

### 3. Analyze (`analyze`)
- Reads `latest_export.json` (no API calls)
- Runs six detection passes:
  1. **Within-playlist duplicates** - same video ID appearing more than once in the same playlist
  2. **Cross-playlist duplicates** - videos appearing in multiple playlists (flags all, highlights 3+)
  3. **Similar playlist names** - groups playlists by normalized title comparison using four strategies: exact match, substring containment, digit-stripped match, and word overlap >= 70%
  4. **Empty playlists** - playlists with zero fetched items
  5. **Naming issues** - whitespace problems, all-lowercase, ALL CAPS, "copy" patterns, generic names
  6. **Dead entries** - items titled "Deleted video" or "Private video"
- Saves report to `data/latest_analysis.json`

### 4. Propose (`propose`)
- Reads analysis + export (no API calls)
- Generates structured action list, each with a type, target IDs, and `"approved": null`
- Action types:
  - `remove_duplicate` - removes extra playlist_item_ids, keeps first occurrence
  - `remove_dead_videos` - removes dead playlist_item_ids from a playlist
  - `rename_playlist` - suggests corrected title
  - `merge_playlists` - keeps the playlist with most videos, moves content from the others, deletes sources
  - `delete_empty_playlist` - deletes the playlist
- Saves to `data/plans/latest_proposal.json`

### 5. Execute (`execute`)
- Reads `latest_proposal.json`
- Any action with `"approved": null` goes through interactive review (batch or per-action)
- Runs approved actions via YouTube API with rate limiting (max 8 requests/second)
- Tracks quota units, logs each operation with progress percentage
- Errors are caught per-action, logged, and counted without stopping the run

## Rate Limiting

Implemented with a sliding window. Tracks timestamps of last N calls in memory and sleeps if the window is saturated before proceeding. Hard limit is 8 calls per second (below YouTube's published max).

## Key Design Decisions

**Local JSON as state** - No database needed. Export JSON is the source of truth. Analysis and proposals are derived from it. Everything is human-readable and editable between stages.

**Proposal as an editable contract** - The proposal file can be manually edited before execute. Users can set `"approved": true/false` on specific actions without running the interactive CLI, or remove actions entirely.

**Quota awareness** - The proposal phase estimates total quota cost before any API writes happen. This lets users split work across multiple days if they're close to the 10,000 unit daily limit.

**Idempotent design goal** - Re-running export always produces a fresh snapshot. Re-running analyze re-reads from that snapshot. Re-running execute only processes actions still marked approved (though it doesn't check if a previous run already completed individual actions).

**Single file** - This is a portfolio project and a personal tool. The single-file approach keeps it easy to share and audit.

## Directory Structure

```
youtube-organizer/
  yt_organizer.py       # All application code
  run-day2.sh           # Helper script for running execute after quota reset
  data/
    token.json          # OAuth token (auto-managed, gitignored)
    latest_analysis.json
    exports/
      latest_export.json
      youtube_export_YYYYMMDD_HHMMSS.json
    plans/
      latest_proposal.json
      proposal_YYYYMMDD_HHMMSS.json
```

## Dependencies

```
google-api-python-client   # YouTube API client
google-auth                # OAuth2 credentials
google-auth-oauthlib       # OAuth2 flow (browser-based)
google-auth-httplib2       # HTTP transport
```

All standard library, no pinned versions required beyond Python 3.8+.
