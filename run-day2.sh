#!/bin/bash
set -e
# YouTube Organizer — Day 2 Cleanup
# Deletes 19 remaining empty playlists + 3 renames
# Run after midnight PST when YouTube quota resets
echo ""
echo "  MASTER CONTROL — Day 2 YouTube Cleanup"
echo "  ──────────────────────────────────────────"
echo "  22 remaining actions (1,100 quota units)"
echo ""
cd "$(dirname "$0")"
python3 yt_organizer.py execute
echo ""
echo "  Run 'python3 yt_organizer.py status' to verify"
