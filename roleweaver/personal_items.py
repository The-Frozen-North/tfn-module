"""Turn-scoped native self-use choices. The game retains all object references."""

import re

from .perception import label


def view(raw, state, mode):
    if (
        mode not in ("auto", "orders")
        or not isinstance(raw, dict)
        or not isinstance(raw.get("options"), list)
        or type(raw.get("leader")) is not int
        or raw["leader"] not in (0, 1)
        or (state.get("player_companion") and not raw["leader"])
    ):
        return {}
    powers = []
    for index, item in enumerate(raw["options"][:32]):
        if (
            not isinstance(item, dict)
            or item.get("kind") not in ("heal", "kit", "remedy", "buff", "power")
            or not isinstance(item.get("name"), str)
            or not label(item["name"])
            or not isinstance(item.get("power"), str)
        ):
            continue
        powers.append(
            dict(
                id=f"personal:{index}",
                name=label(item["name"]),
                power=label(item["power"]),
                kind=item["kind"],
                potion=item.get("potion") == 1,
            )
        )
    return dict(
        leader=bool(raw["leader"]),
        combat=raw.get("combat") == 1,
        healthy=raw.get("healthy") == 1,
        busy=raw.get("busy") == 1,
        last=label(raw.get("last", "")),
        powers=powers,
    )


# Only unambiguous self-use requests may become direct orders. In particular,
# "can you use this on me", hypothetical orders and quoted advice are excluded.
_ORDER = re.compile(
    r"(?:(?:please|now|quickly|go ahead and|can you|would you|could you|will you|"
    r"i want you to|i need you to|i'd like you to|you should|you need to|"
    r"would you mind|kindly|hurry)[ ,]+)*"
    r"(drink|quaff|take|use|activate|apply|cast|heal|cure|buff|bandage|drinking|using)\s+(.+)"
)
_SKIP = re.compile(
    r"\b(no|not|never|don'?t|stop|without|unless|if|when|until|before|after|later|"
    r"wait|save|hold|instead|or|then|and|him|her|them|me|us|my|your ally|enemy)\b"
)
_FILLER = set(
    "a an the some one of that this those these your you it please now quickly yourself on "
    "to i gave just handed bought from in inventory pack potion potions for earlier".split()
)


def matches(items, speech, name):
    if not items or items.get("busy"):
        return []
    line = speech.casefold().replace("’", "'").strip(" .!?,")
    # Remove an explicit NPC address, never an arbitrary player-supplied clause.
    for address in (name, name.partition(" ")[0]):
        line = re.sub(r"^" + re.escape(address.casefold()) + r"[\s,:]+", "", line)
    match = _ORDER.fullmatch(line)
    if not match or _SKIP.search(match.group(2)) or any(c in line for c in '.;!?"\n'):
        return []
    verb, what = match.groups()
    verb = {"drinking": "drink", "using": "use"}.get(verb, verb)
    what = re.sub(
        r"\b(?:healing kit|healers? kit|healer's kit|bandages?)\b", "kit", what
    )
    # Capability questions are not instructions to spend a consumable.
    if re.match(
        r"can you (?:use|drink) (?:any |a |an )?(?:potions?|scrolls?|wands?)$", line
    ):
        return []
    powers = items.get("powers", [])
    if verb in ("drink", "quaff") or re.search(r"\bpotions?\b", what):
        powers = [p for p in powers if p["potion"]]
    elif verb == "take":
        return []
    if verb in ("heal", "cure", "buff", "bandage"):
        if "yourself" not in what:
            return []
        kinds = {"buff": ("buff",), "bandage": ("kit",)}.get(verb, ("heal", "kit"))
        powers = [p for p in powers if p["kind"] in kinds]
    if "kit" in what.split():
        powers = [p for p in powers if p["kind"] == "kit"]
    if "heal" in what or "hit points" in what or "health" in what:
        powers = [p for p in powers if p["kind"] in ("heal", "kit")]
    terms = set(re.findall(r"\w+", what)) - _FILLER
    terms -= {"healing", "health", "heal", "hit", "points", "with"}
    if (
        not terms
        and verb in ("use", "activate", "apply", "cast")
        and "potion" not in what
    ):
        return []
    return [
        p
        for p in powers
        if terms.issubset(
            set(re.findall(r"\w+", (p["name"] + " " + p["power"]).casefold()))
        )
    ]


def order(items, candidates):
    if not items.get("leader") or not candidates:
        return ""
    if len(candidates) == 1 or all(p["kind"] in ("heal", "kit") for p in candidates):
        return candidates[0]["id"]
    return ""


def dialogue(available, items, candidates, state, mode):
    # The old explicit allowlist is still useful for custom module powers.
    # Keep it from bypassing owner checks or duplicating native healing.
    for_guest = state.get("player_companion") and not items.get("leader")
    result = []
    replace_legacy = bool(candidates or items.get("busy"))
    if items.get("leader") and candidates and not order(items, candidates):
        candidates = []
    for action in available:
        key = action["id"]
        if key.startswith(("aid:self:", "use:self:")) and (
            for_guest or mode == "off" or replace_legacy
        ):
            continue
        if for_guest and key.startswith(("equip:self:", "unequip:self:")):
            continue
        result.append(action)
    for p in candidates:
        result.append(
            dict(id=p["id"], description=f'Use {p["name"]} ({p["power"]}) on yourself')
        )
    return result
