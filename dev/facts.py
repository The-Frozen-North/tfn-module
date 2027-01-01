"""Writes roleweaver/places.json, which says what areas border each other, for the NPCs who talk with AI.

    python dev/facts.py

Run it after adding, renaming or reconnecting an area. tests/test_roleweaver.py fails until you do. Only the open air is
in there. Caves, cellars and hideouts would give away quests, and so would the areas under hidden_places in facts.json.
See docs/systems/roleweaver.md.
"""
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def value(row, name):
    return (row.get(name) or {}).get("value")


def places():
    hidden = set(json.loads((ROOT / "roleweaver/facts.json").read_text(encoding="utf-8"))["hidden_places"])
    names, tags, doors = {}, {}, {}
    for path in sorted((ROOT / "src/are").glob("*.are.json")):
        area = json.loads(path.read_text(encoding="utf-8"))
        name = (value(area, "Name") or {}).get("0", "")
        inside = (value(area, "Flags") or 0) & 1
        placed = ROOT / "src/git" / path.name.replace(".are.", ".git.")
        if not name or name.startswith(("_", "z_", "On a ")) or not placed.exists():
            continue
        git = json.loads(placed.read_text(encoding="utf-8"))
        if not inside and name not in hidden:
            names[path.name] = name
        doors[path.name] = [value(o, "LinkedTo") for kind in ("Door List", "TriggerList") for o in value(git, kind) or []]
        for kind in ("Door List", "TriggerList", "WaypointList"):
            for o in value(git, kind) or []:
                if value(o, "Tag"):
                    tags.setdefault(value(o, "Tag"), set()).add(path.name)
    out = defaultdict(set)
    for area, links in doors.items():
        for link in links:
            # A tag used in several areas could lead to any of them.
            for other in tags.get(link, ()) if len(tags.get(link, ())) == 1 else ():
                if other != area and area in names and other in names and names[other] != names[area]:
                    out[names[area]].add(names[other])
                    out[names[other]].add(names[area])
    return {name: sorted(out[name]) for name in sorted(set(names.values()))}


def text():
    return json.dumps(places(), indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    (ROOT / "roleweaver/places.json").write_text(text(), encoding="utf-8", newline="\n")
    print("Wrote roleweaver/places.json")
