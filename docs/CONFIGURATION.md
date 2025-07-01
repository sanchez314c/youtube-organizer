# Configuration

## Environment Variables

YouTube Organizer uses two environment variables for authentication. No config files are needed.

| Variable | Required | Description |
|---|---|---|
| `YOUTUBE_CLIENT_ID` | Yes | OAuth 2.0 client ID from Google Cloud Console (Desktop app type) |
| `YOUTUBE_CLIENT_SECRET` | Yes | OAuth 2.0 client secret |

### Setting Variables

**Linux/macOS (temporary):**
```bash
export YOUTUBE_CLIENT_ID="123456789-abc.apps.googleusercontent.com"
export YOUTUBE_CLIENT_SECRET="GOCSPX-your-secret-here"
```

**Linux/macOS (persistent):**
Add the export lines to `~/.bashrc`, `~/.zshrc`, or `~/.profile`.

**Windows (temporary):**
```cmd
set YOUTUBE_CLIENT_ID=123456789-abc.apps.googleusercontent.com
set YOUTUBE_CLIENT_SECRET=GOCSPX-your-secret-here
```

**Windows (persistent):**
Use System Properties > Environment Variables, or `setx` command.

## Directory Structure

All runtime data lives under `data/` in the project root. Directories are created automatically on first run.

```
data/
  token.json              # OAuth token (auto-managed, mode 600)
  client_config.json      # Optional file-based OAuth config (mode 600)
  latest_analysis.json    # Most recent analysis
  exports/
    latest_export.json    # Current export
    youtube_export_*.json # Timestamped archives
  plans/
    latest_proposal.json  # Current proposal
    proposal_*.json       # Timestamped archives
```

## Constants (Hardcoded)

These values are set in `yt_organizer.py` and don't need user configuration:

| Constant | Value | Purpose |
|---|---|---|
| Rate limit | 8 requests/second | Sliding window, below YouTube's max |
| Pagination | 50 items/page | YouTube API max for list calls |
| Quota costs | list=1, write=50 | YouTube API published rates |
| OAuth scopes | `youtube`, `youtube.force-ssl` | Full playlist read/write access |
| Token permissions | mode 600 | Owner read/write only |

## File Permissions

On Unix systems, `token.json` and `client_config.json` are automatically set to mode 600 (owner read/write only). A startup check corrects permissions if they drift.

## Customizing Proposals

The proposal file (`data/plans/latest_proposal.json`) is designed to be edited by hand before running `execute`. Each action has an `"approved"` field:

- `null` - pending (will be asked interactively)
- `true` - approved (will execute)
- `false` - rejected (will skip)

You can also remove actions entirely or change suggested titles in rename actions.
