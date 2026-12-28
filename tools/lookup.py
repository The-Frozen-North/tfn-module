"""Answers the questions you ask most often about this module, without opening huge files.

Run it from the repo root:

    python tools/lookup.py dlg ferryman              # a conversation as a readable tree
    python tools/lookup.py var heartbeat_script      # where a local variable is set and read
    python tools/lookup.py script dlg_ferry_init     # where a script is used, and whether it exists
    python tools/lookup.py func AdvanceQuest         # where a function is defined and called
    python tools/lookup.py includes inc_gold         # what an include pulls in, and who includes it
    python tools/lookup.py quest q_mirror            # journal stages and every object that uses the quest
    python tools/lookup.py res thug                  # blueprints and placed objects by resref or tag
    python tools/lookup.py text "ferry"              # text players see, in dialogue and names
    python tools/lookup.py area core                 # one area: name, variables, scripts, what's placed
    python tools/lookup.py item weapon1              # an item blueprint, with its properties decoded
    python tools/lookup.py 2da spells 537            # a row of a rules table (override/ first, then the game)
    python tools/lookup.py tlk 6099                  # a line of the game's dialog.tlk

`2da` and `tlk` need the game for anything not in override/. Set NWN_ROOT in
.env (see .env.sample). Everything else reads src/ only.

Output is plain text, meant to be read by a person or an AI session. Nothing
here writes to any file.
"""
import argparse
import json
import os
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
NSS = SRC / "nss"
BASE_NSS = ROOT / "nwn-base-scripts"
OVERRIDE = ROOT / "override"
BASE_LIST = ROOT / "tests" / "base_resources.json"

JSON_KINDS = ("are", "dlg", "fac", "gic", "git", "ifo", "itp", "jrl",
              "utc", "utd", "ute", "uti", "utm", "utp", "utt", "utw")
# The order git files keep placed objects in, and what each list holds.
GIT_LISTS = {"Creature List": "creature", "Placeable List": "placeable", "Door List": "door",
             "Encounter List": "encounter", "TriggerList": "trigger", "WaypointList": "waypoint",
             "StoreList": "store", "SoundList": "sound", "List": "item"}
VAR_TYPES = {1: "int", 2: "float", 3: "string", 4: "object", 5: "location"}


# ---------------------------------------------------------------- reading src

def read_text(path):
    # Some old scripts have bytes that aren't UTF-8. Latin-1 never fails.
    with open(path, encoding="latin-1", newline="") as f:
        return f.read()


def json_files(kinds=JSON_KINDS):
    for kind in kinds:
        folder = SRC / kind
        if folder.is_dir():
            for p in sorted(folder.iterdir()):
                if p.name.endswith(f".{kind}.json"):
                    yield p


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def val(obj, key, default=None):
    field = obj.get(key) if isinstance(obj, dict) else None
    return field.get("value", default) if isinstance(field, dict) else default


def loc(obj, key):
    """English text of a cexolocstring, or [tlk N] when it only points into dialog.tlk."""
    field = obj.get(key) if isinstance(obj, dict) else None
    if not isinstance(field, dict):
        return ""
    value = field.get("value") or {}
    if isinstance(value, dict) and value.get("0"):
        return value["0"]
    if "id" in field:
        return f"[tlk {field['id']}]"
    return ""


def resref_of(path):
    return Path(path).name.split(".")[0]


def rel(path):
    return Path(path).relative_to(ROOT).as_posix()


def short(text, width):
    text = " ".join(str(text).split())
    return text if width <= 0 or len(text) <= width else text[: width - 3] + "..."


def describe(struct_):
    """A short label for a placed object or blueprint: tag and resref."""
    tag = val(struct_, "Tag", "")
    res = val(struct_, "TemplateResRef", "") or val(struct_, "ResRef", "")
    name = loc(struct_, "LocName") or loc(struct_, "FirstName") or loc(struct_, "LocalizedName")
    bits = []
    if res:
        bits.append(f"resref {res}")
    if tag and tag != res:
        bits.append(f"tag {tag}")
    if name:
        bits.append(f'"{short(name, 40)}"')
    return ", ".join(bits) or "(no tag)"


def owners(data):
    """Yield (label, struct) for the file itself and, in git files, each placed object."""
    yield "", data
    for key, kind in GIT_LISTS.items():
        for i, obj in enumerate(val(data, key, []) or []):
            yield f"{kind} #{i} ({describe(obj)})", obj


def variables(obj):
    for v in val(obj, "VarTable", []) or []:
        yield val(v, "Name", ""), val(v, "Type", 0), val(v, "Value")


def strip_comments(text):
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.S)


def nss_files():
    return sorted(NSS.glob("*.nss"))


def grep_nss(pattern, files=None):
    """Yield (path, line number, line) for every match of a compiled regex."""
    for p in files or nss_files():
        text = read_text(p)
        if not pattern.search(text):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if pattern.search(line):
                yield p, n, line.strip()


def base_scripts():
    try:
        return set(json.loads(BASE_LIST.read_text(encoding="utf-8")).get("script", []))
    except (OSError, ValueError):
        return set()


def print_hits(hits, limit, indent="  "):
    hits = list(hits)
    for p, n, line in hits[:limit]:
        print(f"{indent}{rel(p)}:{n}: {short(line, 140)}")
    if len(hits) > limit:
        print(f"{indent}... {len(hits) - limit} more. Use --limit to see them.")
    return len(hits)


# ---------------------------------------------------------------- dlg

def cmd_dlg(args):
    path = SRC / "dlg" / f"{args.name}.dlg.json"
    if not path.exists():
        sys.exit(f"No conversation {args.name}. Try: python tools/lookup.py res {args.name}")
    data = load(path)
    entries = val(data, "EntryList", [])
    replies = val(data, "ReplyList", [])
    width = 0 if args.full else 110

    def params(struct_, key):
        ps = [f"{val(p, 'Key', '')}={val(p, 'Value', '')}" for p in val(struct_, key, []) or []]
        return f"({', '.join(ps)})" if ps else ""

    def cond(link):
        script = val(link, "Active", "")
        return f"if {script}{params(link, 'ConditionParams')} " if script else ""

    def line(kind, i, node):
        text = loc(node, "Text") or ("(empty: Continue / End)" if kind == "R" else "(empty)")
        out = f"{kind}{i} {'NPC' if kind == 'E' else 'PC '}: {short(text, width)}"
        script = val(node, "Script", "")
        if script:
            out += f"   [does {script}{params(node, 'ActionParams')}]"
        if val(node, "Quest", ""):
            out += f"   [journal {val(node, 'Quest')} {val(node, 'QuestEntry')}]"
        return out

    print(f"{rel(path)}: {len(entries)} NPC lines (E), {len(replies)} player lines (R)")
    for key in ("EndConversation", "EndConverAbort"):
        if val(data, key):
            print(f"  {key}: {val(data, key)}")
    print("  NPC lines: the first link whose condition passes is used. Player lines: every link that passes is shown.")
    print()

    seen = set()

    def walk(kind, i, depth, prefix):
        node = (entries if kind == "E" else replies)[i]
        label = f"{kind}{i}"
        if label in seen:
            print(f"{prefix}-> {label} (shown above)")
            return
        seen.add(label)
        print(prefix + line(kind, i, node))
        if depth >= args.depth:
            more = val(node, "RepliesList" if kind == "E" else "EntriesList", [])
            if more:
                print(f"{prefix}   ... {len(more)} links below. Use --depth or --start {label}")
            return
        child_kind = "R" if kind == "E" else "E"
        for link in val(node, "RepliesList" if kind == "E" else "EntriesList", []) or []:
            j = val(link, "Index")
            c = cond(link)
            if c:
                print(f"{prefix}   {c.strip()}:")
            walk(child_kind, j, depth + 1, prefix + "   ")

    if args.start:
        m = re.fullmatch(r"([ERer])(\d+)", args.start)
        if not m:
            sys.exit("--start takes a node like E12 or R3")
        walk(m.group(1).upper(), int(m.group(2)), 0, "")
        return
    for n, start in enumerate(val(data, "StartingList", []) or []):
        c = cond(start)
        print(f"START {n} {c.strip() if c else '(always)'}:")
        walk("E", val(start, "Index"), 0, "   ")
    unseen = [f"E{i}" for i in range(len(entries)) if f"E{i}" not in seen]
    if unseen and args.depth >= 99:
        print(f"\nNever reached from a start: {', '.join(unseen)}")


# ---------------------------------------------------------------- var

def cmd_var(args):
    name = args.name
    needle = json.dumps(name)
    print(f'Variable "{name}" (names are exact: case and spaces count)\n')
    print("Set in data files:")
    found = 0
    params = []
    for p in json_files():
        raw = read_text(p)
        if needle not in raw:
            continue
        data = json.loads(raw)
        for label, obj in owners(data):
            for vname, vtype, value in variables(obj):
                if vname == name:
                    found += 1
                    where = f" on {label}" if label else ""
                    print(f"  {rel(p)}{where}: {VAR_TYPES.get(vtype, vtype)} = {json.dumps(value)}")
        if p.parent.name == "dlg":
            for kind, key in (("E", "EntryList"), ("R", "ReplyList")):
                for i, node in enumerate(val(data, key, []) or []):
                    for lk in ("RepliesList", "EntriesList"):
                        for link in val(node, lk, []) or []:
                            for prm in val(link, "ConditionParams", []) or []:
                                if val(prm, "Key") == name or val(prm, "Value") == name:
                                    params.append(f"{rel(p)} link under {kind}{i}: {val(link, 'Active')} {val(prm, 'Key')}={val(prm, 'Value')}")
                    for prm in val(node, "ActionParams", []) or []:
                        if val(prm, "Key") == name or val(prm, "Value") == name:
                            params.append(f"{rel(p)} {kind}{i}: {val(node, 'Script')} {val(prm, 'Key')}={val(prm, 'Value')}")
    if not found:
        print("  nowhere")
    if params:
        print("\nPassed as a dialogue script parameter:")
        for s in params[: args.limit]:
            print("  " + s)
    print("\nNamed in scripts (as a string):")
    pattern = re.compile(re.escape(needle))
    n = print_hits(grep_nss(pattern), args.limit)
    consts = re.compile(r"const\s+string\s+(\w+)\s*=\s*" + re.escape(needle))
    names = sorted({m.group(1) for p in nss_files() for m in consts.finditer(read_text(p))})
    if names:
        print(f"\n  Held in constant(s) {', '.join(names)}. Search those too: python tools/lookup.py func {names[0]}")
    if not n:
        print("  nowhere")
    if not n and not names:
        print("\nNo script reads it by this exact name. If it's on an object, it probably does nothing.")
        loose = re.compile(re.escape(name.strip()), re.I)
        near = sorted({m.group(0) for p in nss_files() for m in re.finditer(r'"([^"\n]*)"', read_text(p))
                       if loose.search(m.group(0)) and m.group(0) != needle})
        if near:
            print("Similar strings in scripts: " + ", ".join(near[:15]))


# ---------------------------------------------------------------- script

def cmd_script(args):
    name = args.name.lower()
    print(f"Script {name}\n")
    own = NSS / f"{name}.nss"
    base = BASE_NSS / f"{name}.nss"
    if own.exists():
        print(f"  Source: {rel(own)}" + ("  (replaces the base game's script of the same name)" if base.exists() or name in base_scripts() else ""))
    elif base.exists():
        print(f"  Not in src/nss. The base game's copy is used: {rel(base)}")
    elif name in base_scripts():
        print("  Not in src/nss. The base game has it compiled, but its source isn't in nwn-base-scripts/.")
    else:
        print("  Doesn't exist in src/nss or the base game. Anything that runs it does nothing.")
    if own.exists():
        text = read_text(own)
        code = strip_comments(text)
        kind = "condition, int StartingConditional()" if re.search(r"int\s+StartingConditional\s*\(", code) else (
            "action or event script, void main()" if re.search(r"void\s+main\s*\(", code) else "include (no main)")
        print(f"  Kind: {kind}")
        incs = re.findall(r'#include\s+"([^"]+)"', code)
        if incs:
            print(f"  Includes: {', '.join(incs)}")
        if "StartingConditional" in text or "dlg" in name:
            keys = sorted(set(re.findall(r'GetScriptParam\s*\(\s*"([^"]+)"', text)))
            if keys:
                print(f"  Dialogue parameters it reads: {', '.join(keys)}")
    print("\nUsed by data files:")
    needle = json.dumps(name)
    found = 0
    for p in json_files():
        raw = read_text(p)
        if needle not in raw.lower():
            continue
        data = json.loads(raw)
        for where, field in _fields_equal(data, name):
            found += 1
            if found <= args.limit:
                print(f"  {rel(p)}: {where}")
    if found > args.limit:
        print(f"  ... {found - args.limit} more")
    if not found:
        print("  none")
    print("\nNamed in other scripts:")
    pattern = re.compile(r'"' + re.escape(name) + r'"', re.I)
    if not print_hits((h for h in grep_nss(pattern) if h[0] != own), args.limit):
        print("  none")
    if own.exists() and not re.search(r"(void\s+main|int\s+StartingConditional)\s*\(", strip_comments(read_text(own))):
        print(f"\nIt's an include. See: python tools/lookup.py includes {name}")


def _fields_equal(obj, name, where=""):
    """Yield (path, value) for every field whose value equals name, ignoring case."""
    if isinstance(obj, dict):
        if obj.get("type") in ("resref", "cexostring") and isinstance(obj.get("value"), str):
            if obj["value"].lower() == name:
                yield where, obj["value"]
            return
        for k, v in obj.items():
            if k.startswith("__"):
                continue
            label = k
            if isinstance(v, dict) and v.get("type") == "list":
                for i, item in enumerate(v.get("value") or []):
                    yield from _fields_equal(item, name, f"{where}/{k}[{i}]")
            elif isinstance(v, dict) and v.get("type") == "struct":
                yield from _fields_equal(v.get("value") or {}, name, f"{where}/{label}")
            elif isinstance(v, dict):
                yield from _fields_equal(v, name, f"{where}/{label}" if where or label else label)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _fields_equal(item, name, f"{where}[{i}]")


# ---------------------------------------------------------------- func

def cmd_func(args):
    name = args.name
    define = re.compile(r"^\s*(?:const\s+)?(?:int|float|string|object|void|effect|location|vector|json|itemproperty|talent|event|sqlquery|cassowary|struct\s+\w+)\s+" + re.escape(name) + r"\s*(\(|=)", re.M)
    print(f"{name}\n\nDefined or declared:")
    hits = list(grep_nss(define)) + list(grep_nss(define, sorted(BASE_NSS.glob("nwscript.nss"))))
    if not print_hits(hits, args.limit):
        print("  not found. Check the spelling, or it may be an engine function in nwn-base-scripts/nwscript.nss")
    print("\nUsed:")
    use = re.compile(r"\b" + re.escape(name) + r"\b")
    uses = [h for h in grep_nss(use) if not define.search(h[2])]
    if not print_hits(uses, args.limit):
        print("  nowhere in src/nss")


# ---------------------------------------------------------------- includes

def cmd_includes(args):
    name = args.name.lower()
    path = NSS / f"{name}.nss"
    if not path.exists() and (BASE_NSS / f"{name}.nss").exists():
        path = BASE_NSS / f"{name}.nss"
    if not path.exists():
        sys.exit(f"No script {name}")
    pattern = re.compile(r'^\s*#include\s+"([^"]+)"', re.M)
    graph = {}
    for p in list(nss_files()):
        graph[p.stem.lower()] = [m.lower() for m in pattern.findall(read_text(p))]

    def deps(n, seen):
        for d in graph.get(n, []):
            if d not in seen:
                seen.add(d)
                deps(d, seen)
        return seen

    direct = graph.get(name, [])
    everything = deps(name, set())
    print(f"{name} includes directly: {', '.join(direct) or 'nothing'}")
    print(f"It pulls in {len(everything)} files in all.")
    if args.all:
        print("  " + ", ".join(sorted(everything)))
    users = sorted(n for n, ds in graph.items() if name in ds)
    print(f"\nIncluded directly by {len(users)} scripts:")
    for i in range(0, min(len(users), args.limit), 8):
        print("  " + ", ".join(users[i:i + 8]))
    if len(users) > args.limit:
        print(f"  ... {len(users) - args.limit} more")
    indirect = sorted(n for n in graph if name in deps(n, set()))
    print(f"\nChanging it can affect {len(indirect)} scripts (direct and indirect). Run the compile check after: python -m pytest tests/test_compile.py")


# ---------------------------------------------------------------- quest

def cmd_quest(args):
    tag = args.tag
    jrl = load(SRC / "jrl" / "module.jrl.json")
    cats = {val(c, "Tag"): c for c in val(jrl, "Categories", [])}
    if tag not in cats:
        close = [t for t in cats if tag.lower() in t.lower()]
        sys.exit(f"No quest tag {tag} in the journal." + (f" Did you mean: {', '.join(close)}" if close else ""))
    cat = cats[tag]
    print(f"{tag}: {loc(cat, 'Name')}\n\nStages in the journal:")
    for e in val(cat, "EntryList", []):
        end = "  (completes the quest)" if val(e, "End") else ""
        print(f"  {val(e, 'ID'):>3}{end}: {short(loc(e, 'Text'), 0 if args.full else 120)}")
    stage = re.compile(r"^(\d\d)_" + re.escape(tag) + "$")
    print("\nObjects that use it (questN slots and prerequisites):")
    found = 0
    for p in json_files(("git", "utc", "utp", "uti", "utt", "utd")):
        raw = read_text(p)
        if f'_{tag}"' not in raw:
            continue
        data = json.loads(raw)
        for label, obj in owners(data):
            slots = {}
            for vname, _, value in variables(obj):
                m = re.fullmatch(r"quest(\d+)(.*)", vname)
                if m:
                    slots.setdefault(int(m.group(1)), {})[m.group(2) or "stage"] = value
            for n, s in sorted(slots.items()):
                uses = [k for k, v in s.items() if isinstance(v, str) and stage.match(v)]
                if not uses:
                    continue
                found += 1
                where = f" {label}" if label else ""
                desc = ", ".join(f"{k}={v}" for k, v in s.items())
                print(f"  {rel(p)}{where}: slot {n}: {short(desc, 200)}")
    if not found:
        print("  none")
    print("\nNamed in scripts:")
    if not print_hits(grep_nss(re.compile(r'"(\d\d_)?' + re.escape(tag) + r'"')), args.limit):
        print("  none")
    print("\nSlot hooks in conversations: run `python tools/lookup.py dlg <conversation>` on the NPCs above.")


# ---------------------------------------------------------------- res

def cmd_res(args):
    q = args.name.lower()
    print(f'Resrefs and tags containing "{q}"\n\nBlueprints and other files:')
    n = 0
    for p in json_files():
        r = resref_of(p)
        if q in r.lower():
            n += 1
            if n <= args.limit:
                print(f"  {rel(p)}")
    if n > args.limit:
        print(f"  ... {n - args.limit} more")
    for p in nss_files():
        if q in p.stem.lower():
            n += 1
            print(f"  {rel(p)}")
    if not n:
        print("  none")
    print("\nTags of blueprints:")
    t = 0
    for p in json_files(("utc", "uti", "utp", "utd", "utm", "utt", "utw", "ute")):
        raw = read_text(p)
        m = re.search(r'"Tag": \{\s*"type": "cexostring",\s*"value": "([^"]*)"', raw)
        if m and q in m.group(1).lower() and q not in resref_of(p).lower():
            t += 1
            if t <= args.limit:
                print(f"  {rel(p)}: tag {m.group(1)}")
    if not t:
        print("  none apart from the files above")
    if args.placed:
        print("\nPlaced in areas:")
        k = 0
        for p in json_files(("git",)):
            raw = read_text(p)
            if q not in raw.lower():
                continue
            for label, obj in owners(json.loads(raw)):
                if label and (q in str(val(obj, "TemplateResRef", "")).lower() or q in str(val(obj, "Tag", "")).lower()):
                    k += 1
                    if k <= args.limit:
                        print(f"  {resref_of(p)}: {label}")
        if k > args.limit:
            print(f"  ... {k - args.limit} more")
        if not k:
            print("  none")
    else:
        print("\nAdd --placed to list copies placed in areas (slower).")


# ---------------------------------------------------------------- text

def cmd_text(args):
    q = args.query.lower()
    print(f'Text players see containing "{args.query}"\n')
    n = 0
    for p in json_files(("dlg", "utc", "uti", "utp", "utm", "are", "git", "jrl", "utd")):
        raw = read_text(p)
        if q not in raw.lower():
            continue
        data = json.loads(raw)
        for where, text in _loc_strings(data):
            if q in text.lower():
                n += 1
                if n <= args.limit:
                    print(f"  {rel(p)} {where}: {short(text, 140)}")
    if n > args.limit:
        print(f"  ... {n - args.limit} more")
    if not n:
        print("  none. Lines that only point into dialog.tlk can't be searched here.")
    print("\nIn scripts (strings):")
    pattern = re.compile(r'"[^"\n]*' + re.escape(args.query) + r'[^"\n]*"', re.I)
    if not print_hits(grep_nss(pattern), args.limit):
        print("  none")


def _loc_strings(obj, where="", entries=None):
    """Yield (where, english text) for every cexolocstring. In dlg files, where is E# or R#."""
    if isinstance(obj, dict):
        if obj.get("type") == "cexolocstring":
            v = obj.get("value") or {}
            if isinstance(v, dict) and v.get("0"):
                yield where, v["0"]
            return
        for k, v in obj.items():
            if isinstance(v, dict) and v.get("type") == "list":
                tag = {"EntryList": "E", "ReplyList": "R"}.get(k)
                for i, item in enumerate(v.get("value") or []):
                    yield from _loc_strings(item, f"{tag}{i}" if tag else f"{where}/{k}[{i}]".lstrip("/"))
            elif isinstance(v, dict) and v.get("type") == "struct":
                yield from _loc_strings(v.get("value") or {}, where)
            elif isinstance(v, dict) and k not in ("value",):
                if v.get("type") == "cexolocstring":
                    yield from ((f"{where} {k}".strip(), t) for _, t in _loc_strings(v))


# ---------------------------------------------------------------- area

def cmd_area(args):
    name = args.name.lower()
    are = SRC / "are" / f"{name}.are.json"
    git = SRC / "git" / f"{name}.git.json"
    if not git.exists():
        sys.exit(f"No area {name}. Try: python tools/lookup.py res {name}")
    gdata = load(git)
    if are.exists():
        adata = load(are)
        print(f"{name}: {loc(adata, 'Name')}  ({val(adata, 'Width')}x{val(adata, 'Height')} tiles, tileset {val(adata, 'Tileset')})")
        flags = val(adata, "Flags", 0)
        print(f"  Flags {flags}: {'interior' if flags & 1 else 'exterior'}, {'underground' if flags & 2 else 'above ground'}, {'natural' if flags & 4 else 'urban'}")
        for key in ("OnEnter", "OnExit", "OnHeartbeat", "OnUserDefined"):
            if val(adata, key):
                print(f"  {key}: {val(adata, key)}")
    else:
        print(f"{name}: no .are file (leftover git/gic pair)")
    ifo = load(SRC / "ifo" / "module.ifo.json")
    listed = any(val(a, "Area_Name", "").lower() == name for a in val(ifo, "Mod_Area_list", []))
    print(f"  In the module area list: {'yes' if listed else 'NO'}")
    print("\nArea variables (in the git file):")
    vs = list(variables(gdata))
    for vname, vtype, value in vs:
        print(f"  {vname} = {json.dumps(value)}  ({VAR_TYPES.get(vtype, vtype)})")
    if not vs:
        print("  none")
    print("\nPlaced objects:")
    for key, kind in GIT_LISTS.items():
        objs = val(gdata, key, []) or []
        if not objs:
            continue
        print(f"  {len(objs)} {kind}{'s' if len(objs) != 1 else ''}")
        if args.all:
            for i, obj in enumerate(objs):
                extra = ", ".join(f"{a}={json.dumps(b)}" for a, _, b in variables(obj))
                print(f"    #{i} {describe(obj)}" + (f"  vars: {short(extra, 150)}" if extra else ""))
    if not args.all:
        print("  Add --all to list each one with its variables.")


# ---------------------------------------------------------------- 2da and tlk

def nwn_root():
    root = os.environ.get("NWN_ROOT")
    env = ROOT / ".env"
    if not root and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("NWN_ROOT="):
                root = line.split("=", 1)[1].strip()
    return Path(root) if root else None


def _key_resources(root):
    """{(name, type id): (bif path, index)} from every KEY V1 file in data/."""
    out = {}
    for key in sorted((root / "data").glob("*.key")):
        data = key.read_bytes()
        if data[:8] != b"KEY V1  ":
            continue
        bif_count, key_count, bif_off, key_off = struct.unpack_from("<IIII", data, 8)
        bifs = []
        for i in range(bif_count):
            _, name_off, name_len = struct.unpack_from("<IIH", data, bif_off + i * 12)
            name = data[name_off:name_off + name_len].rstrip(b"\0").decode("latin-1").replace("\\", "/")
            bifs.append(root / name)
        for i in range(key_count):
            raw, kind, res_id = struct.unpack_from("<16sHI", data, key_off + i * 22)
            out[(raw.rstrip(b"\0").decode("latin-1").lower(), kind)] = (bifs[res_id >> 20], res_id & 0xFFFFF)
    return out


def _bif_read(path, index):
    data = Path(path).read_bytes()
    if data[:8] != b"BIFFV1  ":
        raise ValueError(f"{path} is not a BIFF V1 file")
    var_count, _, table = struct.unpack_from("<III", data, 8)
    for i in range(var_count):
        res_id, offset, size, _ = struct.unpack_from("<IIII", data, table + i * 16)
        if res_id & 0xFFFFF == index:
            return data[offset:offset + size]
    raise KeyError(index)


def base_resource(name, kind_id, ext):
    """Bytes of a game resource: override/ first, then the game's ovr/, then its KEY/BIF files."""
    for folder in [OVERRIDE] + ([nwn_root() / "ovr"] if nwn_root() else []):
        p = folder / f"{name}.{ext}"
        if p.exists():
            return p.read_bytes(), rel(p) if folder == OVERRIDE else str(p)
    root = nwn_root()
    if not root:
        sys.exit(f"{name}.{ext} isn't in override/, and NWN_ROOT isn't set, so the game's copy can't be read. See .env.sample.")
    found = _key_resources(root).get((name, kind_id))
    if not found:
        sys.exit(f"{name}.{ext} isn't in override/ or the game at {root}")
    return _bif_read(*found), f"game data ({found[0].name})"


def parse_2da(text):
    lines = [l for l in text.splitlines()]
    body = [l for l in lines[1:] if l.strip() and not l.strip().startswith("DEFAULT")]
    tokens = lambda l: [a or b for a, b in re.findall(r'"([^"]*)"|(\S+)', l)]
    cols = tokens(body[0])
    rows = {}
    for l in body[1:]:
        t = tokens(l)
        if t:
            rows[t[0]] = dict(zip(cols, t[1:]))
    return cols, rows


def cmd_2da(args):
    data, source = base_resource(args.table.lower(), 2017, "2da")
    cols, rows = parse_2da(data.decode("latin-1"))
    print(f"{args.table}.2da from {source}: {len(rows)} rows. Columns: {', '.join(cols)}\n")
    if args.row is None:
        print("Give a row number, or --find TEXT to search every column.")
    if args.find:
        q = args.find.lower()
        for r, row in rows.items():
            if any(q in v.lower() for v in row.values()):
                print(f"  {r}: " + "  ".join(f"{k}={v}" for k, v in row.items() if v != "****"))
        return
    if args.row is not None:
        row = rows.get(str(args.row))
        if row is None:
            sys.exit(f"No row {args.row}")
        for k, v in row.items():
            print(f"  {k}: {v}")


def tlk_line(strref):
    root = nwn_root()
    if not root:
        return None
    for p in (root / "lang" / "en" / "data" / "dialog.tlk", root / "data" / "dialog.tlk", root / "dialog.tlk"):
        if p.exists():
            data = p.read_bytes()
            count, entries_off = struct.unpack_from("<II", data, 12)
            if strref >= count:
                return ""
            flags, _, _, _, off, size, _ = struct.unpack_from("<I16sIIIIf", data, 20 + strref * 40)
            if not flags & 1:
                return ""
            return data[entries_off + off:entries_off + off + size].decode("cp1252", "replace")
    return None


def cmd_tlk(args):
    over = read_text(NSS / "tlk_overrides.nss") if (NSS / "tlk_overrides.nss").exists() else ""
    if re.search(r"SetTlkOverride\(\s*" + str(args.strref) + r"\b", over):
        print(f"Line {args.strref} is replaced at module load by src/nss/tlk_overrides.nss. Read it there.\n")
    text = tlk_line(args.strref)
    if text is None:
        sys.exit("NWN_ROOT isn't set or has no dialog.tlk, so the game's text can't be read. See .env.sample.")
    print(text or "(empty)")


# ---------------------------------------------------------------- item

def _table(name, cache={}):
    """(columns, rows) of a 2DA, or None when it can't be read (not in override/ and no game)."""
    name = name.lower()
    if name not in cache:
        try:
            data, _ = base_resource(name, 2017, "2da")
            cache[name] = parse_2da(data.decode("latin-1"))
        except SystemExit:
            cache[name] = None
    return cache[name]


# When the game isn't there, the nwscript.nss constants still name rows of these tables.
CONST_PREFIX = {"iprp_damagecost": "IP_CONST_DAMAGEBONUS_", "iprp_immuncost": "IP_CONST_DAMAGEIMMUNITY_",
                "iprp_resistcost": "IP_CONST_DAMAGERESIST_", "iprp_soakcost": "IP_CONST_DAMAGESOAK_",
                "racialtypes": "IP_CONST_RACIALTYPE_", "iprp_aligngrp": "IP_CONST_ALIGNMENTGROUP_",
                "iprp_immunity": "IP_CONST_IMMUNITYMISC_"}
PLUS_N = {"iprp_meleecost", "iprp_bonuscost", "iprp_skillcost", "iprp_neg5cost", "iprp_neg10cost"}


def _from_constants(table, row):
    prefix = CONST_PREFIX.get(table.lower())
    if table.lower() in PLUS_N:
        return f"+{row}"
    if not prefix:
        return ""
    text = read_text(BASE_NSS / "nwscript.nss")
    names = re.findall(r"^int\s+(" + prefix + r"\w+)\s*=\s*" + str(row) + r"\s*;", text, re.M)
    return f"{names[0]} (from nwscript.nss)" if names else ""


def _label(table, row):
    """A row's label from a 2DA, or "" if the table can't be read."""
    if not table or table == "****":
        return ""
    t = _table(table)
    if not t:
        return _from_constants(table, row)
    r = t[1].get(str(row))
    if not r:
        return f"(no row {row})"
    for col in ("Label", "label", "Name", "NAME"):
        if r.get(col, "****") != "****":
            return r[col]
    return next((v for v in r.values() if v != "****"), "")


def cmd_item(args):
    path = SRC / "uti" / f"{args.name}.uti.json"
    if not path.exists():
        sys.exit(f"No item blueprint {args.name}. Try: python tools/lookup.py res {args.name}")
    d = load(path)
    base = val(d, "BaseItem")
    print(f"{rel(path)}: {loc(d, 'LocalizedName') or '(name from base game)'}")
    print(f"  Tag {val(d, 'Tag')}, base item {base} ({_label('baseitems', base) or '?'}), cost {val(d, 'Cost')}, "
          f"identified {val(d, 'Identified')}, plot {val(d, 'Plot')}, stack {val(d, 'StackSize')}")
    for vname, vtype, value in variables(d):
        print(f"  var {vname} = {json.dumps(value)}")
    defs = _table("itempropdef")
    print("\nProperties (field values, then what they mean):")
    missing = False
    for i, prop in enumerate(val(d, "PropertiesList", []) or []):
        pn, sub, ct, cv = (val(prop, k) for k in ("PropertyName", "Subtype", "CostTable", "CostValue"))
        p1, p1v = val(prop, "Param1"), val(prop, "Param1Value")
        row = defs[1].get(str(pn), {}) if defs else {}
        name = row.get("Label", "?")
        bits = []
        sub_table = row.get("SubTypeResRef", "****")
        if sub_table != "****":
            bits.append(f"subtype {sub} = {_label(sub_table, sub) or '?'} ({sub_table.lower()})")
        cost_table = _label("iprp_costtable", ct) if ct else ""
        if ct and cost_table:
            real = (_table("iprp_costtable") or [None, {}])[1].get(str(ct), {}).get("Name", "")
            bits.append(f"value {cv} = {_label(real, cv) or '?'} ({real.lower()})")
        elif cv:
            bits.append(f"value {cv}")
        if p1 not in (None, 255):
            ptab = _label("iprp_paramtable", p1)
            bits.append(f"param {p1v} ({ptab or 'param table ' + str(p1)})")
        if "?" in " ".join(bits):
            missing = True
        print(f"  {i}: PropertyName={pn} Subtype={sub} CostTable={ct} CostValue={cv} Param1={p1} Param1Value={p1v}")
        print(f"     {name}" + (": " + "; ".join(bits) if bits else ""))
    if missing:
        print("\n? = that table isn't in override/. Set NWN_ROOT to read the game's copy.")
    print("\nPropertyName is a row of override/itempropdef.2da. To change a property, change these numbers.")
    print("Owned copies update after the next treasure reseed: see docs/systems/merchants-and-items.md.")


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(prog="python tools/lookup.py", description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int, default=40, help="most matches to print per section")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("dlg", help="print a conversation as a tree")
    s.add_argument("name")
    s.add_argument("--depth", type=int, default=99, help="how deep to go")
    s.add_argument("--start", help="start from one node, such as E12 or R3")
    s.add_argument("--full", action="store_true", help="don't shorten long lines")
    s.set_defaults(fn=cmd_dlg)

    s = sub.add_parser("var", help="where a local variable is set and read")
    s.add_argument("name")
    s.set_defaults(fn=cmd_var)

    s = sub.add_parser("script", help="where a script is used, and whether it exists")
    s.add_argument("name")
    s.set_defaults(fn=cmd_script)

    s = sub.add_parser("func", help="where a function or constant is defined and used")
    s.add_argument("name")
    s.set_defaults(fn=cmd_func)

    s = sub.add_parser("includes", help="what an include pulls in and who uses it")
    s.add_argument("name")
    s.add_argument("--all", action="store_true", help="list every file it pulls in")
    s.set_defaults(fn=cmd_includes)

    s = sub.add_parser("quest", help="a quest's stages and everything that uses it")
    s.add_argument("tag")
    s.add_argument("--full", action="store_true")
    s.set_defaults(fn=cmd_quest)

    s = sub.add_parser("res", help="files and tags by part of a name")
    s.add_argument("name")
    s.add_argument("--placed", action="store_true", help="also list copies placed in areas")
    s.set_defaults(fn=cmd_res)

    s = sub.add_parser("text", help="search text players see")
    s.add_argument("query")
    s.set_defaults(fn=cmd_text)

    s = sub.add_parser("area", help="one area at a glance")
    s.add_argument("name")
    s.add_argument("--all", action="store_true", help="list every placed object")
    s.set_defaults(fn=cmd_area)

    s = sub.add_parser("item", help="an item blueprint with its properties decoded")
    s.add_argument("name")
    s.set_defaults(fn=cmd_item)

    s = sub.add_parser("2da", help="a rules table row")
    s.add_argument("table")
    s.add_argument("row", nargs="?", type=int)
    s.add_argument("--find")
    s.set_defaults(fn=cmd_2da)

    s = sub.add_parser("tlk", help="a line of dialog.tlk")
    s.add_argument("strref", type=int)
    s.set_defaults(fn=cmd_tlk)

    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    try:
        args.fn(args)
    except BrokenPipeError:  # output piped into head or similar
        sys.stdout = None


if __name__ == "__main__":
    main()
