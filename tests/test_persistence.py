"""Saved names are frozen. This fails when code saves under a name that's new, renamed or gone."""
import re

import tfn

DOC = tfn.ROOT / "docs" / "persistence.md"
CALLS = {
    "character": r"\bSQLocalsPlayer_(?:Set|Get|Delete)\w+\s*\(\s*[^,;]+?,\s*([^,;]+?)\s*[,)]",
    "database": r"\b(?:(?:Set|Get|Delete|Store|Retrieve)Campaign\w+|SqlPrepareQueryCampaign)\s*\(\s*([^;]+?),",
    "cd key": r"\b(?:Set|Get)(?:Cached)?Cdkey\w+\s*\(\s*[^,;]+,\s*([^,;]+?,\s*[^,;]+?)\s*[,)]",
    "statistic": r"\b(?:Increment|Set)PlayerStatistic\w*\s*\(\s*[^,;]+?,\s*([^,;]+?)\s*[,)]",
}
WRAPPERS = {"inc_sql", "inc_sqlite_time", "inc_cdkeyvars"}


def saved_names():
    out = {kind: set() for kind in CALLS}
    for p in tfn.files("nss"):
        if p.stem in WRAPPERS:
            continue
        text = tfn.script(p)
        for kind, pattern in CALLS.items():
            for name in re.findall(pattern, text):
                if '"' in name:
                    out[kind].add(re.sub(r"\s+", " ", name))
    return {kind: sorted(names) for kind, names in out.items()}


def test_saved_names_have_not_changed(golden):
    golden("saved_names", saved_names())


def test_saved_names_are_documented():
    doc = DOC.read_text(encoding="utf-8")
    names = saved_names()
    missing = [f"{kind}: {name}" for kind in ("character", "database", "cd key") for name in names[kind]
               if not all(part in doc for part in re.findall(r'"([^"]+)"', name))]
    assert not missing, f"add these to {DOC.name}: {missing}"
