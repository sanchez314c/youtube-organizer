# Performance

## API Call Efficiency

### Export Phase

Export is the most API-intensive phase. Cost depends on library size:

- 1 list call per 50 playlists (pagination)
- 1 list call per 50 items per playlist (pagination)
- 1 list call for channel details (liked videos)
- 1 list call per 50 liked videos (pagination)

**Example**: 100 playlists averaging 25 videos each = ~102 API calls, 102 quota units.

### Execute Phase

Write operations cost 50 units each:

| Action | API Calls | Quota Cost |
|---|---|---|
| Remove 1 duplicate | 1 delete | 50 units |
| Remove N dead videos | N deletes | N * 50 units |
| Rename 1 playlist | 1 list + 1 update | 51 units |
| Delete empty playlist | 1 delete | 50 units |
| Merge (M videos, K sources) | M inserts + K deletes + list calls | Variable |

## Rate Limiting

The sliding window rate limiter (`rate_limit()`) caps throughput at 8 requests/second. This is below YouTube's published limit but provides safety margin.

**Throughput**: ~8 API calls/second maximum.

**Export time estimate**: 100 playlists * 25 videos = ~2,600 items. At 50 items/page = ~52 page calls + 2 playlist pages = ~54 calls. At 8 calls/sec = ~7 seconds for API calls alone.

## Memory

All data is loaded into memory as Python dicts. For most libraries this is negligible. A library with 1,000 playlists and 50,000 total videos would produce an export JSON of roughly 20-30 MB, which Python handles without issue.

## Analysis Phase

Analysis is CPU-bound, no API calls. All operations are O(n) or O(n^2) in the number of playlists:

- Duplicate detection: O(n) per playlist (Counter)
- Cross-playlist detection: O(total_videos) (defaultdict)
- Similar name detection: O(playlists^2) (pairwise comparison)
- Other checks: O(n) linear scans

For a library of 200 playlists, analysis completes in under a second.

## Quota Budget

Daily limit: 10,000 units. Plan accordingly:

| Operation | Typical Cost |
|---|---|
| Full export (100 playlists) | ~100 units |
| Remove 50 duplicates | 2,500 units |
| Remove 30 dead videos | 1,500 units |
| 5 renames | 255 units |
| Delete 10 empty playlists | 500 units |
| 3 merges (20 videos each) | ~3,150 units |

The proposal phase estimates total quota cost before any writes happen.
