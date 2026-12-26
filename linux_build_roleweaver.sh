#!/usr/bin/env bash
set -eu
root="$(cd -- "$(dirname -- "$0")" && pwd)"
python="${RW_PYTHON:-python3}"
if ! command -v "$python" >/dev/null 2>&1; then
    echo "Install Python 3.12 or newer, or set RW_PYTHON to its executable." >&2
    exit 127
fi
exec "$python" -B -u "$root/integrations/roleweaver/automate.py" "$@"
