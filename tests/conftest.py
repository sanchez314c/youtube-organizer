"""Shared fixtures for YouTube Organizer tests."""
import sys
from pathlib import Path

# Add project root to path so we can import yt_organizer
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest


@pytest.fixture
def sample_playlist_items():
    """Playlist items for testing."""
    return [
        {
            "playlist_item_id": "PLitem1",
            "video_id": "vid_aaa",
            "title": "How to Cook Pasta",
            "description": "A cooking tutorial",
            "channel_title": "Chef Channel",
            "channel_id": "UC_chef",
            "position": 0,
            "added_at": "2025-01-15T10:00:00Z",
            "privacy": "public",
        },
        {
            "playlist_item_id": "PLitem2",
            "video_id": "vid_bbb",
            "title": "Python Tutorial",
            "description": "Learn Python basics",
            "channel_title": "Code Channel",
            "channel_id": "UC_code",
            "position": 1,
            "added_at": "2025-02-10T14:30:00Z",
            "privacy": "public",
        },
        {
            "playlist_item_id": "PLitem3",
            "video_id": "vid_aaa",
            "title": "How to Cook Pasta",
            "description": "A cooking tutorial",
            "channel_title": "Chef Channel",
            "channel_id": "UC_chef",
            "position": 2,
            "added_at": "2025-03-05T09:00:00Z",
            "privacy": "public",
        },
    ]


@pytest.fixture
def sample_playlists(sample_playlist_items):
    """Complete playlist list for testing."""
    return [
        {
            "id": "PL_cooking",
            "title": "Cooking Tutorials",
            "description": "All my cooking videos",
            "published_at": "2024-06-01T00:00:00Z",
            "privacy": "public",
            "video_count": 3,
            "items": sample_playlist_items,
        },
        {
            "id": "PL_cooking2",
            "title": "cooking tutorials",
            "description": "More cooking stuff",
            "published_at": "2024-09-15T00:00:00Z",
            "privacy": "public",
            "video_count": 1,
            "items": [
                {
                    "playlist_item_id": "PLitem4",
                    "video_id": "vid_ccc",
                    "title": "Baking Bread",
                    "description": "Bread tutorial",
                    "channel_title": "Chef Channel",
                    "channel_id": "UC_chef",
                    "position": 0,
                    "added_at": "2025-01-20T11:00:00Z",
                    "privacy": "public",
                },
            ],
        },
        {
            "id": "PL_empty",
            "title": "  Empty Playlist  ",
            "description": "",
            "published_at": "2025-01-01T00:00:00Z",
            "privacy": "private",
            "video_count": 0,
            "items": [],
        },
        {
            "id": "PL_dead",
            "title": "OLD VIDEOS",
            "description": "Old stuff",
            "published_at": "2023-01-01T00:00:00Z",
            "privacy": "public",
            "video_count": 2,
            "items": [
                {
                    "playlist_item_id": "PLitem5",
                    "video_id": "vid_deleted1",
                    "title": "Deleted video",
                    "description": "",
                    "channel_title": "",
                    "channel_id": "",
                    "position": 0,
                    "added_at": "2023-06-01T00:00:00Z",
                    "privacy": "unknown",
                },
                {
                    "playlist_item_id": "PLitem6",
                    "video_id": "vid_private1",
                    "title": "Private video",
                    "description": "",
                    "channel_title": "",
                    "channel_id": "",
                    "position": 1,
                    "added_at": "2023-07-01T00:00:00Z",
                    "privacy": "unknown",
                },
            ],
        },
        {
            "id": "PL_generic",
            "title": "New Playlist",
            "description": "",
            "published_at": "2025-03-01T00:00:00Z",
            "privacy": "public",
            "video_count": 1,
            "items": [
                {
                    "playlist_item_id": "PLitem7",
                    "video_id": "vid_bbb",
                    "title": "Python Tutorial",
                    "description": "Learn Python basics",
                    "channel_title": "Code Channel",
                    "channel_id": "UC_code",
                    "position": 0,
                    "added_at": "2025-03-02T00:00:00Z",
                    "privacy": "public",
                },
            ],
        },
    ]


@pytest.fixture
def sample_export(sample_playlists):
    """Full export data structure."""
    total_videos = sum(len(pl.get("items", [])) for pl in sample_playlists)
    return {
        "exported_at": "2025-04-01T12:00:00",
        "total_playlists": len(sample_playlists),
        "total_videos": total_videos,
        "liked_videos_count": 0,
        "api_calls_made": 10,
        "quota_units_used": 10,
        "playlists": sample_playlists,
        "liked_videos": {
            "id": None,
            "title": "Liked Videos",
            "description": "",
            "privacy": "private",
            "video_count": 0,
            "items": [],
            "is_system_playlist": True,
        },
    }
