#!/bin/bash
# YouTube Organizer — Linux Run Script
# Usage: ./run-source-linux.sh [command]
# Commands: auth, export, analyze, propose, execute, status
# If no command given, shows status.

set -e
cd "$(dirname "$0")"

# ── Environment check ──────────────────────────────────────────────────────────
if [ -z "$YOUTUBE_CLIENT_ID" ] || [ -z "$YOUTUBE_CLIENT_SECRET" ]; then
  echo ""
  echo "  ERROR: YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET must be set."
  echo ""
  echo "  Export them first:"
  echo "    export YOUTUBE_CLIENT_ID=\"your-client-id.apps.googleusercontent.com\""
  echo "    export YOUTUBE_CLIENT_SECRET=\"your-client-secret\""
  echo ""
  exit 1
fi

# ── Virtualenv (auto-create if missing) ──────────────────────────────────────
if [ ! -d ".venv" ] && [ ! -d "venv" ]; then
  echo "  Creating virtual environment..."
  python3 -m venv .venv
  source .venv/bin/activate
  echo "  Installing dependencies..."
  pip install --upgrade pip -q
  pip install -r requirements.txt -q
  echo "  Setup complete."
elif [ -d ".venv" ]; then
  source .venv/bin/activate
elif [ -d "venv" ]; then
  source venv/bin/activate
fi

# ── Run ────────────────────────────────────────────────────────────────────────
CMD="${1:-status}"
echo ""
echo "  YouTube Organizer — ${CMD}"
echo "  ──────────────────────────────────────────"
echo ""
python3 yt_organizer.py "$CMD"
echo ""
