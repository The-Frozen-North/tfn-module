"""Reads the module source for the tests.

scan() loads every JSON resource once, in parallel, and runs the per-file
checks from checks.py on it. Tests then only look at the collected results.
"""
import json
import os
import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
NSS = SRC / "nss"
BASE_NSS = ROOT / "nwn-base-scripts"
BASELINES = Path(__file__).parent / "baselines"
GOLDEN = Path(__file__).parent / "golden"

JSON_KINDS = ("are", "dlg", "fac", "gic", "git", "ifo", "itp", "jrl",
              "utc", "utd", "ute", "uti", "utm", "utp", "utt", "utw")

# Script name prefixes that came from somewhere else. See docs/vendored-code.md.
VENDORED = re.compile(r"^((nw|x0|x1|x2|x3|70|nwnx|rw|j|util|gs)_|nwnx$)")


def files(kind):
    ext = ".nss" if kind == "nss" else f".{kind}.json"
    return sorted(p for p in (SRC / kind).iterdir() if p.name.endswith(ext))


def resref(path):
    return Path(path).name.split(".")[0]


def names(kind):
    return {resref(p).lower() for p in files(kind)}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def val(obj, key, default=None):
    field = obj.get(key)
    return field.get("value", default) if isinstance(field, dict) else default


def variables(obj):
    """[(name, value)] from an object's variable table, in file order."""
    return [(val(v, "Name", ""), val(v, "Value")) for v in val(obj, "VarTable", []) or []]


def walk(obj, where=""):
    """Yield (where, dict) for every struct in a resource, outermost first."""
    if isinstance(obj, dict):
        if "__struct_id" in obj or "__data_type" in obj:
            yield where, obj
        for key, child in obj.items():
            if isinstance(child, dict) and child.get("type") in ("list", "struct"):
                value = child["value"]
                if isinstance(value, list):
                    for i, item in enumerate(value):
                        yield from walk(item, f"{where}/{key}[{i}]")
                else:
                    yield from walk({"__struct_id": 0, **value}, f"{where}/{key}")


def journal():
    """{tag: {"name", "stages": {id: {"end", "text"}}}}"""
    out = {}
    for cat in val(load(SRC / "jrl" / "module.jrl.json"), "Categories"):
        out[val(cat, "Tag")] = {
            "name": (val(cat, "Name") or {}).get("0", ""),
            "stages": {val(e, "ID"): {"end": val(e, "End"), "text": (val(e, "Text") or {}).get("0", "")}
                       for e in val(cat, "EntryList")},
        }
    return out


def context():
    """Every name a reference may point at: the repo's own, plus what the base game ships."""
    base = json.loads((Path(__file__).parent / "base_resources.json").read_text(encoding="utf-8"))
    return {
        "scripts": names("nss") | {p.stem.lower() for p in BASE_NSS.glob("*.nss")} | set(base["script"]),
        **{k: names(k) | set(base[k]) for k in ("dlg", "uti", "utc", "ute")},
        "are": names("are"),
        "journal": {tag: set(q["stages"]) for tag, q in journal().items()},
    }


_ctx = None


def _init(ctx):
    global _ctx
    _ctx = ctx


def _work(path):
    import checks
    data = load(path)
    kind = Path(path).parent.name
    return Path(path).name, checks.run(kind, resref(path), data, _ctx), checks.facts(kind, resref(path), data)


def scan():
    """({(check, file name): [problems]}, {file name: facts})"""
    paths = [str(p) for k in JSON_KINDS for p in files(k)]
    paths.sort(key=lambda p: -os.path.getsize(p))  # big files first, so no worker ends on a 17 MB one
    problems, facts = {}, {}
    workers = min(6, max(1, (os.cpu_count() or 2) - 1))
    with ProcessPoolExecutor(workers, initializer=_init, initargs=(context(),)) as pool:
        for name, found, fact in pool.map(_work, paths, chunksize=8):
            for check, items in found.items():
                problems[check, name] = items
            facts[name] = fact
    return problems, facts


def strip_comments(text):
    """Blank out NWScript comments, keeping strings and line numbers."""
    pattern = r'"(?:\\.|[^"\\\n])*"|//[^\n]*|/\*.*?\*/'
    return re.sub(pattern, lambda m: m[0] if m[0][0] == '"' else re.sub(r"[^\n]", " ", m[0]), text, flags=re.S)


def script(path):
    return strip_comments(Path(path).read_text(encoding="cp1252", errors="replace"))
