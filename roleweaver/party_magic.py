"""Match spoken orders against current, leader-only spell and creature offers."""

import re

_REQUEST = re.compile(
    r"(?:(?:can you|could you|would you|will you|please|go|and|try to|quickly|i need you to) +)*"
    r"(heal|cure|mend|patch up|bandage|treat|cast|use|give|buff|protect) +(.+)"
)


def count(value, high=65535):
    return value if type(value) is int and 0 <= value <= high else 0


def name(value):
    return (
        "".join(c for c in value[:80] if c.isprintable()).strip()
        if isinstance(value, str)
        else ""
    )


def bounded(view, key, maximum):
    rows = view.get(key)
    return rows if isinstance(rows, list) and len(rows) <= maximum else []


def book(view, profile):
    spells = []
    for i, row in enumerate(bounded(view, "spells", 64)):
        if not isinstance(row, dict) or not name(row.get("name")):
            continue
        spell = dict(
            index=i,
            name=name(row["name"]),
            left=count(row.get("left")),
            heal=count(row.get("heal"), 6),
            mask=count(row.get("mask")),
            hostile=row.get("hostile") == 1,
        )
        if pool := name(row.get("pool")):
            spell["pool"] = pool
        spells.append(spell)
    if "spells" in view:
        profile["party_resources"] = dict(
            kits=count(view.get("kits")),
            healing_potions=count(view.get("potions")),
            pack=[name(x) for x in bounded(view, "pack", 32) if name(x)],
            spells=[
                {k: v for k, v in s.items() if k in ("name", "left", "pool")}
                for s in spells
            ],
        )
    return spells


def match(view, spells, line):
    request = _REQUEST.fullmatch(line)
    if not request:
        return [], ""
    verb, what = request.groups()
    what = re.sub(r"\s+(?:please|now|quickly)$", "", what).strip()
    healing = verb in {"heal", "cure", "patch up", "bandage", "mend", "treat"} or bool(
        re.search(r"\b(?:heal(?:ing|er'?s)?|cure|wounds?|bandages?|kit)\b", what)
    )
    if not healing and verb not in ("cast", "buff", "protect", "use"):
        return [], ""
    wants_kit = verb == "bandage" or bool(re.search(r"\b(?:kit|bandage)\b", what))
    wants_spell = verb == "cast" or "spell" in what
    if "potion" in what:
        return [], ""
    targets = []
    for i, t in enumerate(bounded(view, "creatures", 14)):
        if not isinstance(t, dict) or t.get("kind") not in (
            "leader",
            "ally",
            "self",
            "enemy",
        ):
            continue
        label = name(t.get("name"))
        if not label:
            continue
        aliases = [label.casefold(), label.casefold().split()[0]]
        if t["kind"] == "leader":
            aliases += ["me", "my wounds", "my injuries", "myself"]
        if t["kind"] == "self":
            aliases += ["yourself", "your wounds"]
        if any(
            re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", what)
            for alias in aliases
        ):
            targets.append((i, t, label))
    if len(targets) != 1:
        return [], ""
    i, t, label = targets[0]
    if healing and (t.get("wounded") != 1 or t["kind"] == "enemy"):
        return [], ""
    offered = []
    kit = ""
    if (
        healing
        and not wants_spell
        and t["kind"] in ("leader", "ally")
        and view.get("kit_ok") == 1
        and count(view.get("kits"))
    ):
        kit = f"order:kit:{i}"
        offered.append(
            dict(id=kit, description=f"Use one of your healer's kits on {label}")
        )
    if wants_kit:
        return offered, kit
    named = [
        s
        for s in spells
        if re.search(r"\b" + re.escape(s["name"].casefold()) + r"\b", what)
    ]
    if named:
        named = [
            s for s in named if len(s["name"]) == max(len(x["name"]) for x in named)
        ]
    # A specific spell request must never silently turn into a different spell.
    if named:
        offered = []
        kit = ""
    eligible = []
    for s in named or spells:
        if (
            not s["left"]
            or s["hostile"] != (t["kind"] == "enemy")
            or not s["mask"] & (1 if t["kind"] == "self" else 2)
        ):
            continue
        if healing != bool(s["heal"]):
            continue
        key = f"order:cast:{s['index']}:{i}"
        offered.append(dict(id=key, description=f"Cast {s['name']} on {label}"))
        eligible.append((s["heal"], key))
    if len(named) == 1 and len(eligible) == 1:
        return offered, eligible[0][1]
    if (
        healing
        and not named
        and not re.search(
            r"\b(?:light|moderate|minor|serious|critical|mass|greater|lesser)\b", what
        )
    ):
        if kit:
            return offered, kit
        if eligible:
            return offered, max(eligible)[1]
    return offered, ""
