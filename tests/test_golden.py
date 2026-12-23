"""Snapshots of module data that must not change by accident.

These are what make the refactor safe: move data around as much as you like,
and the snapshot has to come out the same.
"""
import re

import tfn


def test_journal(golden):
    golden("journal", tfn.journal())


def test_quest_steps(golden, facts):
    out = {}
    for name, fact in facts.items():
        for q in fact["quests"]:
            out.setdefault(f"{name}:{q['owner']}", []).append(q["vars"])
    golden("quest_steps", {k: sorted(v, key=str) for k, v in out.items()})


def test_dialogue_quest_hooks(golden, facts):
    golden("quest_hooks", {n: f["hooks"] for n, f in facts.items() if f.get("hooks")})


def test_area_settings(golden, facts):
    golden("area_settings", {n: f["area"] for n, f in facts.items() if f.get("area")})


def test_store_stock(golden, facts):
    golden("store_stock", {n: f["stock"] for n, f in facts.items() if "stock" in f})


def test_module_events(golden, facts):
    golden("module_events", facts["module.ifo.json"]["events"])


def test_merchant_scripts(golden):
    """Every random-stock call each store makes, in order."""
    out = {}
    for p in tfn.files("nss"):
        if p.stem.startswith("mer_"):
            out[p.stem] = [re.sub(r"\s+", " ", c) for c in
                           re.findall(r"(?:for|while|if)\s*\([^\n]*|\b\w*(?:LootItem|CreateItem)\w*\s*\([^;]*;", tfn.script(p))]
    golden("merchant_scripts", out)


def test_balance_constants(golden):
    out = {}
    for name in ("inc_xp", "inc_restxp", "inc_gold", "inc_quest", "inc_loot", "inc_lootselect", "inc_treasure",
                 "inc_merchant", "inc_penalty", "inc_respawn", "inc_housing", "inc_ship", "inc_trap", "inc_lock",
                 "inc_treasuremap", "inc_henchman"):
        for const, value in re.findall(r"^\s*const\s+\w+\s+(\w+)\s*=\s*([^;]+);", tfn.script(tfn.NSS / f"{name}.nss"), re.M):
            out[f"{name}.{const}"] = value.strip()
    golden("balance_constants", out)
