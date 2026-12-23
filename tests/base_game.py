"""Lists what the base game ships, so checks can tell "missing" from "comes with the game".

    python tests/base_game.py

reads the install at NWN_ROOT (see .env.sample) and rewrites
tests/base_resources.json. The list holds names only and is committed, so CI
doesn't need the game.
"""
import json
import os
import struct
from pathlib import Path

OUT = Path(__file__).parent / "base_resources.json"
TYPES = {2009: "nss", 2010: "ncs", 2025: "uti", 2027: "utc", 2029: "dlg", 2040: "ute", 2044: "utp", 2051: "utm"}


def key_entries(path):
    """(resref, type id) for every entry in a KEY V1 file."""
    data = Path(path).read_bytes()
    if data[:8] != b"KEY V1  ":
        raise ValueError(f"{path} is not a KEY V1 file")
    count, offset = struct.unpack_from("<I", data, 12)[0], struct.unpack_from("<I", data, 20)[0]
    for i in range(count):
        name, kind = struct.unpack_from("<16sH", data, offset + i * 22)
        yield name.rstrip(b"\0").decode("latin-1").lower(), kind


def collect(root):
    found = {k: set() for k in ("script", "uti", "utc", "dlg", "ute", "utp", "utm")}
    for key in sorted((Path(root) / "data").glob("*.key")):
        for name, kind in key_entries(key):
            ext = TYPES.get(kind)
            if ext:
                found["script" if ext in ("nss", "ncs") else ext].add(name)
    for p in (Path(root) / "ovr").iterdir():
        ext = p.suffix[1:].lower()
        if ext in ("nss", "ncs"):
            found["script"].add(p.stem.lower())
        elif ext in found:
            found[ext].add(p.stem.lower())
    return {k: sorted(v) for k, v in found.items()}


if __name__ == "__main__":
    import env
    res = collect(env.require("NWN_ROOT"))
    OUT.write_text(json.dumps(res, indent=0) + "\n", encoding="utf-8", newline="\n")
    print({k: len(v) for k, v in res.items()}, "->", os.path.relpath(OUT))
