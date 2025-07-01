"""Tests for analysis functions in yt_organizer.py."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from yt_organizer import (
    analyze_export,
    find_similar_playlists,
)


class TestFindSimilarPlaylists:
    """Tests for find_similar_playlists()."""

    def test_exact_match(self):
        playlists = [
            {"title": "Cooking Tutorials", "id": "1", "video_count": 5, "items": []},
            {"title": "cooking tutorials", "id": "2", "video_count": 3, "items": []},
        ]
        groups = find_similar_playlists(playlists)
        assert len(groups) == 1
        assert len(groups[0]) == 2

    def test_substring_match(self):
        playlists = [
            {"title": "Cooking", "id": "1", "video_count": 5, "items": []},
            {"title": "Cooking Videos", "id": "2", "video_count": 3, "items": []},
        ]
        groups = find_similar_playlists(playlists)
        assert len(groups) == 1

    def test_digit_stripped_match(self):
        playlists = [
            {"title": "Best of 2024", "id": "1", "video_count": 5, "items": []},
            {"title": "Best of 2025", "id": "2", "video_count": 3, "items": []},
        ]
        groups = find_similar_playlists(playlists)
        assert len(groups) == 1

    def test_word_overlap_match(self):
        playlists = [
            {"title": "Best Python Programming Tutorials", "id": "1", "video_count": 5, "items": []},
            {"title": "Best Python Programming Videos", "id": "2", "video_count": 3, "items": []},
        ]
        groups = find_similar_playlists(playlists)
        assert len(groups) == 1

    def test_no_match(self):
        playlists = [
            {"title": "Cooking", "id": "1", "video_count": 5, "items": []},
            {"title": "Programming", "id": "2", "video_count": 3, "items": []},
        ]
        groups = find_similar_playlists(playlists)
        assert len(groups) == 0

    def test_empty_list(self):
        groups = find_similar_playlists([])
        assert len(groups) == 0

    def test_single_playlist(self):
        playlists = [
            {"title": "Only One", "id": "1", "video_count": 5, "items": []},
        ]
        groups = find_similar_playlists(playlists)
        assert len(groups) == 0

    def test_three_similar(self):
        playlists = [
            {"title": "Music Playlist", "id": "1", "video_count": 10, "items": []},
            {"title": "music playlist", "id": "2", "video_count": 5, "items": []},
            {"title": "MUSIC PLAYLIST", "id": "3", "video_count": 3, "items": []},
        ]
        groups = find_similar_playlists(playlists)
        assert len(groups) == 1
        assert len(groups[0]) == 3


class TestAnalyzeExport:
    """Tests for analyze_export()."""

    def test_detects_within_playlist_duplicates(self, sample_export, tmp_path):
        """The first playlist has vid_aaa at positions 0 and 2."""
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        assert "Cooking Tutorials" in analysis["duplicate_videos"]
        dupes = analysis["duplicate_videos"]["Cooking Tutorials"]["duplicates"]
        assert len(dupes) == 1
        assert dupes[0]["video_id"] == "vid_aaa"
        assert dupes[0]["count"] == 2

    def test_detects_cross_playlist_duplicates(self, sample_export, tmp_path):
        """vid_bbb appears in both 'Cooking Tutorials' and 'New Playlist'."""
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        cross = analysis["cross_playlist_duplicates"]
        bbb_entries = [c for c in cross if c["video_id"] == "vid_bbb"]
        assert len(bbb_entries) == 1
        assert bbb_entries[0]["count"] == 2

    def test_detects_similar_playlists(self, sample_export, tmp_path):
        """'Cooking Tutorials' and 'cooking tutorials' should be flagged."""
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        similar = analysis["similar_playlists"]
        assert len(similar) >= 1
        titles = []
        for group in similar:
            for pl in group["playlists"]:
                titles.append(pl["title"])
        assert "Cooking Tutorials" in titles
        assert "cooking tutorials" in titles

    def test_detects_empty_playlists(self, sample_export, tmp_path):
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        empty_titles = [e["title"] for e in analysis["empty_playlists"]]
        assert "  Empty Playlist  " in empty_titles

    def test_detects_naming_issues(self, sample_export, tmp_path):
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        naming = analysis["naming_issues"]
        titles = [n["title"] for n in naming]

        # "  Empty Playlist  " has leading/trailing whitespace
        assert "  Empty Playlist  " in titles

        # "OLD VIDEOS" is ALL CAPS
        assert "OLD VIDEOS" in titles

        # "cooking tutorials" is all lowercase
        assert "cooking tutorials" in titles

        # "New Playlist" is a generic name
        assert "New Playlist" in titles

    def test_detects_dead_videos(self, sample_export, tmp_path):
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        dead = analysis["deleted_private_videos"]
        assert len(dead) == 1
        assert dead[0]["playlist_title"] == "OLD VIDEOS"
        assert dead[0]["count"] == 2

    def test_summary_counts(self, sample_export, tmp_path):
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        s = analysis["summary"]
        assert s["total_playlists"] == 5
        # Total items across all playlists: 3 + 1 + 0 + 2 + 1 = 7
        assert s["total_video_entries"] == 7
        # vid_aaa, vid_bbb, vid_ccc, vid_deleted1, vid_private1 = 5 unique
        assert s["unique_videos"] == 5
        assert s["duplicate_entries"] == 2

    def test_playlist_stats(self, sample_export, tmp_path):
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analysis = analyze_export(sample_export)

        stats = analysis["playlist_stats"]
        assert len(stats) == 5
        cooking_stats = [s for s in stats if s["title"] == "Cooking Tutorials"][0]
        assert cooking_stats["video_count"] == 3

    def test_analysis_files_written(self, sample_export, tmp_path):
        with patch("yt_organizer.DATA_DIR", tmp_path):
            analyze_export(sample_export)

        assert (tmp_path / "latest_analysis.json").exists()
        # Check the timestamped file exists too
        analysis_files = list(tmp_path.glob("analysis_*.json"))
        assert len(analysis_files) == 1
