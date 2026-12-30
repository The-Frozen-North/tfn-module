#!/bin/bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")" && pwd)
TOOL_DIR="$ROOT/.tools/moonglow"
APP="$TOOL_DIR/Moonglow.AppImage"
API_URL="https://api.github.com/repos/jadzziaa/moonglow-toolset/releases/latest"

if [ "${1:-}" = "update" ] || [ ! -x "$APP" ]; then
    echo "Downloading the latest Moonglow Toolset..."
    if ! command -v curl >/dev/null 2>&1; then
        echo "curl is required to download the Moonglow Toolset." >&2
        exit 1
    fi
    release=$(curl -fsSL -H 'User-Agent: tfn-module' "$API_URL")
    url=$(printf '%s\n' "$release" |
        sed -n 's/.*"browser_download_url": *"\([^"]*-x86_64\.AppImage\)".*/\1/p' |
        head -n 1)
    if [ -z "$url" ]; then
        echo "The latest Moonglow release has no Linux x86_64 AppImage." >&2
        exit 1
    fi
    mkdir -p "$TOOL_DIR"
    part="$APP.part"
    trap 'rm -f "$part"' EXIT
    curl -fL "$url" -o "$part"
    chmod +x "$part"
    mv "$part" "$APP"
    trap - EXIT
fi

exec "$APP" --user-dir "$ROOT" "$ROOT"
