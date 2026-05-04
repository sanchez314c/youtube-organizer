# Product Requirements Document (PRD)

## Project: YouTube Organizer

**Version:** 1.0.0
**Author:** J. Michaels (sanchez314c)
**Created:** 2026-02-19
**Updated:** 2026-05-03

---

## 1. Overview

YouTube Organizer is a command-line tool that audits and cleans up a user's YouTube playlist library. It connects to the YouTube Data API v3, exports the full playlist tree, detects common organizational problems (duplicates, dead videos, naming issues, empty playlists, similar-named playlists), generates a structured action plan, and executes approved changes with interactive user consent.

## 2. Problem Statement

Users who have collected YouTube playlists over years accumulate organizational debt: duplicate videos scattered across playlists, dead entries from deleted/private videos, empty playlists from abandoned projects, inconsistent naming (ALL CAPS, "Copy of" prefixes, generic names), and near-duplicate playlists that should be merged. YouTube's own interface provides no tools for bulk auditing or cleanup.

## 3. Target User

Individual YouTube users with large playlist libraries (50+ playlists, hundreds to thousands of saved videos) who want to clean up their collection without manually reviewing each playlist.

## 4. Goals

1. **Export** the user's full YouTube playlist library to local JSON for offline analysis
2. **Detect** six categories of organizational issues without requiring API calls
3. **Propose** a structured, editable action plan with estimated API quota cost
4. **Execute** approved actions with interactive consent, rate limiting, and quota tracking
5. **Resume** multi-day execution sessions when the 10,000 unit daily API quota is exhausted

## 5. Non-Goals

- Web UI or GUI of any kind
- Multi-user support or shared accounts
- Automatic execution without user approval
- Video content analysis (titles/descriptions are used for matching, not video content)
- Playlist recommendation or content discovery
- Watch history analysis

## 6. Functional Requirements

### 6.1 Authentication (`auth`)

| ID | Requirement |
|---|---|
| FR-1 | Support Google OAuth 2.0 Desktop app flow |
| FR-2 | Read client credentials from environment variables (`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`) |
| FR-3 | Persist OAuth token to `data/token.json` with file permissions restricted to owner (mode 600) |
| FR-4 | Auto-refresh expired tokens without re-authentication |
| FR-5 | Verify authentication by fetching channel info |

### 6.2 Export (`export`)

| ID | Requirement |
|---|---|
| FR-6 | Fetch all user-owned playlists with pagination |
| FR-7 | For each playlist, fetch all items with pagination |
| FR-8 | Fetch the Liked Videos system playlist separately |
| FR-9 | Save timestamped export to `data/exports/youtube_export_YYYYMMDD_HHMMSS.json` |
| FR-10 | Maintain `data/exports/latest_export.json` as a copy of the most recent export |
| FR-11 | Report API call count and quota units consumed |

### 6.3 Analysis (`analyze`)

| ID | Requirement |
|---|---|
| FR-12 | Detect within-playlist duplicate videos (same video ID appearing multiple times) |
| FR-13 | Detect cross-playlist duplicate videos (same video in multiple playlists) |
| FR-14 | Detect similar playlist names using four strategies: exact normalized match, substring containment, digit-stripped match, word overlap >= 70% |
| FR-15 | Detect empty playlists (zero items) |
| FR-16 | Detect naming issues: leading/trailing whitespace, double spaces, all-lowercase, ALL CAPS, "copy" patterns, generic/default names |
| FR-17 | Detect dead entries: videos titled "Deleted video", "Private video", or bracketed variants |
| FR-18 | Generate per-playlist statistics including top channels and unique channel count |
| FR-19 | Save analysis to `data/latest_analysis.json` and a timestamped copy |

### 6.4 Proposal (`propose`)

| ID | Requirement |
|---|---|
| FR-20 | Generate action plan with five action types: `remove_duplicate`, `remove_dead_videos`, `rename_playlist`, `merge_playlists`, `delete_empty_playlist` |
| FR-21 | Each action includes an `approved` field (null = pending, true = approved, false = rejected) |
| FR-22 | Proposal file is human-editable JSON; users can pre-approve/reject actions before running execute |
| FR-23 | Include estimated API call count and quota unit cost in proposal summary |
| FR-24 | For merges, default to keeping the playlist with the most videos |
| FR-25 | Save proposal to `data/plans/latest_proposal.json` and a timestamped copy |

### 6.5 Execution (`execute`)

| ID | Requirement |
|---|---|
| FR-26 | Interactive approval: batch approval per action type (y/n/review) |
| FR-27 | Individual review mode: approve/reject each action separately |
| FR-28 | Execute only approved actions; skip rejected and pending |
| FR-29 | Rate limit API calls to max 8 requests/second via sliding window |
| FR-30 | Track quota units consumed per operation |
| FR-31 | Catch and log API errors per-action without stopping the run |
| FR-32 | For rename operations, fetch current snippet first to preserve description and metadata |
| FR-33 | For merge operations, deduplicate videos before inserting into target playlist |
| FR-34 | For merge operations, delete source playlist after successful merge |
| FR-35 | Report success/failure counts and total quota usage |

### 6.6 Status (`status`)

| ID | Requirement |
|---|---|
| FR-36 | Show authentication state (valid, expired, invalid, missing) |
| FR-37 | Show export state (playlist/video counts, timestamp) |
| FR-38 | Show analysis summary (duplicate counts) |
| FR-39 | Show proposal state (total/approved/rejected/pending action counts) |

## 7. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-1 | Single-file architecture; all code in `yt_organizer.py` |
| NFR-2 | No database; all state in local JSON files under `data/` |
| NFR-3 | Cross-platform: Linux, macOS, Windows (run scripts provided for each) |
| NFR-4 | Python 3.8+ compatibility |
| NFR-5 | OAuth token file permissions hardened to mode 600 on Unix systems |
| NFR-6 | All JSON I/O uses explicit UTF-8 encoding |
| NFR-7 | No third-party dependencies beyond Google API client libraries |
| NFR-8 | Credential-bearing files (`token.json`, `client_config.json`) excluded from git |

## 8. Technical Constraints

- YouTube Data API v3 daily quota: 10,000 units
- List operations: 1 unit each
- Write operations (insert, update, delete): 50 units each
- Rate limit: 8 requests/second enforced client-side
- OAuth 2.0 Desktop app flow requires browser access for initial authentication

## 9. Data Model

### Export Structure
```json
{
  "exported_at": "ISO datetime",
  "total_playlists": "int",
  "total_videos": "int",
  "liked_videos_count": "int",
  "api_calls_made": "int",
  "quota_units_used": "int",
  "playlists": [
    {
      "id": "playlist ID",
      "title": "string",
      "description": "string",
      "published_at": "ISO datetime",
      "privacy": "public|private|unlisted",
      "video_count": "int",
      "items": [
        {
          "playlist_item_id": "string",
          "video_id": "string",
          "title": "string",
          "channel_title": "string",
          "position": "int",
          "added_at": "ISO datetime",
          "privacy": "string"
        }
      ]
    }
  ],
  "liked_videos": { "...same structure..." }
}
```

### Proposal Action Types

| Type | Fields | API Cost |
|---|---|---|
| `remove_duplicate` | playlist_item_ids to remove | 50 units per removal |
| `remove_dead_videos` | playlist_item_ids to remove | 50 units per removal |
| `rename_playlist` | current_title, suggested_title | 1 (list) + 50 (update) units |
| `merge_playlists` | keep_playlist, merge_from list | Variable (inserts + deletes) |
| `delete_empty_playlist` | playlist_id | 50 units |

## 10. Dependencies

| Package | Purpose |
|---|---|
| `google-api-python-client` | YouTube Data API v3 client |
| `google-auth` | OAuth 2.0 credential management |
| `google-auth-oauthlib` | Browser-based OAuth flow |
| `google-auth-httplib2` | HTTP transport for Google Auth |

## 11. Known Limitations

1. Execute is not fully idempotent: re-running after interruption may hit 404s on already-deleted items (caught, not fatal)
2. Cross-playlist duplicate detection flags but does not auto-generate removal actions (ambiguous which copy to keep)
3. Merge logic always keeps the playlist with the most videos; no manual target override from CLI
4. No `--dry-run` flag for execute
5. No filtering by playlist name or ID in analyze/propose

## 12. Success Criteria

- User can run the full pipeline (auth through execute) on a real YouTube account
- All six analysis categories produce accurate detection results
- Interactive approval flow works for both batch and individual review
- API rate limits and quota are respected throughout execution
- Multi-day sessions work via `run-day2.sh`
