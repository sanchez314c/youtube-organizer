# Contributing

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
   pip install pytest pytest-cov
   ```
4. Create a feature branch: `git checkout -b my-feature`

## Architecture Note

All application code lives in a single file: `yt_organizer.py`. This is intentional. Don't split it into modules without discussion in an issue first.

## Making Changes

1. Read `yt_organizer.py` in full before editing. It's ~1,200 lines.
2. Follow existing code patterns (section headers, `log()` for output, `rate_limit()` for API calls).
3. All JSON I/O must use `encoding="utf-8"`.
4. Any new API calls must go through `rate_limit()` and `track_quota()`.
5. Run the syntax check: `python -c "import ast; ast.parse(open('yt_organizer.py').read())"`
6. Run tests: `python -m pytest tests/ -v`

## Commit Messages

Use clear, descriptive commit messages. Format:

```
category: short description

Longer explanation if needed.
```

Categories: `fix`, `feat`, `docs`, `test`, `refactor`, `security`.

## Pull Request Process

1. Make sure tests pass
2. Update `changelog.md` with your changes
3. Update docs if you changed behavior
4. Open a PR against `main`
5. Describe what you changed and why

## What Not To Do

- Don't commit `data/token.json` or any credential files
- Don't change OAuth scopes without discussion
- Don't bypass rate limiting
- Don't add heavy dependencies (the tool is intentionally lightweight)
- Don't add a web UI, database, or server component

## Reporting Issues

Use the GitHub issue templates. Include:
- What you expected vs. what happened
- Python version and OS
- Relevant error output
- Steps to reproduce
