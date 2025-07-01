# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 1.0.x | Yes |

## Reporting a Vulnerability

If you find a security vulnerability, do NOT open a public issue.

Email the maintainer directly or use GitHub's private vulnerability reporting feature.

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if you have one)

You should receive a response within 48 hours. We take security seriously, especially given this tool handles OAuth credentials and has write access to YouTube accounts.

## Security Measures in Place

### Credential Protection
- OAuth token file (`data/token.json`) is set to mode 600 (owner read/write only) on Unix systems
- Permissions are auto-corrected on startup if they drift
- `client_config.json` is also hardened to mode 600 if present
- Both credential files are in `.gitignore`
- Environment variables are used for client ID and secret (not stored in code)

### API Safety
- Rate limiting (8 req/sec) prevents accidental API abuse
- Quota tracking warns before exceeding daily limits
- Interactive approval required before any destructive operations
- No silent batch execution without user consent

### Data Handling
- All exported data stays local (JSON files on disk)
- No data is sent to any service other than the YouTube Data API
- No analytics, telemetry, or phone-home behavior
- Token refresh is handled locally through Google's auth library

## Known Considerations

1. The `data/token.json` file contains a refresh token that grants full YouTube read/write access. Treat it like a password.
2. If the token file is compromised, revoke it immediately in [Google Cloud Console](https://console.cloud.google.com) > API & Services > Credentials.
3. The tool requests `youtube` and `youtube.force-ssl` scopes, which is broader than read-only. This is required for the execute phase (deleting/moving/renaming playlists).
