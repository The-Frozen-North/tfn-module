"""Build a separate Role Weaver world and prepare fresh offline service data."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
from datetime import datetime

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ADDON = "https://github.com/RoleWeaverInfo/roleweaver-server.git"
REVISION = "97718a5047fe75ead56fde53753e6aa4af88b83e"


def options():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--runtime",
        default=os.getenv("NWN_ROOT"),
        help="NWN:EE root with data/ (NWN_ROOT)",
    )
    p.add_argument(
        "--includes",
        default=os.getenv("NWNX_HEADERS"),
        help="NWNX header directory (NWNX_HEADERS)",
    )
    p.add_argument(
        "--addon",
        type=Path,
        help="local Git repository containing the pinned Add-on commit, for offline builds",
    )
    p.add_argument(
        "--output",
        type=Path,
        help="new directory outside TFN (default ~/TFNBuild/<world>-<timestamp>)",
    )
    p.add_argument(
        "--world",
        default="tfn_staging",
        help="unique lowercase world ID (default tfn_staging)",
    )
    p.add_argument(
        "--check",
        action="store_true",
        help="only check local prerequisites, without downloading or building",
    )
    p.add_argument(
        "--lanterns",
        action="store_true",
        help="include six recruitable adventurers and gear",
    )
    p.add_argument(
        "--academy", action="store_true", help="include Picka and Professor Quillington"
    )
    p.add_argument(
        "--dm-spawns",
        action="store_true",
        help="enable temporary and persistent DM spawning",
    )
    p.add_argument(
        "--place",
        action="store_true",
        help="place the selected extra residents in the Academy (requires --dm-spawns)",
    )
    p.add_argument(
        "--translate",
        action="store_true",
        help="prepare dialogue for the optional RWTranslation plugin",
    )
    p.add_argument(
        "--jobs",
        type=int,
        choices=range(1, 9),
        default=4,
        help="parallel jobs for supplemental scripts",
    )
    args = p.parse_args()
    if not re.fullmatch("[a-z][a-z0-9_]{0,23}", args.world):
        p.error(
            "--world must start with a letter and use 1-24 lowercase letters, digits or underscores"
        )
    if args.place and not (args.dm_spawns and (args.lanterns or args.academy)):
        p.error(
            "--place requires --dm-spawns and at least one of --lanterns or --academy"
        )
    for field, label in (
        ("runtime", "NWN:EE installation"),
        ("includes", "NWNX headers"),
    ):
        value = getattr(args, field)
        if not value and sys.stdin.isatty():
            value = input(label + " directory: ").strip().strip('"')
        if not value:
            p.error("supply --" + field)
        setattr(args, field, Path(value).expanduser().resolve())
    if args.addon:
        args.addon = args.addon.expanduser().resolve()
    if not args.output:
        name = args.world + datetime.now().strftime("-%Y%m%d-%H%M%S")
        args.output = Path.home() / "TFNBuild" / name
    args.output = args.output.expanduser().absolute()
    if args.output.exists() or args.output.is_symlink():
        p.error("choose a new --output directory. Existing builds are never replaced")
    args.output = args.output.resolve()
    for source in (ROOT, args.runtime, args.includes, args.addon):
        if source and args.output.is_relative_to(source):
            p.error("keep --output outside " + str(source))
    if any(";" in str(path) for path in (args.output, args.includes)):
        p.error("the NWScript compiler cannot use semicolons in include paths")
    return args


def check_runtime(root):
    # The adapter can continue without a talk table, silently losing NPC memories.
    for name in ("nwn_base.key", "nwn_retail.key"):
        path = root / "data" / name
        if not path.is_file():
            raise ValueError("Check --runtime. Missing " + str(path))
        with path.open("rb") as stream:
            if stream.read(8) != b"KEY V1  ":
                raise ValueError("Invalid game resource index: " + str(path))
    for name in ("lang/en/data/dialog.tlk", "data/dialog.tlk", "dialog.tlk"):
        table = root / name
        if table.is_file():
            with table.open("rb") as stream:
                head = stream.read(20)
            if len(head) == 20 and head[:8] == b"TLK V3.0":
                count, offset = struct.unpack_from("<II", head, 12)
                if count and 20 + 40 * count <= offset <= table.stat().st_size:
                    return
            raise ValueError("Invalid game dialogue table: " + str(table))
    raise ValueError(
        "Missing dialog.tlk. Include lang/en/data with the game files so the converter can read dialogue."
    )


def preflight(args):
    import stage

    if not shutil.which("git"):
        raise ValueError("Install Git and put it on PATH")
    check_runtime(args.runtime)
    stage.check_headers(ROOT, args.includes)
    declarations = (args.includes / "nwscript.nss").read_bytes()
    if not all(
        re.search(rb"\bvoid\s+" + name + rb"\s*\(", declarations)
        for name in (b"NWNXCall", b"NWNXPushInt")
    ):
        raise ValueError(
            "The supplied nwscript.nss is missing NWNXCall or NWNXPushInt. Use matching NWNX headers."
        )
    nasher, compiler, utils = stage.tool_paths(ROOT)
    for path in (nasher, compiler, *utils.values()):
        if not path.is_file() or not os.access(path, os.X_OK):
            raise ValueError("Missing or non-executable TFN tool: " + str(path))
    if sys.platform.startswith("linux"):
        import ctypes

        try:
            ctypes.CDLL("libsqlite3.so.0")
        except OSError as exc:
            raise ValueError(
                "TFN tools require the SQLite runtime (libsqlite3-0 on Ubuntu)"
            ) from exc
    if args.addon:
        if (
            not args.addon.is_dir()
            or subprocess.run(
                [
                    "git",
                    "-C",
                    str(args.addon),
                    "cat-file",
                    "-e",
                    REVISION + "^{commit}",
                ],
                capture_output=True,
            ).returncode
        ):
            raise ValueError("Supply an Add-on Git repository containing " + REVISION)
    return compiler


def checkout(folder, source):
    # Build from the same immutable revision online and offline. Never change the user's checkout.
    folder.mkdir()
    git = ["git", "-C", str(folder)]
    subprocess.run(git + ["init", "--quiet"], check=True)
    subprocess.run(
        git + ["fetch", "--quiet", "--no-tags", "--depth=1", str(source), REVISION],
        check=True,
    )
    subprocess.run(git + ["checkout", "--quiet", "--detach", REVISION], check=True)
    if (
        subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
        != REVISION
    ):
        raise ValueError("Unexpected Add-on version")


def task(script, *params):
    command = [sys.executable, "-B", "-u", str(HERE / script)] + list(map(str, params))
    bindings = 0
    with subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    ) as proc:
        for line in proc.stdout:
            if line.startswith("Preparing dialogue: "):
                continue
            if line.startswith("Compiling rtb_"):
                bindings += 1
                if bindings == 1 or bindings % 100 == 0:
                    print("Compiling area bindings:", bindings, flush=True)
                continue
            # Leave diagnostics intact, but sample the converter's per-resource output.
            match = re.match(
                r"(?:Compiled wrapper |Analysing compiled script |Reading resources )(\d+)(?:\s*/\s*(\d+))?",
                line,
            )
            if match:
                count = int(match[1])
                step = (count - 1) % 750 if line.startswith("Reading") else count % 250
                if step and count != 1 and match[1] != match[2]:
                    continue
            print(line, end="", flush=True)
    if proc.returncode:
        raise ValueError(f"{script} failed (exit {proc.returncode})")


def configure(addon, converted, instance):
    meta = json.loads((converted / "build.json").read_bytes())
    settings = json.loads((addon / "config.example.json").read_bytes())
    settings.update(
        provider="offline",
        world_id=meta["world"],
        world_name=meta["world"],
        redis_prefix=meta["redis_prefix"],
        placement_owner="world",
        allow_dm_spawn=meta["dm_spawns"],
        allow_persistent_spawn=meta["dm_spawns"],
    )
    with (instance / "config.json").open("x", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
        f.write("\n")
    print(
        f"Verified {meta['areas']} areas, {meta['profiles']} converted NPCs and {meta['merchants']} merchants."
    )


def run(args, compiler):
    work = args.output
    native, addon = work / "native", work / "addon"
    converted, instance = work / "converted", work / "instance"
    work.mkdir(mode=0o700, parents=True, exist_ok=False)
    print("Build directory:", work)
    print("[1/5] Preparing Role Weaver", REVISION, "from", args.addon or ADDON)
    checkout(addon, args.addon or ADDON)
    print(
        "[2/5] Packing native TFN in a separate directory. The cache and compilation steps can take several minutes."
    )
    task("stage.py", "--includes", args.includes, "--output", native)
    print("[3/5] Converting the world and compiling NPC and dialogue scripts")
    flags = [
        flag
        for flag, enabled in (
            ("--lanterns", args.lanterns),
            ("--dm-spawns", args.dm_spawns),
            ("--translate", args.translate),
        )
        if enabled
    ]
    task(
        "build.py",
        "--repo",
        native,
        "--addon",
        addon,
        "--runtime",
        args.runtime,
        "--includes",
        args.includes,
        "--compiler",
        compiler,
        "--world",
        args.world,
        "--output",
        converted,
        "--jobs",
        args.jobs,
        *flags,
    )
    print("[4/5] Checking the converted module and profiles")
    task("checks.py", "--addon", addon, "--build", converted)
    print("[5/5] Preparing a new offline service instance")
    flags = [
        flag
        for flag, enabled in (("--academy", args.academy), ("--place", args.place))
        if enabled
    ]
    task(
        "seed.py",
        "--addon",
        addon,
        "--build",
        converted,
        "--data",
        instance / "data",
        *flags,
    )
    configure(addon, converted, instance)
    print("Module:", converted / "TFN-RoleWeaver.mod")
    print("Private service directory:", instance)
    print(
        "Setup complete. No services were started. See integrations/roleweaver/README.md for deployment."
    )


def main():
    if sys.version_info < (3, 12):
        sys.exit("Python 3.12 or newer is required. Set RW_PYTHON to its executable.")
    args = options()
    os.environ.update(
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
        NWN_ROOT=str(args.runtime),
        GIT_TERMINAL_PROMPT="0",
    )
    try:
        compiler = preflight(args)
        print("Local prerequisites checked.")
        if not args.check:
            run(args, compiler)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit("Role Weaver build stopped: " + str(exc))


if __name__ == "__main__":
    main()
