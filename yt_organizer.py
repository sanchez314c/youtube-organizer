#!/usr/bin/env python3
"""
YouTube Library Organizer — Master Control
==========================================
Full pipeline: Export → Analyze → Propose → Execute

Usage:
    python yt_organizer.py auth          # Authenticate with Google OAuth2
    python yt_organizer.py export        # Export all playlists to JSON
    python yt_organizer.py analyze       # Analyze duplicates & issues
    python yt_organizer.py propose       # Generate reorganization plan
    python yt_organizer.py execute       # Execute approved changes
    python yt_organizer.py status        # Show current state
"""

import os
import sys
import json
import re
import stat
import time
from datetime import datetime
from pathlib import Path
from collections import defaultdict, Counter

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ─── Config ───────────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = DATA_DIR / "exports"
PLANS_DIR = DATA_DIR / "plans"
TOKEN_FILE = DATA_DIR / "token.json"
CLIENT_CONFIG_FILE = DATA_DIR / "client_config.json"

SCOPES = [
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]

# Rate limiting
API_CALLS = 0
API_CALL_TIMESTAMPS = []
QUOTA_COST_TRACKER = 0

# YouTube API quota costs (units per call)
QUOTA_COSTS = {
    "list": 1,
    "insert": 50,
    "update": 50,
    "delete": 50,
}

for d in [DATA_DIR, EXPORT_DIR, PLANS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Harden token file permissions on startup if the file already exists
if TOKEN_FILE.exists():
    current_mode = TOKEN_FILE.stat().st_mode & 0o777
    if current_mode != 0o600:
        TOKEN_FILE.chmod(stat.S_IRUSR | stat.S_IWUSR)

# Harden client_config.json permissions if it exists
if CLIENT_CONFIG_FILE.exists():
    current_mode = CLIENT_CONFIG_FILE.stat().st_mode & 0o777
    if current_mode != 0o600:
        CLIENT_CONFIG_FILE.chmod(stat.S_IRUSR | stat.S_IWUSR)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def log(msg, level="INFO"):
    ts = datetime.now().strftime("%H:%M:%S")
    prefix = {"INFO": "▸", "WARN": "⚠", "ERROR": "✗", "OK": "✓", "STEP": "►"}
    print(f"  [{ts}] {prefix.get(level, '▸')} {msg}")


def rate_limit():
    """Respect YouTube API rate limits — max ~8 requests/sec."""
    global API_CALLS, API_CALL_TIMESTAMPS
    now = time.time()
    # Prune timestamps older than 1 second on every call to prevent unbounded growth
    API_CALL_TIMESTAMPS = [t for t in API_CALL_TIMESTAMPS if now - t < 1.0]
    if len(API_CALL_TIMESTAMPS) >= 8:
        sleep_time = 1.0 - (now - API_CALL_TIMESTAMPS[0]) + 0.1
        if sleep_time > 0:
            time.sleep(sleep_time)
        # Re-prune after sleep so the timestamp we append is inside the window
        now = time.time()
        API_CALL_TIMESTAMPS = [t for t in API_CALL_TIMESTAMPS if now - t < 1.0]
    API_CALL_TIMESTAMPS.append(time.time())
    API_CALLS += 1


def track_quota(operation):
    global QUOTA_COST_TRACKER
    cost = QUOTA_COSTS.get(operation, 1)
    QUOTA_COST_TRACKER += cost


# ─── Authentication ──────────────────────────────────────────────────────────

def get_client_config():
    """Build OAuth2 client config from environment variables."""
    client_id = os.environ.get("YOUTUBE_CLIENT_ID")
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET")

    if not client_id or not client_secret:
        log("YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET must be set in environment", "ERROR")
        sys.exit(1)

    return {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost", "urn:ietf:wg:oauth:2.0:oob"],
        }
    }


def authenticate():
    """Authenticate with Google OAuth2 and return YouTube API service."""
    creds = None

    if TOKEN_FILE.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
        except Exception as e:
            log(f"Token file corrupted, re-authenticating: {e}", "WARN")
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            log("Refreshing expired token...")
            try:
                creds.refresh(Request())
            except Exception:
                log("Refresh failed, need fresh authentication", "WARN")
                creds = None

        if not creds:
            log("Starting OAuth2 authentication flow...")
            log("A browser window will open. Sign in with your YouTube account.", "STEP")
            client_config = get_client_config()
            flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
            creds = flow.run_local_server(port=0, open_browser=True)
            log("Authentication successful!", "OK")

        # Save token for reuse — restrict to owner read/write only (mode 600)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
        TOKEN_FILE.chmod(stat.S_IRUSR | stat.S_IWUSR)
        log(f"Token saved to {TOKEN_FILE} (permissions: 600)", "OK")

    return build("youtube", "v3", credentials=creds)


def get_service():
    """Get authenticated YouTube API service."""
    if not TOKEN_FILE.exists():
        log("Not authenticated. Run: python yt_organizer.py auth", "ERROR")
        sys.exit(1)
    return authenticate()


# ─── Export ───────────────────────────────────────────────────────────────────

def fetch_all_playlists(youtube):
    """Fetch all playlists owned by the authenticated user."""
    playlists = []
    page_token = None

    while True:
        rate_limit()
        track_quota("list")
        request = youtube.playlists().list(
            part="snippet,contentDetails,status",
            mine=True,
            maxResults=50,
            pageToken=page_token,
        )
        response = request.execute()

        for item in response.get("items", []):
            playlists.append({
                "id": item["id"],
                "title": item["snippet"]["title"],
                "description": item["snippet"].get("description", ""),
                "published_at": item["snippet"]["publishedAt"],
                "privacy": item["status"]["privacyStatus"],
                "video_count": item["contentDetails"]["itemCount"],
                "thumbnails": item["snippet"].get("thumbnails", {}),
            })

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return playlists


def fetch_playlist_items(youtube, playlist_id, playlist_title=""):
    """Fetch all videos in a playlist."""
    items = []
    page_token = None

    while True:
        rate_limit()
        track_quota("list")
        try:
            request = youtube.playlistItems().list(
                part="snippet,contentDetails,status",
                playlistId=playlist_id,
                maxResults=50,
                pageToken=page_token,
            )
            response = request.execute()
        except HttpError as e:
            if e.resp.status == 404:
                log(f"Playlist {playlist_id} not found (may be deleted)", "WARN")
                return items
            raise

        for item in response.get("items", []):
            video_id = item["contentDetails"]["videoId"]
            snippet = item["snippet"]

            items.append({
                "playlist_item_id": item["id"],
                "video_id": video_id,
                "title": snippet.get("title", ""),
                "description": snippet.get("description", ""),
                "channel_title": snippet.get("videoOwnerChannelTitle", ""),
                "channel_id": snippet.get("videoOwnerChannelId", ""),
                "position": snippet["position"],
                "added_at": snippet["publishedAt"],
                "privacy": item.get("status", {}).get("privacyStatus", "unknown"),
            })

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return items


def fetch_liked_videos(youtube):
    """Fetch the user's liked videos playlist."""
    rate_limit()
    track_quota("list")
    request = youtube.channels().list(part="contentDetails", mine=True)
    response = request.execute()

    if not response.get("items"):
        log("Could not find channel info", "WARN")
        return None, []

    channel = response["items"][0]
    related = channel["contentDetails"]["relatedPlaylists"]
    likes_id = related.get("likes")

    if not likes_id:
        log("No liked videos playlist found", "WARN")
        return None, []

    log(f"Fetching liked videos (playlist: {likes_id})...")
    items = fetch_playlist_items(youtube, likes_id, "Liked Videos")
    return likes_id, items


def export_all(youtube):
    """Export all playlists and their contents."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_file = EXPORT_DIR / f"youtube_export_{timestamp}.json"

    log("Fetching all playlists...")
    playlists = fetch_all_playlists(youtube)
    log(f"Found {len(playlists)} playlists", "OK")

    # Fetch items for each playlist
    for i, pl in enumerate(playlists):
        pct = int((i + 1) / len(playlists) * 100)
        log(f"[{pct:3d}%] Fetching: {pl['title']} ({pl['video_count']} videos)")
        pl["items"] = fetch_playlist_items(youtube, pl["id"], pl["title"])
        actual = len(pl["items"])
        if actual != pl["video_count"]:
            log(f"  Expected {pl['video_count']} videos, got {actual} (deleted/private videos)", "WARN")

    # Fetch liked videos
    log("Fetching liked videos...")
    likes_id, liked_items = fetch_liked_videos(youtube)
    liked_data = {
        "id": likes_id,
        "title": "Liked Videos",
        "description": "Auto-generated liked videos playlist",
        "privacy": "private",
        "video_count": len(liked_items),
        "items": liked_items,
        "is_system_playlist": True,
    }

    export_data = {
        "exported_at": datetime.now().isoformat(),
        "total_playlists": len(playlists),
        "total_videos": sum(len(pl.get("items", [])) for pl in playlists),
        "liked_videos_count": len(liked_items),
        "api_calls_made": API_CALLS,
        "quota_units_used": QUOTA_COST_TRACKER,
        "playlists": playlists,
        "liked_videos": liked_data,
    }

    with open(export_file, "w", encoding="utf-8") as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)

    # Also save as "latest" for easy access
    latest = EXPORT_DIR / "latest_export.json"
    with open(latest, "w", encoding="utf-8") as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)

    log(f"Export saved to {export_file}", "OK")
    log(f"Copied to {latest}", "OK")
    log(f"API calls: {API_CALLS} | Quota units: {QUOTA_COST_TRACKER}", "INFO")

    return export_data


# ─── Analysis ─────────────────────────────────────────────────────────────────

def load_latest_export():
    """Load the most recent export."""
    latest = EXPORT_DIR / "latest_export.json"
    if not latest.exists():
        log("No export found. Run: python yt_organizer.py export", "ERROR")
        sys.exit(1)

    with open(latest, encoding="utf-8") as f:
        return json.load(f)


def normalize_title(title):
    """Normalize a title for comparison."""
    t = title.lower().strip()
    t = re.sub(r'[^\w\s]', '', t)
    t = re.sub(r'\s+', ' ', t)
    return t


def find_similar_playlists(playlists):
    """Find playlists with similar names that might be duplicates."""
    similar_groups = []
    seen = set()

    for i, p1 in enumerate(playlists):
        if i in seen:
            continue
        group = [p1]
        n1 = normalize_title(p1["title"])

        for j, p2 in enumerate(playlists):
            if j <= i or j in seen:
                continue
            n2 = normalize_title(p2["title"])

            # Check various similarity conditions
            is_similar = False

            # Exact normalized match
            if n1 == n2:
                is_similar = True
            # One contains the other
            elif n1 in n2 or n2 in n1:
                is_similar = True
            # Differ by only numbers/year
            elif re.sub(r'\d+', '', n1) == re.sub(r'\d+', '', n2):
                is_similar = True
            # High word overlap
            else:
                words1 = set(n1.split())
                words2 = set(n2.split())
                if words1 and words2:
                    overlap = len(words1 & words2) / max(len(words1), len(words2))
                    if overlap >= 0.7:
                        is_similar = True

            if is_similar:
                group.append(p2)
                seen.add(j)

        if len(group) > 1:
            seen.add(i)
            similar_groups.append(group)

    return similar_groups


def analyze_export(data):
    """Analyze exported data for issues."""
    playlists = data["playlists"]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = DATA_DIR / f"analysis_{timestamp}.json"

    analysis = {
        "generated_at": datetime.now().isoformat(),
        "summary": {},
        "duplicate_videos": {},
        "cross_playlist_duplicates": [],
        "similar_playlists": [],
        "empty_playlists": [],
        "naming_issues": [],
        "deleted_private_videos": [],
        "playlist_stats": [],
    }

    # ── Summary ──
    total_videos = sum(len(pl.get("items", [])) for pl in playlists)
    all_video_ids = []
    for pl in playlists:
        for item in pl.get("items", []):
            all_video_ids.append(item["video_id"])

    unique_videos = len(set(all_video_ids))
    analysis["summary"] = {
        "total_playlists": len(playlists),
        "total_video_entries": total_videos,
        "unique_videos": unique_videos,
        "duplicate_entries": total_videos - unique_videos,
        "duplicate_percentage": round((total_videos - unique_videos) / max(total_videos, 1) * 100, 1),
    }

    # ── Duplicates within each playlist ──
    for pl in playlists:
        items = pl.get("items", [])
        video_ids = [item["video_id"] for item in items]
        dupes = {vid: count for vid, count in Counter(video_ids).items() if count > 1}

        if dupes:
            dupe_details = []
            for vid, count in dupes.items():
                matching = [item for item in items if item["video_id"] == vid]
                dupe_details.append({
                    "video_id": vid,
                    "title": matching[0]["title"],
                    "count": count,
                    "positions": [item["position"] for item in matching],
                    "playlist_item_ids": [item["playlist_item_id"] for item in matching],
                })
            analysis["duplicate_videos"][pl["title"]] = {
                "playlist_id": pl["id"],
                "duplicates": dupe_details,
                "total_dupes": sum(d["count"] - 1 for d in dupe_details),
            }

    # ── Cross-playlist duplicates ──
    video_to_playlists = defaultdict(list)
    for pl in playlists:
        for item in pl.get("items", []):
            video_to_playlists[item["video_id"]].append({
                "playlist_title": pl["title"],
                "playlist_id": pl["id"],
                "video_title": item["title"],
                "position": item["position"],
            })

    cross_dupes = []
    for vid, appearances in video_to_playlists.items():
        if len(appearances) > 1:
            # Only flag if in 3+ playlists (2 might be intentional)
            playlist_names = list(set(a["playlist_title"] for a in appearances))
            cross_dupes.append({
                "video_id": vid,
                "title": appearances[0]["video_title"],
                "in_playlists": playlist_names,
                "count": len(playlist_names),
            })

    cross_dupes.sort(key=lambda x: x["count"], reverse=True)
    analysis["cross_playlist_duplicates"] = cross_dupes[:100]  # Top 100

    # ── Similar playlists ──
    similar_groups = find_similar_playlists(playlists)
    for group in similar_groups:
        analysis["similar_playlists"].append({
            "playlists": [
                {
                    "id": p["id"],
                    "title": p["title"],
                    "video_count": p.get("video_count", len(p.get("items", []))),
                    "privacy": p.get("privacy", "unknown"),
                }
                for p in group
            ],
            "recommendation": "Consider merging these playlists",
        })

    # ── Empty playlists ──
    for pl in playlists:
        items = pl.get("items", [])
        if len(items) == 0:
            analysis["empty_playlists"].append({
                "id": pl["id"],
                "title": pl["title"],
                "privacy": pl.get("privacy", "unknown"),
            })

    # ── Naming issues ──
    for pl in playlists:
        title = pl["title"]
        issues = []

        if title != title.strip():
            issues.append("Leading/trailing whitespace")
        if "  " in title:
            issues.append("Double spaces")
        if title.lower() == title and len(title) > 3:
            issues.append("All lowercase (consider title case)")
        if title.upper() == title and len(title) > 3:
            issues.append("ALL CAPS")
        if re.search(r'copy|Copy|COPY|\(\d+\)', title):
            issues.append("Looks like a copy/duplicate name")
        if re.match(r'^(Untitled|New [Pp]laylist|Playlist)', title):
            issues.append("Generic/default name")

        if issues:
            analysis["naming_issues"].append({
                "id": pl["id"],
                "title": title,
                "issues": issues,
            })

    # ── Deleted/private videos ──
    for pl in playlists:
        deleted = []
        for item in pl.get("items", []):
            if item["title"] in ["Deleted video", "Private video", "[Deleted video]", "[Private video]"]:
                deleted.append({
                    "video_id": item["video_id"],
                    "title": item["title"],
                    "position": item["position"],
                    "playlist_item_id": item["playlist_item_id"],
                })
        if deleted:
            analysis["deleted_private_videos"].append({
                "playlist_title": pl["title"],
                "playlist_id": pl["id"],
                "count": len(deleted),
                "items": deleted,
            })

    # ── Per-playlist stats ──
    for pl in playlists:
        items = pl.get("items", [])
        channels = Counter(item.get("channel_title", "Unknown") for item in items)
        analysis["playlist_stats"].append({
            "title": pl["title"],
            "id": pl["id"],
            "video_count": len(items),
            "privacy": pl.get("privacy", "unknown"),
            "top_channels": channels.most_common(5),
            "unique_channels": len(channels),
        })

    # Save
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(analysis, f, indent=2, ensure_ascii=False)

    latest_analysis = DATA_DIR / "latest_analysis.json"
    with open(latest_analysis, "w", encoding="utf-8") as f:
        json.dump(analysis, f, indent=2, ensure_ascii=False)

    return analysis


def print_analysis(analysis):
    """Print analysis in a readable format."""
    s = analysis["summary"]
    print("\n" + "=" * 70)
    print("  YOUTUBE LIBRARY ANALYSIS REPORT")
    print("=" * 70)

    print(f"\n  Total Playlists:       {s['total_playlists']}")
    print(f"  Total Video Entries:   {s['total_video_entries']}")
    print(f"  Unique Videos:         {s['unique_videos']}")
    print(f"  Duplicate Entries:     {s['duplicate_entries']} ({s['duplicate_percentage']}%)")

    # Within-playlist duplicates
    dupes = analysis["duplicate_videos"]
    if dupes:
        print(f"\n{'─' * 70}")
        print(f"  DUPLICATES WITHIN PLAYLISTS ({len(dupes)} playlists affected)")
        print(f"{'─' * 70}")
        for pl_title, info in dupes.items():
            print(f"\n  📁 {pl_title} ({info['total_dupes']} duplicates)")
            for d in info["duplicates"][:5]:
                print(f"     • {d['title'][:60]} (×{d['count']})")
            if len(info["duplicates"]) > 5:
                print(f"     ... and {len(info['duplicates']) - 5} more")

    # Similar playlists
    similar = analysis["similar_playlists"]
    if similar:
        print(f"\n{'─' * 70}")
        print(f"  SIMILAR PLAYLISTS ({len(similar)} groups found)")
        print(f"{'─' * 70}")
        for group in similar:
            [p["title"] for p in group["playlists"]]
            [str(p["video_count"]) for p in group["playlists"]]
            print("\n  Possible merge candidates:")
            for p in group["playlists"]:
                print(f"     • \"{p['title']}\" ({p['video_count']} videos, {p['privacy']})")

    # Empty playlists
    empty = analysis["empty_playlists"]
    if empty:
        print(f"\n{'─' * 70}")
        print(f"  EMPTY PLAYLISTS ({len(empty)})")
        print(f"{'─' * 70}")
        for ep in empty:
            print(f"     • \"{ep['title']}\" ({ep['privacy']})")

    # Naming issues
    naming = analysis["naming_issues"]
    if naming:
        print(f"\n{'─' * 70}")
        print(f"  NAMING ISSUES ({len(naming)} playlists)")
        print(f"{'─' * 70}")
        for n in naming:
            print(f"     • \"{n['title']}\" — {', '.join(n['issues'])}")

    # Deleted/private videos
    deleted = analysis["deleted_private_videos"]
    if deleted:
        total_deleted = sum(d["count"] for d in deleted)
        print(f"\n{'─' * 70}")
        print(f"  DELETED/PRIVATE VIDEOS ({total_deleted} total across {len(deleted)} playlists)")
        print(f"{'─' * 70}")
        for d in deleted:
            print(f"     • \"{d['playlist_title']}\" — {d['count']} dead videos")

    # Cross-playlist stats
    cross = analysis["cross_playlist_duplicates"]
    if cross:
        in_3_plus = [c for c in cross if c["count"] >= 3]
        print(f"\n{'─' * 70}")
        print("  CROSS-PLAYLIST DUPLICATES")
        print(f"{'─' * 70}")
        print(f"  Videos in 2+ playlists: {len(cross)}")
        print(f"  Videos in 3+ playlists: {len(in_3_plus)}")
        if in_3_plus:
            print("\n  Most duplicated videos:")
            for c in in_3_plus[:10]:
                print(f"     • \"{c['title'][:55]}\" — in {c['count']} playlists")

    print(f"\n{'=' * 70}")
    print("  Full report saved to: data/latest_analysis.json")
    print(f"{'=' * 70}\n")


# ─── Proposal Engine ─────────────────────────────────────────────────────────

def generate_proposal(analysis, export_data):
    """Generate a reorganization proposal based on analysis."""
    export_data["playlists"]
    proposal = {
        "generated_at": datetime.now().isoformat(),
        "actions": [],
        "summary": {},
    }

    action_id = 0

    # ── Action: Remove within-playlist duplicates ──
    for pl_title, info in analysis["duplicate_videos"].items():
        for dupe in info["duplicates"]:
            # Keep first occurrence, remove rest
            to_remove = dupe["playlist_item_ids"][1:]  # Keep [0]
            action_id += 1
            proposal["actions"].append({
                "id": action_id,
                "type": "remove_duplicate",
                "playlist_title": pl_title,
                "playlist_id": info["playlist_id"],
                "video_title": dupe["title"],
                "video_id": dupe["video_id"],
                "keep_position": dupe["positions"][0],
                "remove_playlist_item_ids": to_remove,
                "remove_count": len(to_remove),
                "approved": None,
            })

    # ── Action: Remove deleted/private videos ──
    for d in analysis["deleted_private_videos"]:
        action_id += 1
        proposal["actions"].append({
            "id": action_id,
            "type": "remove_dead_videos",
            "playlist_title": d["playlist_title"],
            "playlist_id": d["playlist_id"],
            "count": d["count"],
            "playlist_item_ids": [item["playlist_item_id"] for item in d["items"]],
            "approved": None,
        })

    # ── Action: Fix naming issues ──
    for n in analysis["naming_issues"]:
        suggested = n["title"].strip()
        suggested = re.sub(r'\s+', ' ', suggested)

        # Title case if all lowercase
        if "All lowercase" in n["issues"]:
            suggested = suggested.title()
        # Fix ALL CAPS
        if "ALL CAPS" in n["issues"]:
            suggested = suggested.title()

        if suggested != n["title"]:
            action_id += 1
            proposal["actions"].append({
                "id": action_id,
                "type": "rename_playlist",
                "playlist_id": n["id"],
                "current_title": n["title"],
                "suggested_title": suggested,
                "issues": n["issues"],
                "approved": None,
            })

    # ── Action: Merge similar playlists ──
    for group in analysis["similar_playlists"]:
        pls = group["playlists"]
        # Suggest keeping the one with most videos
        pls_sorted = sorted(pls, key=lambda p: p["video_count"], reverse=True)
        keep = pls_sorted[0]
        merge_into = pls_sorted[1:]

        action_id += 1
        proposal["actions"].append({
            "id": action_id,
            "type": "merge_playlists",
            "keep_playlist": {
                "id": keep["id"],
                "title": keep["title"],
                "video_count": keep["video_count"],
            },
            "merge_from": [
                {
                    "id": p["id"],
                    "title": p["title"],
                    "video_count": p["video_count"],
                }
                for p in merge_into
            ],
            "approved": None,
        })

    # ── Action: Delete empty playlists ──
    for ep in analysis["empty_playlists"]:
        action_id += 1
        proposal["actions"].append({
            "id": action_id,
            "type": "delete_empty_playlist",
            "playlist_id": ep["id"],
            "playlist_title": ep["title"],
            "approved": None,
        })

    # ── Summary ──
    type_counts = Counter(a["type"] for a in proposal["actions"])
    proposal["summary"] = {
        "total_actions": len(proposal["actions"]),
        "by_type": dict(type_counts),
        "estimated_api_calls": sum(
            a.get("remove_count", 0) or a.get("count", 0) or 1
            for a in proposal["actions"]
        ),
        "estimated_quota_units": sum(
            (a.get("remove_count", 0) or a.get("count", 0) or 1) * 50
            for a in proposal["actions"]
        ),
    }

    # Save
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    proposal_file = PLANS_DIR / f"proposal_{timestamp}.json"
    with open(proposal_file, "w", encoding="utf-8") as f:
        json.dump(proposal, f, indent=2, ensure_ascii=False)

    latest_proposal = PLANS_DIR / "latest_proposal.json"
    with open(latest_proposal, "w", encoding="utf-8") as f:
        json.dump(proposal, f, indent=2, ensure_ascii=False)

    return proposal


def print_proposal(proposal):
    """Print proposal in a readable format for user review."""
    actions = proposal["actions"]
    summary = proposal["summary"]

    print("\n" + "=" * 70)
    print("  YOUTUBE REORGANIZATION PROPOSAL")
    print("=" * 70)

    print(f"\n  Total Actions: {summary['total_actions']}")
    print(f"  Estimated API Calls: {summary['estimated_api_calls']}")
    print(f"  Estimated Quota Units: {summary['estimated_quota_units']} / 10,000 daily limit")

    for action_type, count in summary["by_type"].items():
        label = action_type.replace("_", " ").title()
        print(f"    • {label}: {count}")

    # Group by type
    by_type = defaultdict(list)
    for a in actions:
        by_type[a["type"]].append(a)

    if "remove_duplicate" in by_type:
        items = by_type["remove_duplicate"]
        total_removes = sum(a["remove_count"] for a in items)
        print(f"\n{'─' * 70}")
        print(f"  REMOVE WITHIN-PLAYLIST DUPLICATES ({total_removes} videos to remove)")
        print(f"{'─' * 70}")
        # Group by playlist
        by_pl = defaultdict(list)
        for a in items:
            by_pl[a["playlist_title"]].append(a)
        for pl_title, pl_actions in by_pl.items():
            count = sum(a["remove_count"] for a in pl_actions)
            print(f"\n  📁 {pl_title} ({count} duplicates to remove)")
            for a in pl_actions[:3]:
                print(f"     [{a['id']:3d}] Remove {a['remove_count']}× \"{a['video_title'][:50]}\"")
            if len(pl_actions) > 3:
                print(f"     ... and {len(pl_actions) - 3} more")

    if "remove_dead_videos" in by_type:
        items = by_type["remove_dead_videos"]
        total = sum(a["count"] for a in items)
        print(f"\n{'─' * 70}")
        print(f"  REMOVE DELETED/PRIVATE VIDEOS ({total} dead videos)")
        print(f"{'─' * 70}")
        for a in items:
            print(f"     [{a['id']:3d}] {a['playlist_title']}: remove {a['count']} dead videos")

    if "rename_playlist" in by_type:
        items = by_type["rename_playlist"]
        print(f"\n{'─' * 70}")
        print(f"  RENAME PLAYLISTS ({len(items)})")
        print(f"{'─' * 70}")
        for a in items:
            print(f"     [{a['id']:3d}] \"{a['current_title']}\" → \"{a['suggested_title']}\"")
            print(f"           Issues: {', '.join(a['issues'])}")

    if "merge_playlists" in by_type:
        items = by_type["merge_playlists"]
        print(f"\n{'─' * 70}")
        print(f"  MERGE SIMILAR PLAYLISTS ({len(items)} merges)")
        print(f"{'─' * 70}")
        for a in items:
            keep = a["keep_playlist"]
            print(f"\n     [{a['id']:3d}] Keep: \"{keep['title']}\" ({keep['video_count']} videos)")
            for m in a["merge_from"]:
                print(f"           ← Merge: \"{m['title']}\" ({m['video_count']} videos)")

    if "delete_empty_playlist" in by_type:
        items = by_type["delete_empty_playlist"]
        print(f"\n{'─' * 70}")
        print(f"  DELETE EMPTY PLAYLISTS ({len(items)})")
        print(f"{'─' * 70}")
        for a in items:
            print(f"     [{a['id']:3d}] Delete: \"{a['playlist_title']}\"")

    print(f"\n{'=' * 70}")
    print("  Review the proposal at: data/plans/latest_proposal.json")
    print("  Edit 'approved' fields (true/false) then run: python yt_organizer.py execute")
    print("  Or run execute to interactively approve each action.")
    print(f"{'=' * 70}\n")


# ─── Execution Engine ────────────────────────────────────────────────────────

def execute_proposal(youtube):
    """Execute an approved proposal."""
    proposal_file = PLANS_DIR / "latest_proposal.json"
    if not proposal_file.exists():
        log("No proposal found. Run: python yt_organizer.py propose", "ERROR")
        sys.exit(1)

    with open(proposal_file, encoding="utf-8") as f:
        proposal = json.load(f)

    actions = proposal["actions"]
    if not actions:
        log("No actions in proposal.", "WARN")
        return

    # Check if any are pre-approved
    unapproved = [a for a in actions if a.get("approved") is None]
    approved = [a for a in actions if a.get("approved") is True]
    [a for a in actions if a.get("approved") is False]

    if unapproved:
        log(f"{len(unapproved)} actions need approval. Starting interactive review...", "STEP")
        print()

        # Group by type for batch approval
        by_type = defaultdict(list)
        for a in unapproved:
            by_type[a["type"]].append(a)

        for action_type, type_actions in by_type.items():
            label = action_type.replace("_", " ").title()
            print(f"\n  ── {label} ({len(type_actions)} actions) ──")

            # Ask for batch approval
            batch = input(f"\n  Approve ALL {len(type_actions)} '{label}' actions? [y/n/review] ").strip().lower()

            if batch == "y":
                for a in type_actions:
                    a["approved"] = True
                log(f"Approved all {len(type_actions)} {label} actions", "OK")
            elif batch == "n":
                for a in type_actions:
                    a["approved"] = False
                log(f"Rejected all {len(type_actions)} {label} actions", "INFO")
            else:
                # Individual review
                for a in type_actions:
                    print(f"\n  Action #{a['id']}: {describe_action(a)}")
                    choice = input("  Approve? [y/n] ").strip().lower()
                    a["approved"] = (choice == "y")

        # Save updated proposal
        with open(proposal_file, "w", encoding="utf-8") as f:
            json.dump(proposal, f, indent=2, ensure_ascii=False)

    # Now execute approved actions
    approved = [a for a in actions if a.get("approved") is True]
    if not approved:
        log("No approved actions to execute.", "WARN")
        return

    log(f"Executing {len(approved)} approved actions...", "STEP")
    results = {"success": 0, "failed": 0, "errors": []}

    for i, action in enumerate(approved):
        pct = int((i + 1) / len(approved) * 100)
        log(f"[{pct:3d}%] Executing action #{action['id']}: {action['type']}")

        try:
            if action["type"] == "remove_duplicate":
                execute_remove_items(youtube, action["remove_playlist_item_ids"])
                results["success"] += 1
            elif action["type"] == "remove_dead_videos":
                execute_remove_items(youtube, action["playlist_item_ids"])
                results["success"] += 1
            elif action["type"] == "rename_playlist":
                execute_rename_playlist(youtube, action["playlist_id"], action["suggested_title"])
                results["success"] += 1
            elif action["type"] == "merge_playlists":
                execute_merge_playlists(youtube, action)
                results["success"] += 1
            elif action["type"] == "delete_empty_playlist":
                execute_delete_playlist(youtube, action["playlist_id"])
                results["success"] += 1
            else:
                log(f"Unknown action type: {action['type']}", "WARN")
        except HttpError as e:
            log(f"API error on action #{action['id']}: {e}", "ERROR")
            results["errors"].append({"action_id": action["id"], "error": str(e)})
            results["failed"] += 1
        except Exception as e:
            log(f"Error on action #{action['id']}: {e}", "ERROR")
            results["errors"].append({"action_id": action["id"], "error": str(e)})
            results["failed"] += 1

    log(f"Execution complete: {results['success']} succeeded, {results['failed']} failed", "OK")
    if results["errors"]:
        log("Errors:", "WARN")
        for err in results["errors"]:
            log(f"  Action #{err['action_id']}: {err['error']}", "ERROR")

    log(f"API calls: {API_CALLS} | Quota units: {QUOTA_COST_TRACKER}", "INFO")


def describe_action(action):
    """Human-readable description of an action."""
    t = action["type"]
    if t == "remove_duplicate":
        return f"Remove {action['remove_count']}× duplicate \"{action['video_title'][:50]}\" from \"{action['playlist_title']}\""
    elif t == "remove_dead_videos":
        return f"Remove {action['count']} deleted/private videos from \"{action['playlist_title']}\""
    elif t == "rename_playlist":
        return f"Rename \"{action['current_title']}\" → \"{action['suggested_title']}\""
    elif t == "merge_playlists":
        keep = action["keep_playlist"]["title"]
        merge = ", ".join(m["title"] for m in action["merge_from"])
        return f"Merge \"{merge}\" into \"{keep}\""
    elif t == "delete_empty_playlist":
        return f"Delete empty playlist \"{action['playlist_title']}\""
    return json.dumps(action, indent=2)


def execute_remove_items(youtube, playlist_item_ids):
    """Remove specific items from a playlist."""
    for item_id in playlist_item_ids:
        rate_limit()
        track_quota("delete")
        youtube.playlistItems().delete(id=item_id).execute()
        log(f"  Removed playlist item {item_id}", "OK")


def execute_rename_playlist(youtube, playlist_id, new_title):
    """Rename a playlist, preserving existing description and defaultLanguage."""
    # Fetch current snippet first — the update call replaces the entire snippet
    # object, so omitting fields (description, defaultLanguage) blanks them.
    rate_limit()
    track_quota("list")
    current = youtube.playlists().list(
        part="snippet",
        id=playlist_id,
    ).execute()

    if not current.get("items"):
        log(f"  Playlist {playlist_id} not found, skipping rename", "WARN")
        return

    snippet = current["items"][0]["snippet"]
    snippet["title"] = new_title  # Only change the title

    rate_limit()
    track_quota("update")
    youtube.playlists().update(
        part="snippet",
        body={
            "id": playlist_id,
            "snippet": snippet,
        },
    ).execute()
    log(f"  Renamed to \"{new_title}\"", "OK")


def execute_merge_playlists(youtube, action):
    """Merge videos from source playlists into target playlist."""
    keep_id = action["keep_playlist"]["id"]

    # Get existing video IDs in target to avoid duplicates
    existing = set()
    items = fetch_playlist_items(youtube, keep_id, action["keep_playlist"]["title"])
    for item in items:
        existing.add(item["video_id"])

    for source in action["merge_from"]:
        source_items = fetch_playlist_items(youtube, source["id"], source["title"])
        added = 0

        for item in source_items:
            if item["video_id"] not in existing:
                rate_limit()
                track_quota("insert")
                try:
                    youtube.playlistItems().insert(
                        part="snippet",
                        body={
                            "snippet": {
                                "playlistId": keep_id,
                                "resourceId": {
                                    "kind": "youtube#video",
                                    "videoId": item["video_id"],
                                },
                            }
                        },
                    ).execute()
                    existing.add(item["video_id"])
                    added += 1
                except HttpError as e:
                    if "videoNotFound" in str(e):
                        log(f"  Video {item['video_id']} not found (deleted?), skipping", "WARN")
                    else:
                        raise

        log(f"  Merged {added} videos from \"{source['title']}\"", "OK")

        # Delete source playlist after merge
        rate_limit()
        track_quota("delete")
        youtube.playlists().delete(id=source["id"]).execute()
        log(f"  Deleted source playlist \"{source['title']}\"", "OK")


def execute_delete_playlist(youtube, playlist_id):
    """Delete a playlist."""
    rate_limit()
    track_quota("delete")
    youtube.playlists().delete(id=playlist_id).execute()
    log(f"  Deleted playlist {playlist_id}", "OK")


# ─── Status ──────────────────────────────────────────────────────────────────

def show_status():
    """Show current state of the organizer."""
    print("\n" + "=" * 70)
    print("  YOUTUBE ORGANIZER STATUS")
    print("=" * 70)

    # Auth status
    if TOKEN_FILE.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
            if creds.valid:
                print("\n  Auth:     ✓ Authenticated (token valid)")
            elif creds.expired:
                print("\n  Auth:     ⚠ Token expired (will auto-refresh)")
            else:
                print("\n  Auth:     ✗ Token invalid (re-run auth)")
        except Exception:
            print("\n  Auth:     ✗ Token corrupted (re-run auth)")
    else:
        print("\n  Auth:     ✗ Not authenticated (run: python yt_organizer.py auth)")

    # Export status
    latest_export = EXPORT_DIR / "latest_export.json"
    if latest_export.exists():
        with open(latest_export, encoding="utf-8") as f:
            data = json.load(f)
        print(f"  Export:   ✓ {data['total_playlists']} playlists, {data['total_videos']} videos")
        print(f"            Exported at: {data['exported_at']}")
    else:
        print("  Export:   ✗ No export (run: python yt_organizer.py export)")

    # Analysis status
    latest_analysis = DATA_DIR / "latest_analysis.json"
    if latest_analysis.exists():
        with open(latest_analysis, encoding="utf-8") as f:
            analysis = json.load(f)
        s = analysis["summary"]
        print(f"  Analysis: ✓ {s['duplicate_entries']} duplicates found ({s['duplicate_percentage']}%)")
        print(f"            Generated at: {analysis['generated_at']}")
    else:
        print("  Analysis: ✗ No analysis (run: python yt_organizer.py analyze)")

    # Proposal status
    latest_proposal = PLANS_DIR / "latest_proposal.json"
    if latest_proposal.exists():
        with open(latest_proposal, encoding="utf-8") as f:
            proposal = json.load(f)
        total = len(proposal["actions"])
        approved = sum(1 for a in proposal["actions"] if a.get("approved") is True)
        rejected = sum(1 for a in proposal["actions"] if a.get("approved") is False)
        pending = sum(1 for a in proposal["actions"] if a.get("approved") is None)
        print(f"  Proposal: ✓ {total} actions ({approved} approved, {rejected} rejected, {pending} pending)")
        print(f"            Generated at: {proposal['generated_at']}")
    else:
        print("  Proposal: ✗ No proposal (run: python yt_organizer.py propose)")

    print(f"\n{'=' * 70}\n")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)

    command = sys.argv[1].lower()

    if command == "auth":
        print("\n  MASTER CONTROL — YouTube Authentication")
        print("  " + "─" * 50)
        youtube = authenticate()
        # Verify by fetching channel info
        rate_limit()
        response = youtube.channels().list(part="snippet", mine=True).execute()
        if response.get("items"):
            channel = response["items"][0]["snippet"]
            log(f"Authenticated as: {channel['title']}", "OK")
        else:
            log("Authenticated but could not fetch channel info", "WARN")

    elif command == "export":
        print("\n  MASTER CONTROL — YouTube Library Export")
        print("  " + "─" * 50)
        youtube = get_service()
        data = export_all(youtube)
        log(f"Exported {data['total_playlists']} playlists with {data['total_videos']} total videos", "OK")

    elif command == "analyze":
        print("\n  MASTER CONTROL — YouTube Library Analysis")
        print("  " + "─" * 50)
        data = load_latest_export()
        analysis = analyze_export(data)
        print_analysis(analysis)

    elif command == "propose":
        print("\n  MASTER CONTROL — Reorganization Proposal")
        print("  " + "─" * 50)
        data = load_latest_export()

        # Load or generate analysis
        latest_analysis = DATA_DIR / "latest_analysis.json"
        if latest_analysis.exists():
            with open(latest_analysis, encoding="utf-8") as f:
                analysis = json.load(f)
        else:
            log("No analysis found, generating...", "STEP")
            analysis = analyze_export(data)

        proposal = generate_proposal(analysis, data)
        print_proposal(proposal)

    elif command == "execute":
        print("\n  MASTER CONTROL — Executing Reorganization")
        print("  " + "─" * 50)
        youtube = get_service()
        execute_proposal(youtube)

    elif command == "status":
        show_status()

    else:
        print(f"  Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
