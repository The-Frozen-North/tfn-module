"""Persistent-world import drafts. Analysis never executes a module's scripts."""

import hashlib
import copy
import re
from pathlib import Path

from .module_reader.analysis import Resources, build_report
from .module_reader.analysis_formats import decode, gff
from .store import DEFAULT_NPC
from . import module_merchants
from .module_limits import MAX_CONVERSION_PROFILES
from .module_eligibility import Eligibility

MODES = ("original", "ai", "both")
PROFILE_FIELDS = ("name", "role", "personality", "voice", "lore", "boundaries")
RESREF = re.compile(r"[a-z0-9_]{1,16}")


def dialogue_blockers(document):
    """AI-only may bypass only a completely inert, fully resolved dialogue.

    Compiled/source analysis cannot prove that a custom hook has no effects.
    Native conditions are never evaluated by the importer or the LLM.
    """
    reasons = []
    if any(document.get(k) for k in ("EndConverAbort", "EndConversation")):
        reasons.append("Dialogue has an end/abort script")
    for group in ("EntryList", "ReplyList"):
        for line in document.get(group, []):
            if line.get("Script") or line.get("Quest"):
                reasons.append("Dialogue advances a quest or executes an action")
            if line.get("Speaker"):
                reasons.append("Dialogue involves another speaker")
            for key in ("RepliesList", "EntriesList"):
                if any(edge.get("Active") for edge in line.get(key, [])):
                    reasons.append("Dialogue has conditional branches")
    if any(edge.get("Active") for edge in document.get("StartingList", [])):
        reasons.append("Dialogue has conditional greetings")
    return sorted(set(reasons))


def analyse(path, config, progress=lambda text: None):
    report, details = build_report(path, config, progress)
    res = Resources(path, config)
    selector = Eligibility(res, config.get("npc_filter", "all"))
    source_rows = []
    source_dir = config.get("source_dir")
    external = {}
    if source_dir:
        directory = Path(source_dir)
        if not directory.is_dir():
            raise ValueError("NWScript source folder does not exist on this server")
        for file in sorted(directory.glob("*.nss")):
            if file.is_symlink() or not RESREF.fullmatch(file.stem.lower()):
                continue
            if len(external) >= 2500:
                report["warnings"].append("Source-folder budget reached: 2,500 files")
                break
            if file.stat().st_size > 2_000_000:
                report["warnings"].append(file.name + ": source exceeds 2 MB budget")
                continue
            external[file.stem.lower()] = file.read_bytes()
    names = sorted({n for n, k in res.module.index if k == 2009} | set(external))
    total = 0
    for name in names[:2500]:
        raw = external[name] if name in external else res.module.get(name, 2009)
        total += len(raw)
        if total > 32_000_000:
            report["warnings"].append("NWScript source review stopped at 32 MB")
            break
        text = decode(raw)
        comments_removed = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
        source_rows.append(
            dict(
                id=name,
                source="supplied folder" if name in external else "module",
                sha256=hashlib.sha256(raw).hexdigest(),
                text=text[:80000],
                truncated=len(text) > 80000,
                includes=sorted(set(re.findall(r'#include\s+"([^"]+)"', text))),
                calls=sorted(
                    set(re.findall(r"\b([A-Za-z_]\w*)\s*\(", comments_removed))
                ),
                compiled_present=(name, 2010) in res.module.index,
                note="Source is review evidence; correspondence to the compiled script is unverified.",
            )
        )
    report["sources"] = source_rows
    report["limitations"][
        0
    ] = "Import is read-only. Export creates a separate copy; native quests remain authoritative."
    report["warnings"].append(
        "Override folders, NWSync and external databases need administrator review; resource precedence is not simulated."
    )
    report["native_stores"], store_tags = module_merchants.stores(res)
    merchant_cache = {}
    rows = []
    # An explicit pilot scope keeps large worlds reviewable without changing
    # anything outside the selected areas. The full evidence report is retained.
    scope = config.get("area_scope", "")
    areas = {s.strip().lower() for s in scope.split(",") if s.strip()}
    if any(not RESREF.fullmatch(s) for s in areas):
        raise ValueError("Area scope must contain comma-separated area resrefs")
    extras = {
        s.strip().lower()
        for s in config.get("blueprint_scope", "").split(",")
        if s.strip()
    }
    if any(not RESREF.fullmatch(s) for s in extras):
        raise ValueError(
            "Blueprint scope must contain comma-separated creature resrefs"
        )
    characters = report["characters"]
    if areas:
        placed = [
            c
            for c in characters
            if c["kind"] == "placed" and c["source"].split(".")[0] in areas
        ]
        refs = {c["resref"] for c in placed} | extras
        characters = placed + [
            c for c in characters if c["kind"] == "blueprint" and c["resref"] in refs
        ]
        report["conversion_scope"] = dict(
            areas=sorted(areas), blueprints=sorted(refs), profiles=len(characters)
        )
        if not placed:
            raise ValueError("No placed characters found in the selected areas")
    area_nodes = {}
    for char in characters:
        key = char["source"]
        npc_id = (
            "mi_"
            + hashlib.sha256((report["module"]["sha256"] + key).encode()).hexdigest()[
                :8
            ]
        )
        blockers, conversion_issues = [], []
        resource_name = key.split(".")[0]
        if char["kind"] == "placed":
            match = re.fullmatch(r"([^.:]+)\.git/Creature List\[(\d+)\]", key)
            if not match:
                conversion_issues.append("Creature is not embedded in the module")
                node = {}
            else:
                area = match[1]
                if area not in area_nodes:
                    area_nodes[area] = gff(res.module.get(area, 2023))["Creature List"]
                node = area_nodes[area][int(match[2])]
        else:
            try:
                node = gff(res.module.get(resource_name, 2027))
            except (KeyError, ValueError):
                conversion_issues.append(
                    "External creature blueprint needs manual integration"
                )
                node = {}
        original = node.get("ScriptDialogue", "")
        if original not in ("", "nw_c2_default4"):
            blockers.append("Custom OnConversation script: " + original)
        if any(
            str(v.get("Name", "")).startswith(("rw_", "rwi_"))
            for v in node.get("VarTable", [])
        ):
            conversion_issues.append(
                "Existing Role Weaver binding: review manually to avoid double integration"
            )
        conversation = char["conversation"]
        eligibility = selector.classify(node, conversation, char["name"])
        doc = {}
        if conversation:
            try:
                raw, origin = res.get(conversation, 2029)
                doc = gff(raw)
                blockers.extend(dialogue_blockers(doc))
                if origin != conversation + ".dlg":
                    conversion_issues.append(
                        "Dialogue comes from an external resource; embed it in a working module copy first"
                    )
                if any(
                    "[unresolved text " in res.text(n.get("Text"))
                    for group in ("EntryList", "ReplyList")
                    for n in doc.get(group, [])
                ):
                    blockers.append("Dialogue has unresolved talk-table text")
            except (KeyError, ValueError):
                blockers.append("Dialogue could not be read")
                conversion_issues.append("Required dialogue unavailable")
        profile = dict(
            DEFAULT_NPC,
            id=npc_id,
            name=char["name"][:80],
            mode="paused",
            role="Resident of " + (char["area"] or report["module"]["name"]),
            personality="Use a grounded, setting-appropriate personality. Do not invent personal history as established fact.",
            voice="Natural, concise, in-character speech.",
            lore=char["description"][:6000],
            boundaries="Keep unrevealed quest branches secret. Use only observed dialogue, approved knowledge and player-specific memories. Quest choices and rewards remain in the original dialogue menus.",
        )
        merchant_key = (conversation, original)
        if merchant_key not in merchant_cache:
            merchant_cache[merchant_key] = module_merchants.detect(
                doc, original, res, store_tags
            )
        rows.append(
            dict(
                id=npc_id,
                source=key,
                name=char["name"],
                area=char.get("area", ""),
                kind=char["kind"],
                conversation=conversation,
                original_handler=original,
                enabled=not conversion_issues and eligibility["eligible"],
                eligibility=eligibility,
                mode="inherit",
                profile=profile,
                ai_only_blockers=sorted(set(blockers)),
                issues=conversion_issues,
                merchant=copy.deepcopy(merchant_cache[merchant_key]),
                area_scope=sorted(areas),
            )
        )
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Profile identity collision; no conversion created")
    review = dict(
        version=1,
        revision=1,
        module_sha256=report["module"]["sha256"],
        default_mode="both",
        npcs=rows,
        npc_filter=selector.rule,
        quests="original",
        note="Profile drafts contain descriptions only. Review dialogue evidence before adding knowledge; hidden branches are not automatically granted to NPCs.",
    )
    return report, review, details


def validate_review(value, previous):
    if not isinstance(value, dict) or value.get("revision") != previous["revision"]:
        raise ValueError("This review changed. Reload it before saving")
    mode = value.get("default_mode")
    if mode not in MODES:
        raise ValueError("Choose Original dialogue, AI conversations, or Both")
    incoming = value.get("npcs")
    if not isinstance(incoming, list) or len(incoming) != len(previous["npcs"]):
        raise ValueError("Keep the imported character identities")
    old = {row["id"]: row for row in previous["npcs"]}
    seen, rows = set(), []
    for row in incoming:
        if not isinstance(row, dict) or row.get("id") not in old or row["id"] in seen:
            raise ValueError("Unknown or duplicate character")
        seen.add(row["id"])
        base = old[row["id"]]
        if row.get("enabled") and not base.get("eligibility", {}).get("eligible", True):
            raise ValueError(base["name"] + ": excluded by the import selection rule")
        if type(row.get("enabled")) is not bool or row.get("mode") not in (
            *MODES,
            "inherit",
        ):
            raise ValueError("Invalid character settings")
        if row["enabled"] and base["issues"]:
            raise ValueError(
                base["name"] + ": resolve the reported conversion issues first"
            )
        effective = mode if row["mode"] == "inherit" else row["mode"]
        if row["enabled"] and effective == "ai" and base["ai_only_blockers"]:
            raise ValueError(
                base["name"]
                + ": AI-only would bypass native quest/dialogue logic. Use Both or Original dialogue. "
                + "; ".join(base["ai_only_blockers"])
            )
        supplied = row.get("profile")
        if not isinstance(supplied, dict):
            raise ValueError("Supply a character profile")
        profile = dict(base["profile"])
        for key in PROFILE_FIELDS:
            text = supplied.get(key)
            if not isinstance(text, str) or len(text) > (80 if key == "name" else 6000):
                raise ValueError("Invalid or oversized " + key)
            profile[key] = text
        if not profile["name"].strip():
            raise ValueError("Character name is required")
        merchant = dict(base.get("merchant", {}))
        if merchant:
            settings = module_merchants.config(
                row.get("merchant", merchant).get("settings")
            )
            expected = dict(merchant["settings"], enabled=settings["enabled"])
            if settings != expected or (
                settings["enabled"] and not merchant["verified"]
            ):
                raise ValueError(
                    "Use the verified native store mapping; custom stores require manual integration"
                )
            merchant["settings"] = settings
        rows.append(
            dict(
                base,
                enabled=row["enabled"],
                mode=row["mode"],
                profile=profile,
                **({"merchant": merchant} if merchant else {}),
            )
        )
    if sum(r["enabled"] for r in rows) > MAX_CONVERSION_PROFILES:
        raise ValueError(
            f"Select at most {MAX_CONVERSION_PROFILES:,} profiles per conversion"
        )
    return dict(
        previous, revision=previous["revision"] + 1, default_mode=mode, npcs=rows
    )
