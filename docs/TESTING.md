# Testing

## Test Structure

```
tests/
  __init__.py
  test_analysis.py       # Analysis detection logic
  test_helpers.py        # Utility functions
  test_proposal.py       # Proposal generation
  conftest.py            # Shared fixtures
```

## Running Tests

```bash
# All tests
python -m pytest tests/ -v

# With coverage
python -m pytest tests/ --cov=yt_organizer --cov-report=term-missing

# Single file
python -m pytest tests/test_analysis.py -v
```

## Test Strategy

The tool interacts with the YouTube Data API, which can't be called in tests. All API-dependent code paths are tested by:

1. **Mocking the Google API client** for export/execute tests
2. **Testing analysis logic directly** with crafted export data (no mocks needed)
3. **Testing proposal generation** with crafted analysis data (no mocks needed)

### What's Tested Without Mocks

- `normalize_title()` - title normalization for comparison
- `find_similar_playlists()` - similarity detection with various input patterns
- `analyze_export()` - all six detection categories with synthetic data
- `generate_proposal()` - action plan generation from analysis results
- `describe_action()` - human-readable action descriptions
- `log()` - output formatting

### What Requires Mocks

- `authenticate()` / `get_service()` - OAuth flow
- `fetch_all_playlists()` - API pagination
- `fetch_playlist_items()` - API pagination
- `export_all()` - full export pipeline
- `execute_*()` functions - API write operations
- `rate_limit()` - timing-dependent (use `time.sleep` mock)

## Fixtures

`conftest.py` provides:

- `sample_export` - a complete export dict with realistic test data
- `sample_analysis` - analysis results from the sample export
- `sample_proposal` - proposal generated from the sample analysis

## Adding Tests

1. Add test file in `tests/` following the `test_*.py` naming convention
2. Import functions from `yt_organizer` using the project root in `sys.path`
3. Use fixtures from `conftest.py` for consistent test data
4. Mock API calls with `unittest.mock.patch` or `pytest-mock`
