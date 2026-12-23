"""Settings from .env at the repo root. Real environment variables win over the file."""
import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def read(path=ENV_FILE):
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                out[key.strip()] = value.strip().strip('"')
    return out


def get(key, default=None):
    return os.environ.get(key) or read().get(key) or default


def require(key):
    value = get(key)
    if not value:
        raise SystemExit(f"{key} is not set. Copy .env.sample to .env and fill it in.")
    return value
