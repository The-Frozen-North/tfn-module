"""Per-file checks. Each one yields a short, stable description per problem.

Keep positions and numbers that change on every edit out of the text: the
baselines match on it.
"""
import re

import tfn
from tfn import val, variables, walk

DATA_TYPES = {k: k.upper().ljust(4) for k in tfn.JSON_KINDS}
CHECKS = {}

QUEST_SLOT = re.compile(r"^quest(\d+)$")
QUEST_VAR = re.compile(r"^quest(\d+)_(.+)$")
QUEST_SUFFIX = re.compile(r"^(prereq([1-9]|1\d)|reward_(xp_tier|xp_level|gold|item)|pc_script|self_script"
                          r"|nohighlight|jumpstage|bluff_dc)$")
STAGE = re.compile(r"^\d\d_[a-z]")
QUEST_SCRIPT = re.compile(r"^dlg_q_(adv|chk_(?:eli|atc|atp|advb))(\d*)$")
MAX_SLOT = 19       # loops in inc_quest.nss run while i < HIGHEST_QUEST_COUNT (20)
MAX_TAG = 27        # GetSubString(sQuest, 3, 27) in inc_quest.nss
MAX_AREA_SLOT = 9   # random1..9 and event1..9


def check(*kinds):
    def register(fn):
        CHECKS[fn.__name__] = (kinds, fn)
        return fn
    return register


def run(kind, name, data, ctx):
    return {check: sorted(set(fn(name, data, ctx)))
            for check, (kinds, fn) in CHECKS.items() if kind in kinds}


def label(where, obj):
    return val(obj, "Tag") or val(obj, "TemplateResRef") or re.sub(r"\[\d+\]", "", where) or "(root)"


def owners(data):
    for where, obj in walk(data):
        table = variables(obj)
        if table:
            yield label(where, obj), table


@check(*tfn.JSON_KINDS)
def resource_name(name, data, ctx):
    if len(name) > 16:
        yield "resref is longer than 16 characters"
    if not re.fullmatch(r"[a-z0-9_]+", name):
        yield "resref has characters other than a-z, 0-9 and _"


@check(*tfn.JSON_KINDS)
def data_type(name, data, ctx):
    kind = data.get("__data_type")
    if kind not in DATA_TYPES.values():
        yield f"unknown data type {kind!r}"


@check("are", "utc", "utd", "ute", "uti", "utm", "utp", "utt", "utw")
def resref_matches_file(name, data, ctx):
    own = val(data, "TemplateResRef") or val(data, "ResRef") or ""
    if own.lower() != name:
        yield f"file is {name} but its resref is {own!r}"


@check("ifo", "are", "git", "utc", "utd", "ute", "utp", "utm", "utt")
def event_scripts_exist(name, data, ctx):
    for where, obj in walk(data):
        for key, field in obj.items():
            if not (isinstance(field, dict) and field.get("type") == "resref" and field["value"]):
                continue
            if re.match(r"(Script|On[A-Z]|Mod_On)", key) and field["value"].lower() not in ctx["scripts"]:
                yield f"{label(where, obj)}: {key} runs missing script {field['value']}"


@check("git", "utc", "utd", "utp")
def conversations_exist(name, data, ctx):
    for where, obj in walk(data):
        conv = val(obj, "Conversation")
        if conv and conv.lower() not in ctx["dlg"]:
            yield f"{label(where, obj)}: missing conversation {conv}"


@check("ute")
def encounter_creatures_exist(name, data, ctx):
    for c in val(data, "CreatureList", []):
        ref = val(c, "ResRef", "")
        if ref.lower() not in ctx["utc"]:
            yield f"missing creature {ref}"


@check("are", "git", "utc", "utd", "ute", "uti", "utm", "utp", "utt", "utw")
def variable_tables(name, data, ctx):
    for owner, table in owners(data):
        seen = set()
        for var, value in table:
            if var != var.strip():
                yield f"{owner}: variable name {var!r} has stray spaces"
            if var in seen:
                yield f"{owner}: variable {var} is set twice"
            seen.add(var)
            if isinstance(value, str) and value != value.strip() and var.endswith("_script"):
                yield f"{owner}: {var} value {value!r} has stray spaces"


@check("git", "utc", "utd", "uti", "utm", "utp", "utt")
def script_variables_exist(name, data, ctx):
    for owner, table in owners(data):
        for var, value in table:
            if var.strip().lower().endswith("_script") and isinstance(value, str) and value \
                    and value.strip().lower() not in ctx["scripts"]:
                yield f"{owner}: {var} names missing script {value}"


def bad_stage(value, ctx):
    """Why a "NN_tag" string can't work, or None."""
    if not isinstance(value, str) or not STAGE.match(value):
        return f"{value!r} is not in NN_tag form"
    stage, tag = int(value[:2]), value[3:]
    if len(tag) > MAX_TAG:
        return f"tag {tag} is over {MAX_TAG} characters"
    if tag not in ctx["journal"]:
        return f"journal has no quest {tag}"
    if stage not in ctx["journal"][tag]:
        return f"journal quest {tag} has no stage {stage}"


def quest_type(var):
    """The type a quest script reads this variable as. A string read with GetLocalInt is 0."""
    if QUEST_SLOT.match(var) or var == "quest_item":
        return str
    m = QUEST_VAR.match(var)
    if not m or not QUEST_SUFFIX.match(m[2]):
        return int if var == "quest_kill" else None
    return str if m[2].startswith("prereq") or m[2].endswith(("_item", "_script")) else int


@check("git", "utc", "utd", "uti", "utp", "utt")
def quest_variables(name, data, ctx):
    for owner, table in owners(data):
        d = dict(table)
        for var, value in table:
            slot, extra = QUEST_SLOT.match(var), QUEST_VAR.match(var)
            if (want := quest_type(var)) and not isinstance(value, want):
                yield f"{owner}: {var} is {type(value).__name__}, but scripts read it as {want.__name__}"
            if slot:
                if not 1 <= int(slot[1]) <= MAX_SLOT:
                    yield f"{owner}: {var} is outside slots 1 to {MAX_SLOT}"
                if why := bad_stage(value, ctx):
                    yield f"{owner}: {var}: {why}"
            elif extra:
                suffix = extra[2]
                if not QUEST_SUFFIX.match(suffix):
                    yield f"{owner}: no script reads {var}"
                    continue
                if f"quest{extra[1]}" not in d:
                    yield f"{owner}: {var} is set but quest{extra[1]} is not"
                if suffix.startswith("prereq") and (why := bad_stage(value, ctx)):
                    yield f"{owner}: {var}: {why}"
                if suffix.endswith("_script") and str(value).lower() not in ctx["scripts"]:
                    yield f"{owner}: {var} names missing script {value}"
                pair = {"reward_xp_tier": "reward_xp_level", "reward_xp_level": "reward_xp_tier"}.get(suffix)
                if pair and not d.get(f"quest{extra[1]}_{pair}"):
                    yield f"{owner}: {var} does nothing without quest{extra[1]}_{pair}"
                if suffix == "reward_xp_tier" and value not in (1, 2, 3, 4):
                    yield f"{owner}: {var} is {value}, expected 1 to 4"
                if suffix == "reward_item" and str(value).lower() not in ctx["uti"]:
                    yield f"{owner}: {var} item {value} does not exist"
        kill = d.get("quest_kill")
        if kill and f"quest{kill}" not in d:
            yield f"{owner}: quest_kill points at quest{kill}, which is not set"
        item = d.get("quest_item")
        if item and str(item).lower() not in ctx["uti"]:
            yield f"{owner}: quest_item {item} does not exist"


@check("git")
def area_variables(name, data, ctx):
    d = dict(variables(data))
    for var, value in d.items():
        m = re.fullmatch(r"random(\d+)", var)
        if m:
            n = int(m[1])
            if str(value).lower() not in ctx["ute"]:
                yield f"{var} names missing encounter {value}"
            if not 1 <= n <= MAX_AREA_SLOT:
                yield f"{var} is outside slots 1 to {MAX_AREA_SLOT}"
        m = re.fullmatch(r"(random\d+)_\w*", var)
        if m and m[1] not in d:
            yield f"{var} is set but {m[1]} is not"
        m = re.fullmatch(r"(event|link)(\d+)", var)
        if m and int(m[2]) > 1 and f"{m[1]}{int(m[2]) - 1}" not in d:
            yield f"{var} is set but {m[1]}{int(m[2]) - 1} is not"
        if m and m[1] == "event" and not 1 <= int(m[2]) <= MAX_AREA_SLOT:
            yield f"{var} is outside slots 1 to {MAX_AREA_SLOT}"


def nodes(data):
    for list_name, link_name in (("EntryList", "RepliesList"), ("ReplyList", "EntriesList")):
        for i, node in enumerate(val(data, list_name, [])):
            yield list_name, i, node, val(node, link_name, []) or []


def params(obj, key):
    return {val(p, "Key"): val(p, "Value") for p in val(obj, key, []) or []}


@check("dlg")
def dialogue_structure(name, data, ctx):
    size = {k: len(val(data, k, [])) for k in ("EntryList", "ReplyList")}
    if not val(data, "StartingList"):
        yield "no starting line"
    target = {"EntryList": "ReplyList", "ReplyList": "EntryList"}
    links = {}
    for list_name, i, _, out in nodes(data):
        links[list_name, i] = [(target[list_name], val(link, "Index")) for link in out]
    todo = [("EntryList", val(s, "Index")) for s in val(data, "StartingList", [])]
    if any(i >= size[k] for out in [todo, *links.values()] for k, i in out):
        yield "a link points past the end of the node list"
        return
    seen = set()
    while todo:
        node = todo.pop()
        if node not in seen:
            seen.add(node)
            todo += links[node]
    if len(seen) != len(links):
        yield f"{len(links) - len(seen)} nodes can't be reached"


@check("dlg")
def dialogue_scripts_exist(name, data, ctx):
    used = [val(data, "EndConversation"), val(data, "EndConverAbort")]
    used += [val(s, "Active") for s in val(data, "StartingList", [])]
    for _, _, node, out in nodes(data):
        used += [val(node, "Script"), *(val(link, "Active") for link in out)]
    for ref in used:
        if ref and ref.lower() not in ctx["scripts"]:
            yield f"missing script {ref}"


@check("dlg")
def dialogue_journal_tags_exist(name, data, ctx):
    for _, _, node, _ in nodes(data):
        tag = val(node, "Quest")
        if tag and tag not in ctx["journal"]:
            yield f"sets missing journal tag {tag}"


@check("dlg")
def dialogue_quest_stages(name, data, ctx):
    """Journal stages a conversation sets or checks by number."""
    for list_name, i, node, out in nodes(data):
        tag, stage = val(node, "Quest"), val(node, "QuestEntry")
        if tag in ctx["journal"] and stage not in ctx["journal"][tag]:
            yield f"sets journal quest {tag} to stage {stage}, which it doesn't have"
    for ref, extra in conditions(data):
        if "quest" not in extra and "stages" not in extra:
            continue
        if not ref:
            yield f"quest {extra.get('quest')!r} stages {extra.get('stages')!r} are set on a line with no condition script"
            continue
        if ref.lower() != "dlg_q_chk_multi":
            continue
        tag, stages = extra.get("quest") or "", extra.get("stages") or ""
        if tag not in ctx["journal"]:
            yield f"dlg_q_chk_multi checks missing journal quest {tag!r}"
            continue
        if not re.fullmatch(r"\s*\d+\s*(,\s*\d+\s*)*", stages):
            yield f"dlg_q_chk_multi stages for {tag} aren't a list of numbers: {stages!r}"
            continue
        for n in sorted({int(x) for x in stages.split(",")}):
            if n not in ctx["journal"][tag]:
                yield f"dlg_q_chk_multi checks stage {n} of {tag}, which it doesn't have"


def conditions(data):
    """(script, params) for every condition in a conversation."""
    for s in val(data, "StartingList", []):
        yield val(s, "Active"), params(s, "ConditionParams")
    for _, _, _, out in nodes(data):
        for link in out:
            yield val(link, "Active"), params(link, "ConditionParams")


def quest_hooks(data):
    """[script, slot, aoe] for every numbered quest hook, in node order."""
    found = []

    def add(ref, extra):
        m = QUEST_SCRIPT.match((ref or "").lower())
        if m:
            found.append([m[0], m[2] or extra.get("target", ""), extra.get("aoe", "")])
    for s in val(data, "StartingList", []):
        add(val(s, "Active"), params(s, "ConditionParams"))
    for _, _, node, out in nodes(data):
        add(val(node, "Script"), params(node, "ActionParams"))
        for link in out:
            add(val(link, "Active"), params(link, "ConditionParams"))
    return found


@check("dlg")
def quest_hook_slots(name, data, ctx):
    for ref, slot, _ in quest_hooks(data):
        if not slot.isdigit() or not 1 <= int(slot) <= MAX_SLOT:
            yield f"{ref} has target {slot!r}, expected 1 to {MAX_SLOT}"


def facts(kind, name, data):
    """What the cross-file and golden tests need from one file."""
    out = {"vars": set(), "quests": [], "speakers": []}
    if kind == "dlg":
        out["hooks"] = quest_hooks(data)
        return out
    if kind == "git":
        out["area"] = dict(variables(data))
    if kind == "are":
        out["are"] = {"name": (val(data, "Name") or {}).get("0", ""), "flags": val(data, "Flags", 0),
                      "tileset": (val(data, "Tileset") or "").lower(), "loadscreen": val(data, "LoadScreenID", 0)}
    if kind == "utm":
        out["stock"] = sorted(val(i, "InventoryRes", "") for page in val(data, "StoreList", [])
                              for i in val(page, "ItemList", []) or [])
    if kind == "ifo":
        out["areas"] = sorted(val(a, "Area_Name").lower() for a in val(data, "Mod_Area_list"))
        out["events"] = {k: v["value"] for k, v in data.items() if k.startswith("Mod_On")}
        out["entry"] = (val(data, "Mod_Entry_Area") or "").lower()
    for where, obj in walk(data):
        d = dict(variables(obj))
        out["vars"] |= set(d)
        quest = {k: v for k, v in d.items() if k.startswith("quest")}
        if quest:
            out["quests"].append({"owner": label(where, obj), "vars": dict(sorted(quest.items()))})
        conv = val(obj, "Conversation")
        if conv:
            out["speakers"].append((conv.lower(), label(where, obj),
                                    sorted(int(m[1]) for m in map(QUEST_SLOT.match, d) if m)))
    return out
