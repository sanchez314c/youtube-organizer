# Error Handling

## Strategy

YouTube Organizer uses a fail-safe approach: individual operation failures are logged and counted but don't stop the run. This is important because YouTube API operations are not transactional, and partial completion is better than stopping mid-batch.

## Error Categories

### Authentication Errors

| Error | Handling |
|---|---|
| Missing environment variables | `sys.exit(1)` with message |
| Corrupted token file | Catches exception, sets `creds = None`, triggers re-auth |
| Token refresh failure | Catches exception, triggers fresh OAuth flow |
| No token file when required | `sys.exit(1)` with instruction to run `auth` |

### API Errors (Export)

| Error | Handling |
|---|---|
| Playlist 404 | `HttpError` caught, returns empty items list, logs warning |
| Rate limit exceeded | `rate_limit()` sleeps before next call |
| Generic `HttpError` | Re-raised (crashes the export) |

### API Errors (Execute)

| Error | Handling |
|---|---|
| Per-action `HttpError` | Caught, logged, added to `results["errors"]`, run continues |
| Per-action generic `Exception` | Caught, logged, added to `results["errors"]`, run continues |
| `videoNotFound` during merge | Caught specifically, logs warning, skips the video |

### Data Errors

| Error | Handling |
|---|---|
| No export file | `sys.exit(1)` with instruction to run `export` |
| No proposal file | `sys.exit(1)` with instruction to run `propose` |
| Empty proposal | Logs warning, returns without executing |

## Error Reporting

During execution, errors are collected in a results dict:

```python
results = {"success": 0, "failed": 0, "errors": []}
```

Each failed action appends `{"action_id": int, "error": str}` to the errors list. At the end, all errors are printed with their action IDs.

## Logging

All output goes through `log(msg, level)`:

| Level | Prefix | Usage |
|---|---|---|
| `INFO` | `>` | General progress |
| `WARN` | Warning sign | Non-fatal issues |
| `ERROR` | X mark | Failures |
| `OK` | Checkmark | Success confirmations |
| `STEP` | Arrow | Major pipeline stages |

## Known Edge Cases

1. **Deleted playlist during execute**: If a playlist is deleted between propose and execute, the API returns 404. This is caught per-action and logged.
2. **Quota exhaustion mid-run**: Not explicitly detected. The API returns 403, which is caught as `HttpError`. Re-run after quota reset.
3. **Concurrent modification**: If another client modifies playlists during export, the export may be inconsistent. Re-run export for a fresh snapshot.
