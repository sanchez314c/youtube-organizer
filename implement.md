# Implementation Notes

## Current State (as of 2026-02-19)

The core pipeline is complete and functional. Was used to clean up an actual YouTube library across two days (split due to daily API quota limit).

### What's built
- Full 5-stage pipeline: auth, export, analyze, propose, execute
- Status command showing current pipeline state
- Rate limiting and quota tracking
- Interactive approval flow (batch or per-action)
- All analysis categories: within-playlist dupes, cross-playlist dupes, similar names, empty playlists, naming issues, dead entries
- All action types: remove duplicates, remove dead videos, rename, merge, delete empty

### Known limitations
- Execute is not idempotent: if a run is interrupted and re-run, it may attempt to delete already-deleted items, causing API 404 errors (these are caught and logged, not fatal)
- Cross-playlist duplicate detection flags but doesn't generate automatic removal actions (ambiguous which copy to keep)
- Merge playlist logic is one-directional: always keeps the playlist with the most videos. No way to specify the target playlist manually from the proposal JSON without editing it.
- No `.gitignore` included (token.json should be excluded from any repo)

## Potential Future Work

- Add `--dry-run` flag to execute that prints what would happen without calling the API
- Generate a `.gitignore` automatically on first run
- Add `--target` flag to merge command so user can specify which playlist to keep
- Handle idempotency in execute by catching 404 on delete and marking action complete anyway
- Add a `--filter` flag to analyze/propose to scope to specific playlists by name or ID
- Cross-playlist duplicate removal: generate optional actions to remove a video from all but one playlist, with user picking which playlist to keep it in
- Export could optionally include video metadata (duration, view count, publish date) via videos.list batched calls, but this costs significantly more quota
