# Changelog

## 2026-04-07 — Full Repository Pipeline (Master Control)

### Documentation
- **PRD generated** (`docs/PRD.md`) with 39 functional requirements, 8 non-functional requirements, data model schemas, and success criteria
- **10 new docs created** in `docs/`: API_REFERENCE, CONFIGURATION, DATA_MODEL, DEPLOYMENT, DEVELOPMENT, ERROR_HANDLING, PERFORMANCE, TESTING, TROUBLESHOOTING, CHANGELOG_GUIDE
- **DOCUMENTATION_INDEX rebuilt** with full inventory of all 15+ documentation files
- **Root files added**: CONTRIBUTING.md, CODE_OF_CONDUCT.md, SECURITY.md, requirements.txt, requirements-dev.txt

### Testing
- **Test suite created** (49 tests): test_helpers.py (16 tests), test_analysis.py (17 tests), test_proposal.py (10 tests)
- **Shared fixtures** in conftest.py with realistic sample data
- **Coverage**: 31% overall, 100% of testable business logic (analysis, proposal, helpers)

### GitHub Infrastructure
- **CI workflow** (`.github/workflows/ci.yml`): Python 3.8-3.12 matrix, syntax check, pytest, coverage, ruff lint
- **Issue templates**: bug report, feature request
- **PR template** with checklist

### Code Quality
- **21 lint issues fixed** via ruff: removed unused `hashlib` import, 4 unused variables, 16 unnecessary f-string prefixes
- **6 test lint issues fixed**: removed unused imports across test files
- **Missing `encoding="utf-8"`** added to `open()` call in propose command (line 1209, missed in prior audit)

### Security
- **pip upgraded** from 24.0 to 26.0.1 to fix CVE-2025-8869 and CVE-2026-1703
- **bandit scan**: 1 false positive (token_uri URL), no real issues
- **pip-audit**: clean after pip upgrade

## 2026-03-14 17:09 — Security & Quality Audit (Master Control)

### Security
- **CRITICAL: token.json permissions hardened to 600** — `authenticate()` now calls `chmod(600)` immediately after writing the token file. A startup block auto-corrects permissions on any existing `token.json` or `client_config.json` if looser than 600.
- **`data/client_config.json` added to .gitignore** — prevents accidental credential commit if user creates the file-based OAuth config.

### Bug Fixes
- **execute_rename_playlist: data loss corrected** — the YouTube API update call now fetches the current snippet first and mutates only the `title` field, preserving description, defaultLanguage, and tags that were previously silently blanked.
- **rate_limit: stale timestamp after sleep corrected** — post-sleep re-prune added before appending new timestamp, ensuring the 1-second window is accurate.

### Robustness
- **All JSON file I/O now uses explicit `encoding="utf-8"`** — fixes potential UnicodeDecodeError and data corruption for non-ASCII playlist/video titles across 10 open() call sites in export_all, load_latest_export, analyze_export, generate_proposal, execute_proposal, and show_status.

### Code Quality
- **Dead variable `page_num` removed** from `fetch_playlist_items` — was declared and incremented but never read.
- **run-day2.sh: added `set -e`** — script now aborts on Python error instead of continuing silently.
- **Misleading log message corrected**: "Symlinked to latest" changed to "Copied to latest" (the code copies, not symlinks).
- **rate_limit docstring corrected**: "max ~10 req/sec" changed to "max ~8 req/sec" to match the actual threshold.

### Audit Artifacts
- `AUDIT_REPORT.md` written with full findings, severity table, and per-issue remediation notes.

## 2026-02-19

### Initial build
- Full pipeline implemented: auth, export, analyze, propose, execute, status commands
- Google OAuth 2.0 authentication with token persistence and auto-refresh
- Playlist export with pagination (all playlists + items + liked videos)
- Analysis engine: within-playlist duplicates, cross-playlist duplicates, similar playlist name detection, empty playlist detection, naming issue detection, dead video entry detection
- Proposal engine: generates structured JSON action plan with approve/reject per action
- Execution engine: interactive batch/individual approval, rate limiting (8 req/sec), quota tracking
- Merge playlist support: moves videos, deduplicates, deletes source after merge
- `run-day2.sh` helper for continuing execution after daily API quota reset
- All data stored as local JSON in `data/` directory
