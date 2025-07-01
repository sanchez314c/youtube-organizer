"""Tests for helper functions in yt_organizer.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from yt_organizer import log, normalize_title, describe_action


class TestLog:
    """Tests for the log() helper."""

    def test_log_info(self, capsys):
        log("Test message", "INFO")
        captured = capsys.readouterr()
        assert "Test message" in captured.out

    def test_log_error(self, capsys):
        log("Error occurred", "ERROR")
        captured = capsys.readouterr()
        assert "Error occurred" in captured.out

    def test_log_ok(self, capsys):
        log("All good", "OK")
        captured = capsys.readouterr()
        assert "All good" in captured.out

    def test_log_warn(self, capsys):
        log("Watch out", "WARN")
        captured = capsys.readouterr()
        assert "Watch out" in captured.out

    def test_log_step(self, capsys):
        log("Starting phase", "STEP")
        captured = capsys.readouterr()
        assert "Starting phase" in captured.out

    def test_log_unknown_level(self, capsys):
        log("Unknown level", "UNKNOWN")
        captured = capsys.readouterr()
        assert "Unknown level" in captured.out


class TestNormalizeTitle:
    """Tests for normalize_title()."""

    def test_basic_normalization(self):
        assert normalize_title("Hello World") == "hello world"

    def test_strips_whitespace(self):
        assert normalize_title("  Hello  ") == "hello"

    def test_removes_punctuation(self):
        assert normalize_title("Hello, World!") == "hello world"

    def test_collapses_spaces(self):
        assert normalize_title("hello   world") == "hello world"

    def test_empty_string(self):
        assert normalize_title("") == ""

    def test_unicode(self):
        result = normalize_title("Playlist - Best of 2025")
        assert "playlist" in result
        assert "best" in result
        assert "2025" in result

    def test_all_caps(self):
        assert normalize_title("ALL CAPS TITLE") == "all caps title"

    def test_mixed_case(self):
        assert normalize_title("CamelCase Title") == "camelcase title"

    def test_special_chars_only(self):
        assert normalize_title("---") == ""

    def test_numbers_preserved(self):
        result = normalize_title("Top 10 Videos 2025")
        assert "10" in result
        assert "2025" in result


class TestDescribeAction:
    """Tests for describe_action()."""

    def test_remove_duplicate(self):
        action = {
            "type": "remove_duplicate",
            "remove_count": 2,
            "video_title": "Some Video Title That Is Fairly Long For Testing",
            "playlist_title": "My Playlist",
        }
        result = describe_action(action)
        assert "Remove" in result
        assert "My Playlist" in result

    def test_remove_dead_videos(self):
        action = {
            "type": "remove_dead_videos",
            "count": 5,
            "playlist_title": "Old Videos",
        }
        result = describe_action(action)
        assert "5" in result
        assert "Old Videos" in result

    def test_rename_playlist(self):
        action = {
            "type": "rename_playlist",
            "current_title": "old name",
            "suggested_title": "Old Name",
        }
        result = describe_action(action)
        assert "old name" in result
        assert "Old Name" in result

    def test_merge_playlists(self):
        action = {
            "type": "merge_playlists",
            "keep_playlist": {"title": "Main Playlist"},
            "merge_from": [
                {"title": "Playlist A"},
                {"title": "Playlist B"},
            ],
        }
        result = describe_action(action)
        assert "Main Playlist" in result
        assert "Playlist A" in result

    def test_delete_empty(self):
        action = {
            "type": "delete_empty_playlist",
            "playlist_title": "Empty One",
        }
        result = describe_action(action)
        assert "Empty One" in result

    def test_unknown_type(self):
        action = {"type": "unknown_action", "data": "test"}
        result = describe_action(action)
        # Falls through to json.dumps
        assert "unknown_action" in result
