# Version Map

## Current Version

| Component | Version | Notes |
|---|---|---|
| Application | 1.0.0 | Initial release — full pipeline functional |
| Python | 3.11 | Minimum 3.8, recommended 3.11 |
| google-api-python-client | latest | No pinned version required |
| google-auth | latest | No pinned version required |
| google-auth-oauthlib | latest | No pinned version required |
| google-auth-httplib2 | latest | No pinned version required |

## History

### v1.0.0 — 2026-02-19

- Initial build
- Full 5-stage pipeline: auth, export, analyze, propose, execute
- Google OAuth 2.0 with token persistence and auto-refresh
- Six analysis categories: within-playlist duplicates, cross-playlist duplicates, similar names, empty playlists, naming issues, dead entries
- Five action types: remove_duplicate, remove_dead_videos, rename_playlist, merge_playlists, delete_empty_playlist
- Interactive approval flow (batch or per-action)
- Rate limiting: 8 requests/second sliding window
- Quota tracking with per-stage reporting
- `run-day2.sh` helper for multi-day execution sessions
