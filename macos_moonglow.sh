#!/bin/bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")" && pwd)
TOOL_DIR="$ROOT/.tools/moonglow"
APP="$TOOL_DIR/Moonglow Toolset.app"
API_URL="https://api.github.com/repos/jadzziaa/moonglow-toolset/releases/latest"

if [ "${1:-}" = "update" ] || [ ! -d "$APP" ]; then
    echo "Downloading the latest Moonglow Toolset..."
    if ! command -v curl >/dev/null 2>&1; then
        echo "curl is required to download the Moonglow Toolset." >&2
        exit 1
    fi
    release=$(curl -fsSL -H 'User-Agent: tfn-module' "$API_URL")
    url=$(printf '%s\n' "$release" |
        sed -n 's/.*"browser_download_url": *"\([^"]*-macos\.dmg\)".*/\1/p' |
        head -n 1)
    if [ -z "$url" ]; then
        echo "The latest Moonglow release has no macOS disk image." >&2
        exit 1
    fi
    mkdir -p "$TOOL_DIR"
    dmg="$TOOL_DIR/Moonglow.dmg"
    mount=$(mktemp -d "${TMPDIR:-/tmp}/moonglow.XXXXXX")
    stage="$TOOL_DIR/Moonglow Toolset.app.new"
    mounted=0
    cleanup() {
        if [ "$mounted" = 1 ]; then
            hdiutil detach "$mount" >/dev/null 2>&1 || true
            mounted=0
        fi
        rm -rf "$mount" "$stage" "$dmg"
    }
    trap cleanup EXIT
    curl -fL "$url" -o "$dmg"
    hdiutil attach -nobrowse -readonly -mountpoint "$mount" "$dmg" >/dev/null
    mounted=1
    rm -rf "$stage"
    ditto "$mount/Moonglow Toolset.app" "$stage"
    rm -rf "$APP"
    mv "$stage" "$APP"
    cleanup
    trap - EXIT
fi

open -n "$APP" --args --user-dir "$ROOT" "$ROOT"
