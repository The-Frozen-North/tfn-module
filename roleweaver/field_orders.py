"""Short-lived party orders. Only the game knows the actual targets."""

import re

from . import companion_inventory, party_magic

# Common, unambiguous orders shouldn't depend on a model deciding to cooperate.
# Other phrasing can still select a relevant offer through normal dialogue.
_PREFIX = r"(?:(?:please|go|and|now|try to|can you|could you|will you|would you) +)*"
_DIRECT = re.compile(
    _PREFIX
    + r"(open|unlock|inspect|check|pick the lock on|pick the lock of|disarm|disable|clear|remove|untrap) "
    r"(?:(?:the |that |this |a )?trap (?:on|in|from) )?"
    r"(?:the |that |this |nearest |nearby |closest |a |treasure |small )*"
    r"(chest|box|container|door|gate|floor trap|trap|it)(?: for me)?(?: please)?"
)
_DISARM = re.compile(r"\b(?:disable|disarm|clear|untrap|remove)\b")
_CHEST = re.compile(r"\b(?:chest|box|container)\b")
_DOOR = re.compile(r"\b(?:door|gate)\b")
_NEGATIVE = re.compile(
    r"\b(?:never|don't|dont|not|stop|avoid|unless|if|without|wait|should|why|when|how)\b"
)
_ACCESS = re.compile(
    r"\b(?:open|unlock|pick|inspect|check|look|search|examine|disarm|disable|clear|remove|untrap|inside|get into|deal with|take care of)\b"
)
_COLLECT = re.compile(
    r"\b(?:fetch|bring|grab|retrieve|collect|gather|take|get|pick up|carry|hand|pass|deliver|give|pick .{1,60} up)\b"
)


def allowed(app, state, combat=False):
    settings = companion_inventory.configured(app.config)
    return (
        app.companions_enabled()
        and settings["enabled"]
        and settings["field_orders"]
        and state.get("player_companion") == 1
        and state.get("mode") == "auto"
        and (combat or not state.get("combat"))
        and not any(state.get(k) for k in ("dead", "possessed"))
    )


def label(value, limit=64):
    if not isinstance(value, str):
        return ""
    return "".join(c for c in value[:limit] if c.isprintable()).strip()


def choices(app, profile, state, turn, speech, combat=False):
    view = turn.get("field_orders")
    if (
        not turn.get("event_id")
        or not isinstance(view, dict)
        or not allowed(app, state, combat)
    ):
        return [], ""
    if result := label(view.get("result"), 550):
        profile["field_result"] = result
    spells = party_magic.book(view, profile)
    rows = view.get("targets", [])
    if not isinstance(rows, list) or len(rows) > 35:
        return [], ""
    line = speech.casefold().replace("’", "'").strip(" .!?,")
    name = profile["name"].casefold()
    line = re.sub(
        r"^(?:" + re.escape(name) + "|" + re.escape(name.split()[0]) + r")[\s,:]+",
        "",
        line,
    )
    if _NEGATIVE.search(line) or any(c in line for c in ';"\n'):
        return [], ""
    magic, cast = party_magic.match(view, spells, line)
    if magic or combat or view.get("combat"):
        return magic, cast
    if re.fullmatch(_PREFIX + r"pick (?:its|the|that) lock(?: please)?", line):
        line = "unlock it"
    direct = _DIRECT.fullmatch(line)
    disarm = bool(_DISARM.search(line))
    # A trap attached to a specific object is never a nearby floor trap.
    target_kind = ""
    if _CHEST.search(line):
        target_kind = "chest"
    elif _DOOR.search(line):
        target_kind = "door"
    elif "floor" in line and "trap" in line:
        target_kind = "trap"
    followup = direct and direct.group(2) == "it"
    focused = any(isinstance(r, dict) and r.get("focused") == 1 for r in rows)
    known = any(
        isinstance(r, dict) and r.get("kind") == target_kind and r.get("trap") == 1
        for r in rows
    )
    if direct and direct.group(2) in ("floor trap", "trap") and not disarm:
        direct = None
    if (
        disarm
        and not target_kind
        and not followup
        and not re.search(r"\btraps?\b", line)
    ):
        return [], ""
    access, collect = _ACCESS.search(line), _COLLECT.search(line)
    offered, matches = [], []
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        kind, metres = row.get("kind"), row.get("metres")
        name = label(row.get("name"))
        if type(metres) is not int or not 0 <= metres <= 40 or not name:
            continue
        where = f"{name} ({metres} m)"
        if kind in ("chest", "door", "trap") and access:
            if target_kind and kind != target_kind:
                continue
            if followup and focused and row.get("focused") != 1:
                continue
            if followup and kind == "trap":
                continue
            desired = ""
            if direct:
                verb = direct.group(1)
                desired = (
                    "disarm"
                    if disarm
                    else "unlock" if verb.startswith(("unlock", "pick")) else "open"
                )
            if disarm:
                if row.get("trap") == 1:
                    verbs = {"disarm": "Attempt to disarm the detected trap on"}
                elif kind == "chest" and (
                    (target_kind == "chest" and not known)
                    or (followup and row.get("focused") == 1)
                ):
                    verbs = {
                        "disarm": "Search for a trap and try to disarm it if found on"
                    }
                else:
                    continue
            elif row.get("trap") == 1:
                profile["field_warning"] = (
                    f"A trap was spotted on the {kind}. Tell your leader you should disarm it first. "
                    "Do not deny seeing the trap or claim to have opened the object."
                )
                continue
            elif kind == "trap" or re.search(r"\btraps?\b", line):
                continue
            else:
                verbs = {
                    "open": (
                        "Try the lock and help your leader open personal loot while they stand next to"
                        if row.get("personal") == 1
                        else "Try the lock if needed, then open and inspect"
                    ),
                    "unlock": "Try to unlock without opening",
                }
            for verb, task in verbs.items():
                if desired and desired != verb:
                    continue
                key = f"order:{i}:{verb}"
                offered.append(dict(id=key, description=f"{task} {kind} {where}"))
                if desired:
                    matches.append((metres, key))
        elif kind in ("inside", "ground") and collect and not direct and not disarm:
            source = "the ground" if kind == "ground" else label(row.get("container"))
            if not source:
                continue
            for verb, task in (("fetch", "Bring me"), ("take", "Put in your own pack")):
                offered.append(
                    dict(
                        id=f"order:{i}:{verb}",
                        description=f"{task} {where} from {source}",
                    )
                )
    planned = ""
    matches.sort()
    if len(matches) == 1 or (
        len(matches) > 1
        and matches[0][0] < matches[1][0]
        and re.search(r"\b(?:nearest|closest)\b", line)
    ):
        planned = matches[0][1]
    return offered, planned
