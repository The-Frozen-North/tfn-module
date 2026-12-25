"""Build an optional TFN module in a fresh directory, without changing either checkout."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
LANTERNS = HERE / "lanterns"
LOOT = ("treas_locked", "treas_fopen", "treas_open")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf8")


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Check for an incompatible bridge revision near {before!r}")
    return text.replace(before, after)


def patch_bridge(bridge, lanterns, legacy):
    """Apply the TFN changes only to the temporary build inputs."""
    init = bridge / "rw_init.nss"
    marker = '    SetLocalInt(m, "rw_started", 1);'
    source = init.read_text(encoding="utf8")
    if "rw_party_use_" in source:
        raise ValueError("Bridge already contains personal-loot approvals")
    body = replace_once(
        source,
        marker,
        marker
        + "".join(f'\n    SetLocalInt(m,"rw_party_use_{name}",1);' for name in LOOT),
    )
    init.write_text(body, encoding="utf8", newline="\n")
    if not lanterns:
        return
    tick = bridge / "rw_tick.nss"
    body = tick.read_text(encoding="utf8")
    trigger = '                    ok = RWFind(RWS(cmd, "npc")) == npc;'
    body = replace_once(
        body,
        trigger,
        trigger
        + '\n                    if(ok && GetStringLeft(RWS(cmd,"npc"),3)=="wl_")ExecuteScript("wl_arrival",npc);',
    )
    restore = "cmd"
    if legacy:
        # Only the original deployment had persistent recruits saved before
        # the game tracked their homes. Never move new worlds' saved NPCs.
        marker = "// Each delayed job has a separate NWScript instruction budget."
        body = replace_once(
            body,
            marker,
            (LANTERNS / "legacy_home.nss").read_text(encoding="ascii") + "\n" + marker,
        )
        restore = "WLRestoreHome(cmd)"
    body = replace_once(
        body,
        "            ok = RWRestore(cmd);",
        "        {\n            ok = RWRestore(" + restore + ");\n"
        '            if(ok && GetStringLeft(RWS(cmd,"npc"),3)=="wl_")ExecuteScript("wl_arrival",RWFind(RWS(cmd,"npc")));\n        }',
    )
    tick.write_text(body, encoding="utf8", newline="\n")
    for script in ("wl_verse.nss", "wl_arrival.nss"):
        shutil.copyfile(LANTERNS / script, bridge / script)


def start(args):
    sys.path.insert(0, str(args.addon / "tools"))
    from tools import build_frozen_north_test as tfn

    # The upstream adapter has an Academy default and its own test world ID.
    # Override these in this process only. It reads source from TFN and
    # generates selected dialogue wrappers, profiles and area binding tables.
    base = args.output / "inputs"
    for rel in ("bridge", "assets", "integrations/frozen-north"):
        shutil.copytree(
            args.addon / rel,
            base / rel,
            ignore=shutil.ignore_patterns("*.ncs", "*.ndb"),
        )
    patch_bridge(base / "bridge", args.lanterns, args.legacy_homes)
    tfn.ROOT = base
    tfn.WORLD = args.world
    tfn.build(
        argparse.Namespace(
            repo=args.repo,
            output=args.output / "conversion",
            compiler=args.compiler,
            runtime=args.runtime,
            includes=args.includes,
            resume=False,
            scope="world",
            npc_filter="dialogue_nonhostile",
        )
    )


def options():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--repo",
        type=Path,
        default=HERE.parents[1],
        help="TFN source checkout with .build/modules/TFN.mod",
    )
    for arg in ("addon", "runtime", "includes", "compiler", "output"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--world", required=True)
    p.add_argument(
        "--lanterns",
        action="store_true",
        help="Include the six Winter Lanterns' equipment scripts",
    )
    p.add_argument(
        "--legacy-homes",
        action="store_true",
        help="Include the one-time repair for the initial six pre-home placements",
    )
    p.add_argument(
        "--dm-spawns",
        action="store_true",
        help="Enable DM temporary and persistent spawn hooks",
    )
    p.add_argument(
        "--translate",
        action="store_true",
        help="Prepare verified original dialogue links for RWTranslation",
    )
    p.add_argument(
        "--replay-addon",
        type=Path,
        help="Optional original v1.1.0 source for historical dialogue bytecode only",
    )
    p.add_argument("--jobs", type=int, choices=range(1, 9), default=4)
    args = p.parse_args()
    if args.replay_addon:
        args.replay_addon = args.replay_addon.resolve()
        if not (args.replay_addon / "bridge/rw_import.nss").is_file():
            p.error("Supply the v1.1.0 checkout root")
        if not (
            args.world == "rwfrozennorth"
            and args.lanterns
            and args.legacy_homes
            and args.dm_spawns
            and args.translate
        ):
            p.error("Replay needs all historical options. See the reproduction guide.")
    if args.legacy_homes and not args.lanterns:
        p.error("--legacy-homes requires --lanterns")
    if not re.fullmatch("[a-z][a-z0-9_]{0,23}", args.world):
        p.error(
            "Use a lowercase world ID starting with a letter, up to 24 letters, digits or underscores"
        )
    for key in ("repo", "addon", "runtime", "includes", "compiler", "output"):
        setattr(args, key, getattr(args, key).expanduser().resolve())
    for path in (
        args.repo / ".build/modules/TFN.mod",
        args.addon / "tools/build_frozen_north_test.py",
        args.compiler,
        args.includes / "nwscript.nss",
    ):
        if not path.is_file():
            p.error("Missing input " + str(path))
    if (
        args.replay_addon
        and sha(args.repo / ".build/modules/TFN.mod")
        != json.loads((HERE / "reference.json").read_bytes())["source_sha256"]
    ):
        p.error(
            "Historical replay requires the exact native module from the original conversion. Omit --replay-addon for a new build."
        )
    if not (args.runtime / "data").is_dir():
        p.error("Supply the NWN:EE installation root")
    if args.output.exists():
        p.error("Choose a fresh output directory")
    return args


def historical_dialogues(args, folder):
    """Replay the old compiler inputs without taking a single live binary."""
    from translate import compile_scripts

    dest = args.output / "historical"
    dest.mkdir()
    for script in (args.replay_addon / "bridge").glob("*.nss"):
        shutil.copyfile(script, dest / script.name)
    shutil.copyfile(folder / "bridge/rw_settings.nss", dest / "rw_settings.nss")
    manifest = json.loads((folder / "conversion/manifest.json").read_bytes())
    for name, digest in manifest["wrapper_sha256"].items():
        script = folder / "conversion/scripts" / (name + ".nss")
        if sha(script) != digest:
            raise ValueError("Dialogue source changed during build")
        shutil.copyfile(script, dest / script.name)
    return compile_scripts(args, dest, sorted(manifest["wrapper_sha256"]))


def replay_archive(original, current, target, changes, translated):
    """Reproduce the order of the historical patches for checksum comparisons."""
    from roleweaver.module_export import pack
    from roleweaver.module_reader.analysis_formats import Archive

    original_index = Archive(original).index
    late = [
        (k, 2010)
        for k in (
            "rw_item_ai",
            "rw_party_evt",
            "wl_arrival",
            "wl_verse",
            "rw_orders",
            "rw_party_death",
        )
    ]
    # On the original Windows build new bridge scripts were added alphabetically.
    generated = sorted(
        (
            k
            for k in current.index
            if k not in original_index
            and k[1] == 2010
            and not k[0].startswith("rwi_")
            and k not in late
        ),
        key=lambda k: k[0].upper(),
    )
    assets = [
        ("rw_base", 2027),
        ("rw_shop", 2051),
        ("rw_tr_demo", 2029),
        ("rw_tr_guide", 2027),
    ]
    imports = sorted(
        k
        for k in current.index
        if k not in original_index and k not in assets and k[1] == 2029
    )
    imports += sorted(
        k for k in current.index if k not in original_index and k[0].startswith("rwi_")
    )
    series = imports + generated + assets + sorted(translated) + late
    if (
        len(set(series)) != len(series)
        or set(series)
        != (current.index.keys() | changes.keys()) - original_index.keys()
    ):
        raise ValueError("Unexpected resource set for reference build")
    # Retain native resources via the packer's streaming path.
    patched = dict(changes)
    for key in current.index.keys() & original_index.keys():
        if key[1] in (2014, 2012, 2023, 2027, 2029) and key not in patched:
            patched[key] = current.get(*key)
    merged = {k: v for k, v in patched.items() if k in original_index}
    with current.path.open("rb") as src:
        for key in series:
            if key in patched:
                merged[key] = patched[key]
            else:
                off, size = current.index[key]
                src.seek(off)
                merged[key] = src.read(size)
    pack(original, target, merged)


def finish(args):
    from roleweaver.module_reader.analysis_formats import Archive
    from roleweaver.module_reader.gff_writer import read, write
    from roleweaver.module_export import pack, set_local
    from translate import compile_scripts, translate

    folder = args.output / "conversion"
    report = json.loads((folder / "verification.json").read_bytes())
    original = args.repo / ".build/modules/TFN.mod"
    module = (
        folder / "rw_tfn_academy.mod"
    )  # Historical adapter filename, even for full-world builds.
    if (
        report["scope_name"] != "world"
        or report["npc_filter"] != "dialogue_nonhostile"
        or sha(original) != report["source_sha256"]
        or sha(module) != report["output_sha256"]
    ):
        raise ValueError("Source or adapter output changed")
    archive = Archive(module)
    changes = {}
    if args.dm_spawns:
        signature, ifo = read(archive.get("module", 2014))
        for flag in ("rw_allow_dm_spawn", "rw_allow_persistent_spawn"):
            set_local(ifo[1], flag, 1, kind=1)
        changes["module", 2014] = write(signature, ifo)
    if args.lanterns:
        names = ["wl_arrival", "wl_verse"]
        if any(
            (name, kind) in archive.index for name in names for kind in (2009, 2010)
        ):
            raise ValueError("Lantern script conflicts with a native resource")
        changes.update(compile_scripts(args, folder / "bridge", names))
    stats = {}
    translated = set()
    if args.translate:
        added, stats = translate(args, module, archive)
        translated = {k for k in added if k[1] == 2010}
        changes.update(added)
        del added
    target = args.output / "TFN-RoleWeaver.mod"
    if args.replay_addon:
        changes.update(historical_dialogues(args, folder))
        replay_archive(original, archive, target, changes, translated)
    else:
        pack(module, target, changes)
    result = Archive(target)
    if set(result.index) != archive.index.keys() | changes.keys():
        raise ValueError("Resource list changed unexpectedly")
    with module.open("rb") as old, target.open("rb") as new:
        for key, (pos, size) in result.index.items():
            new.seek(pos)
            if key in changes:
                expected = changes[key]
            else:
                start, length = archive.index[key]
                old.seek(start)
                expected = old.read(length)
            if new.read(size) != expected:
                raise ValueError(f"Final verification failed on {key}")
    summary = dict(
        world=args.world,
        redis_prefix="roleweaver:" + args.world,
        dm_spawns=args.dm_spawns,
        lanterns=args.lanterns,
        legacy_homes=args.legacy_homes,
        translation=stats,
        profiles=report["profiles"],
        placed=report["placed_npcs"],
        merchants=report["merchants"],
        areas=len(report["scope"]),
        native_resources_preserved=report["native_resources_preserved"],
        resources=len(result.index),
        source_sha256=report["source_sha256"],
        review_sha256=sha(folder / "review.json"),
        module_sha256=sha(target),
        historical_dialogues=bool(args.replay_addon),
    )
    if args.replay_addon:
        expected = json.loads((HERE / "reference.json").read_bytes())
        if any(summary[k] != v for k, v in expected.items()):
            raise ValueError(
                f"Historical build differs from reference. Check inputs and compiler. Got {summary}"
            )
    save(args.output / "build.json", summary)
    print("Verified", target, summary, flush=True)


def main():
    args = options()
    sys.path.insert(0, str(args.addon))
    args.output.mkdir(parents=True, exist_ok=False, mode=0o700)
    start(args)
    finish(args)


if __name__ == "__main__":
    main()
