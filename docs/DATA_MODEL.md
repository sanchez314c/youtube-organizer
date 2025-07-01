# Data Model

All data is stored as JSON files under `data/`. No database is used.

## Export Schema

File: `data/exports/latest_export.json`

```
{
  "exported_at": string (ISO 8601 datetime),
  "total_playlists": integer,
  "total_videos": integer,
  "liked_videos_count": integer,
  "api_calls_made": integer,
  "quota_units_used": integer,
  "playlists": [Playlist],
  "liked_videos": Playlist
}
```

### Playlist Object

```
{
  "id": string (YouTube playlist ID),
  "title": string,
  "description": string,
  "published_at": string (ISO 8601),
  "privacy": "public" | "private" | "unlisted",
  "video_count": integer (reported by API),
  "thumbnails": object (YouTube thumbnail URLs),
  "items": [PlaylistItem],
  "is_system_playlist": boolean (only on liked_videos)
}
```

### PlaylistItem Object

```
{
  "playlist_item_id": string (YouTube playlist item ID),
  "video_id": string (YouTube video ID),
  "title": string,
  "description": string,
  "channel_title": string,
  "channel_id": string,
  "position": integer (0-indexed),
  "added_at": string (ISO 8601),
  "privacy": string
}
```

## Analysis Schema

File: `data/latest_analysis.json`

```
{
  "generated_at": string (ISO 8601),
  "summary": {
    "total_playlists": integer,
    "total_video_entries": integer,
    "unique_videos": integer,
    "duplicate_entries": integer,
    "duplicate_percentage": float
  },
  "duplicate_videos": {
    "<playlist_title>": {
      "playlist_id": string,
      "duplicates": [DuplicateEntry],
      "total_dupes": integer
    }
  },
  "cross_playlist_duplicates": [CrossDuplicate],
  "similar_playlists": [SimilarGroup],
  "empty_playlists": [EmptyPlaylist],
  "naming_issues": [NamingIssue],
  "deleted_private_videos": [DeadVideoGroup],
  "playlist_stats": [PlaylistStat]
}
```

### DuplicateEntry
```
{
  "video_id": string,
  "title": string,
  "count": integer,
  "positions": [integer],
  "playlist_item_ids": [string]
}
```

### CrossDuplicate
```
{
  "video_id": string,
  "title": string,
  "in_playlists": [string (playlist titles)],
  "count": integer (unique playlist count)
}
```

## Proposal Schema

File: `data/plans/latest_proposal.json`

```
{
  "generated_at": string (ISO 8601),
  "actions": [Action],
  "summary": {
    "total_actions": integer,
    "by_type": { "<action_type>": integer },
    "estimated_api_calls": integer,
    "estimated_quota_units": integer
  }
}
```

### Action Object (varies by type)

Common fields on all actions:
```
{
  "id": integer,
  "type": string,
  "approved": null | true | false
}
```

Type-specific fields are documented in `docs/API_REFERENCE.md`.

## File Lifecycle

```
auth  -->  data/token.json
export --> data/exports/youtube_export_YYYYMMDD_HHMMSS.json
           data/exports/latest_export.json
analyze -> data/analysis_YYYYMMDD_HHMMSS.json
           data/latest_analysis.json
propose -> data/plans/proposal_YYYYMMDD_HHMMSS.json
           data/plans/latest_proposal.json
```

Each stage writes both a timestamped archive and a "latest" copy. The "latest" file is what downstream stages read. Timestamped files are for history.
