# Development Guide

## Project Structure

```
youtube-organizer/
  yt_organizer.py           # All application code (~1,200 lines)
  run-source-linux.sh       # Linux run script
  run-source-mac.sh         # macOS run script
  run-source-windows.bat    # Windows run script
  run-day2.sh               # Resume after quota reset
  data/                     # Runtime data (gitignored)
  docs/                     # Documentation
  tests/                    # Test files
  resources/icons/          # Icon assets
  legacy/                   # Archived code
  archive/                  # Backup archives
```

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
pip install pytest pytest-cov  # For testing
```

## Architecture

Single-file design. All code lives in `yt_organizer.py`. The file is organized into sections:

1. **Config** - Constants, paths, directory creation
2. **Helpers** - `log()`, `rate_limit()`, `track_quota()`
3. **Authentication** - OAuth 2.0 flow
4. **Export** - Playlist fetching and JSON output
5. **Analysis** - Six detection passes
6. **Proposal** - Action plan generation
7. **Execution** - API write operations
8. **Status** - Pipeline state display
9. **Main** - CLI entry point

## Adding a New Analysis Category

1. Add detection logic in `analyze_export()` after the existing detection blocks
2. Add a new key to the `analysis` dict
3. Add display logic in `print_analysis()`
4. If the category should generate actions, add proposal logic in `generate_proposal()`
5. If the action type is new, add execution logic in `execute_proposal()` and a handler function

## Adding a New Action Type

1. Add generation logic in `generate_proposal()`
2. Add a description in `describe_action()`
3. Add execution handler in the `execute_proposal()` dispatch block
4. Create the handler function (e.g., `execute_my_action()`)
5. Use `rate_limit()` and `track_quota()` for any API calls

## Testing

```bash
python -m pytest tests/ -v
python -m pytest tests/ --cov=yt_organizer --cov-report=term-missing
```

Since the tool interacts with the YouTube API, tests mock the Google API client. See `tests/` for examples.

## Linting

```bash
python -m py_compile yt_organizer.py   # Syntax check
ruff check yt_organizer.py             # Linting (if ruff installed)
mypy yt_organizer.py                   # Type checking (if mypy installed)
```

## Code Style

- Standard Python conventions (PEP 8)
- Section headers use `# --- Section Name ---` comment blocks
- Functions include docstrings
- Log messages use the `log()` helper with severity levels
- All JSON I/O uses explicit `encoding="utf-8"`
