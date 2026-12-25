"""Prepare a *new* Role Weaver data directory offline. Never edit a running instance."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent


def load(file):
    return json.loads(file.read_bytes())


def fingerprint(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def residents(lanterns, academy):
    result = []
    if lanterns:
        folder = HERE / "lanterns"
        result.append(
            {
                name: load(folder / (name + ".json"))
                for name in ("profiles", "locations", "policies")
            }
        )
    if academy:
        result.append(load(HERE / "academy.json"))
    return result


def install_residents(app, world, batches, place):
    from roleweaver.authoring import creature_build
    from roleweaver import actions

    ids = {p["id"] for p in app.store.list_npcs()}
    for batch in batches:
        for row in batch["profiles"]:
            key = row["id"]
            if key in ids:
                raise ValueError("Duplicate NPC ID " + key)
            ids.add(key)
            profile = app.store.save(row)
            if key in batch["policies"]:
                app.action_config["npcs"][key] = actions.policy(
                    batch["policies"][key], app.action_config["destinations"]
                )
            if place:
                home = batch["locations"][key]
                app.store.save_placement(
                    dict(
                        npc=key,
                        world=world,
                        session="new_instance",
                        source="dm_persistent",
                        tag="rw_temp_" + key,
                        resref="rw_base",
                        name=profile["name"],
                        creature=creature_build(profile),
                        dead=0,
                        home=home,
                        **home
                    )
                )


def seed(data, source, meta, academy, place):
    from roleweaver import backup
    from roleweaver.service import Service
    from roleweaver.module_jobs import write_json

    review = load(source / "review.json")
    if (
        review["scope_name"] != "world"
        or review["npc_filter"] != "dialogue_nonhostile"
        or review["module_sha256"] != meta["source_sha256"]
    ):
        raise ValueError("Wrong source module or review filter")
    if review["default_mode"] != "both":
        raise ValueError("Review must retain native dialogue")
    enabled = [n for n in review["npcs"] if n["enabled"]]
    if len(enabled) != meta["profiles"]:
        raise ValueError("Review has changed since the build")
    world = meta["world"]
    app = Service(
        data,
        dict(
            world_id=world,
            redis_prefix="roleweaver:" + world,
            provider="offline",
            placement_owner="world",
            allow_persistent_spawn=meta["dm_spawns"],
        ),
    )
    try:
        # No socket loop, provider request or production database access.
        ident = review["module_sha256"][:24]
        folder = app.module_imports.root / ident
        folder.mkdir()
        for name in ("report.json", "review.json", "script-analysis.json"):
            shutil.copyfile(source / name, folder / name)
        shutil.copyfile(source / "conversion" / "original.mod", folder / "source.mod")
        if fingerprint(folder / "source.mod") != meta["source_sha256"]:
            raise ValueError("The review and original module do not match")
        inputs = load(source / "inputs.json")
        for key in ("source_dir", "game_root"):
            inputs.pop(key, None)
        write_json(folder / "inputs.json", inputs)
        write_json(
            folder / "status.json",
            dict(
                id=ident,
                name="The Frozen North",
                state="complete",
                message="Generated from the matching TFN build",
                created=time.time(),
                updated=time.time(),
            ),
        )
        if app.module_imports.list()[0]["id"] != ident:
            raise ValueError("Seeded review missing from dashboard")
        result = app.module_imports.apply(ident, review["revision"])
        if result["profiles"] != len(enabled) or set(app.module_imports.registry) != {
            r["id"] for r in enabled
        }:
            raise ValueError("Incomplete module import")
        app.save_companion_enabled({"enabled": True})
        # Imported residents remain under normal on-demand slot management.
        areas = set(load(source / "verification.json")["scope"])
        for area, rule in load(HERE / "village.json").items():
            if area in areas:
                app.action_config["village_areas"][area] = rule
        batches = residents(meta["lanterns"], academy)
        if place and "acad_lobby" not in areas:
            raise ValueError("Check Academy placement coordinates for this revision")
        install_residents(app, world, batches, place)
        app.persist_actions()
        snapshot = app.backup_data()
        backup.validate(snapshot)
        if len(json.dumps(snapshot).encode()) > backup.LIMIT:
            raise ValueError("Seed exceeds the portable backup size limit")
        return dict(
            imported=len(enabled),
            additional=sum(len(b["profiles"]) for b in batches),
            placements=len(app.store.placements(world)),
            village_areas=len(app.action_config["village_areas"]),
        )
    finally:
        app.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("addon", "build", "data"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument(
        "--academy",
        action="store_true",
        help="Include Picka and Professor Quibble Quillington",
    )
    p.add_argument(
        "--place",
        action="store_true",
        help="Start the selected extra characters in the Academy",
    )
    args = p.parse_args()
    if args.data.exists() or args.data.is_symlink():
        p.error("Choose a new data directory. Never use this on existing saves.")
    sys.path.insert(0, str(args.addon.resolve()))
    meta = load(args.build / "build.json")
    if args.place and not meta["dm_spawns"]:
        p.error("--place requires a module built with --dm-spawns")
    if fingerprint(args.build / "TFN-RoleWeaver.mod") != meta["module_sha256"]:
        p.error("The converted module does not match build.json")
    source = args.build / "conversion"
    if fingerprint(source / "review.json") != meta["review_sha256"]:
        p.error("The review does not match build.json")
    args.data.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.data.parent) as scratch:
        staged = Path(scratch) / "data"
        staged.mkdir(mode=0o700)
        summary = seed(staged, source, meta, args.academy, args.place)
        if args.data.exists():
            raise FileExistsError(args.data)
        staged.rename(args.data)
    print("New offline instance data", summary)


if __name__ == "__main__":
    main()
