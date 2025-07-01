"""Tests for proposal generation in yt_organizer.py."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from yt_organizer import generate_proposal, analyze_export


class TestGenerateProposal:
    """Tests for generate_proposal()."""

    def _get_analysis(self, sample_export, tmp_path):
        """Helper: run analysis to get data for proposal tests."""
        with patch("yt_organizer.DATA_DIR", tmp_path):
            return analyze_export(sample_export)

    def test_generates_remove_duplicate_actions(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        remove_dupes = [a for a in proposal["actions"] if a["type"] == "remove_duplicate"]
        assert len(remove_dupes) >= 1
        # Should remove vid_aaa duplicate from Cooking Tutorials
        vid_aaa_action = [a for a in remove_dupes if a["video_id"] == "vid_aaa"]
        assert len(vid_aaa_action) == 1
        assert vid_aaa_action[0]["remove_count"] == 1

    def test_generates_remove_dead_videos_actions(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        dead_actions = [a for a in proposal["actions"] if a["type"] == "remove_dead_videos"]
        assert len(dead_actions) == 1
        assert dead_actions[0]["playlist_title"] == "OLD VIDEOS"
        assert dead_actions[0]["count"] == 2

    def test_generates_rename_actions(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        rename_actions = [a for a in proposal["actions"] if a["type"] == "rename_playlist"]
        # "cooking tutorials" -> "Cooking Tutorials" (all lowercase fix)
        # "OLD VIDEOS" -> "Old Videos" (ALL CAPS fix)
        # "  Empty Playlist  " -> "Empty Playlist" (whitespace fix)
        titles = [a["current_title"] for a in rename_actions]
        # At least the lowercase and caps should generate renames
        assert any("cooking" in t.lower() for t in titles) or any("OLD" in t for t in titles)

    def test_generates_merge_actions(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        merge_actions = [a for a in proposal["actions"] if a["type"] == "merge_playlists"]
        # "Cooking Tutorials" and "cooking tutorials" are similar
        assert len(merge_actions) >= 1
        # The one with more videos should be kept
        for action in merge_actions:
            keep = action["keep_playlist"]
            for source in action["merge_from"]:
                assert keep["video_count"] >= source["video_count"]

    def test_generates_delete_empty_actions(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        delete_actions = [a for a in proposal["actions"] if a["type"] == "delete_empty_playlist"]
        assert len(delete_actions) >= 1
        titles = [a["playlist_title"] for a in delete_actions]
        assert "  Empty Playlist  " in titles

    def test_all_actions_have_approved_null(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        for action in proposal["actions"]:
            assert action["approved"] is None

    def test_all_actions_have_unique_ids(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        ids = [a["id"] for a in proposal["actions"]]
        assert len(ids) == len(set(ids))

    def test_summary_has_required_fields(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(analysis, sample_export)

        summary = proposal["summary"]
        assert "total_actions" in summary
        assert "by_type" in summary
        assert "estimated_api_calls" in summary
        assert "estimated_quota_units" in summary
        assert summary["total_actions"] == len(proposal["actions"])

    def test_proposal_files_written(self, sample_export, tmp_path):
        analysis = self._get_analysis(sample_export, tmp_path)
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            generate_proposal(analysis, sample_export)

        assert (plans_dir / "latest_proposal.json").exists()
        proposal_files = list(plans_dir.glob("proposal_*.json"))
        assert len(proposal_files) == 1

    def test_empty_analysis_produces_empty_proposal(self, tmp_path):
        """Analysis with no issues should produce a proposal with no actions."""
        empty_analysis = {
            "generated_at": "2025-04-01T12:00:00",
            "summary": {},
            "duplicate_videos": {},
            "cross_playlist_duplicates": [],
            "similar_playlists": [],
            "empty_playlists": [],
            "naming_issues": [],
            "deleted_private_videos": [],
            "playlist_stats": [],
        }
        empty_export = {"playlists": []}
        plans_dir = tmp_path / "plans"
        plans_dir.mkdir(exist_ok=True)
        with patch("yt_organizer.PLANS_DIR", plans_dir):
            proposal = generate_proposal(empty_analysis, empty_export)

        assert len(proposal["actions"]) == 0
        assert proposal["summary"]["total_actions"] == 0
