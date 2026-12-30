#!/bin/bash
# Downloads the latest macOS release of the Moonglow Toolset into the folder given.
# The control panel runs this the first time you open Moonglow, and to update it.
set -euo pipefail

TOOL_DIR="$1"
APP="$TOOL_DIR/Moonglow Toolset.app"
API_URL="https://api.github.com/repos/jadzziaa/moonglow-toolset/releases/latest"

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
