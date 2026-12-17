#!/usr/bin/env bash
set -euo pipefail
SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "[1/3] Python dependencies (Pillow)..."
if command -v python3 >/dev/null 2>&1; then
  python3 -m pip install --disable-pip-version-check -q -r "$SKILL_DIR/requirements.txt"
else
  echo "python3 not found; install Python 3.9+ first." >&2
  exit 1
fi

echo "[2/3] Optional CLI tools check (yt-dlp / douyin-fetch / lark-cli)..."
for tool in yt-dlp douyin-fetch lark-cli; do
  if command -v "$tool" >/dev/null 2>&1; then
    echo "  ok: $tool -> $(command -v "$tool")"
  else
    echo "  optional missing: $tool (see plugins/README.md for fallback)"
  fi
done
if ! command -v yt-dlp >/dev/null 2>&1; then
  echo "  tip: python3 -m pip install yt-dlp"
fi

echo "[3/3] Environment self-check..."
python3 "$SKILL_DIR/scripts/check_env.py"
