"""Builds the dev server module with only the areas you need.

NWN loads every area in the module before on_mod_load runs. A dev server on the
full module spends most of its start-up time there. This tool adds a temporary
`dev` target to nasher.cfg that packs every script and blueprint, the entry
area, all system areas (the ones starting with `_`) and the areas you name. The
rest of the areas are left out.

    python tools/dev_module.py dock core
    python tools/dev_module.py           # reuse the last selection

The selection is saved in .build/dev-module/areas.txt. Build the full module
again afterwards, in the control panel or with linux_nasher_install.sh.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
NASHER_CFG = ROOT / "nasher.cfg"
NASHER_DIR = ROOT / ".nasher"
AREAS_FILE = ROOT / ".build" / "dev-module" / "areas.txt"
MODULE_OUT = ROOT / ".build" / "modules" / "TFN.mod"
WIN = sys.platform == "win32"
EXE = ".exe" if WIN else ""


def tools_dir():
    if WIN:
        return ROOT / "tools" / "win"
    if sys.platform == "darwin":
        return ROOT / "tools" / "macos_arm64"
    return ROOT / "tools" / "linux"


def area_names(pattern="*.are.json"):
    suffix = ".are.json"
    return sorted(p.name[:-len(suffix)] for p in (SRC / "are").glob(pattern))


def entry_area():
    module = json.loads((SRC / "ifo" / "module.ifo.json").read_text(encoding="utf-8"))
    return module["Mod_Entry_Area"]["value"]


def chosen_areas(requested):
    known = set(area_names())
    unknown = sorted(set(requested) - known)
    if unknown:
        raise SystemExit("no such area: " + ", ".join(unknown))
    return sorted(set(requested) | set(area_names("_*.are.json")) | {entry_area()})


def saved_selection():
    if not AREAS_FILE.exists():
        return []
    return [line.strip().lower() for line in AREAS_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]


def save_selection(areas):
    AREAS_FILE.parent.mkdir(parents=True, exist_ok=True)
    AREAS_FILE.write_text("\n".join(areas) + "\n", encoding="utf-8")


def dev_target(areas):
    lines = [
        "[Target]",
        'name = "dev"',
        'file = ".build/modules/TFN.mod"',
        'description = ""',
        "",
        "  [target.sources]",
    ]
    if any(SRC.glob("*.json")):
        lines.append('  include = "src/*.json"')
    for folder in sorted(p for p in SRC.iterdir() if p.is_dir()):
        if folder.name in ("are", "git", "gic"):
            continue
        if folder.name == "nss":
            lines.append('  include = "src/nss/**/*.nss"')
        else:
            lines.append(f'  include = "src/{folder.name}/**/*.json"')
    for area in areas:
        lines.append(f'  include = "src/are/{area}.are.json"')
        lines.append(f'  include = "src/git/{area}.git.json"')
        lines.append(f'  include = "src/gic/{area}.gic.json"')
    return "\n".join(lines) + "\n"


def seed_dev_cache(areas):
    """Let the first dev build reuse the last full build's compiled scripts."""
    manifest = NASHER_DIR / "dev.json"
    cache = NASHER_DIR / "cache" / "dev"
    if manifest.exists() and cache.exists():
        return
    manifest.unlink(missing_ok=True)
    if cache.exists():
        shutil.rmtree(cache)
    area_files = {f"{area}{ext}" for area in areas for ext in (".are", ".git", ".gic")}
    for source in ("mod", "test"):
        source_manifest = NASHER_DIR / f"{source}.json"
        source_cache = NASHER_DIR / "cache" / source
        if not (source_manifest.exists() and source_cache.exists()):
            continue
        shutil.copy2(source_manifest, manifest)
        cache.mkdir(parents=True)
        for path in source_cache.iterdir():
            # Area files for areas the dev module leaves out are not copied, so
            # the first build does not have to sync and recompile everything.
            if path.suffix in (".are", ".git", ".gic") and path.name not in area_files:
                continue
            if path.is_file():
                shutil.copy2(path, cache / path.name)
        print(f"Seeded the dev build cache from the {source} target.")
        return


def build():
    tools = tools_dir()
    nwn = tools / ("neverwinter64" if WIN else "neverwinter")
    command = [
        str(tools / "nasher" / f"nasher{EXE}"),
        "pack", "dev", "--yes", "--no-color",
        f"--erfUtil:{nwn / f'nwn_erf{EXE}'}",
        f"--gffUtil:{nwn / f'nwn_gff{EXE}'}",
        f"--tlkUtil:{nwn / f'nwn_tlk{EXE}'}",
        f"--nssCompiler:{tools / 'nwnsc' / f'nwnsc{EXE}'}",
        f"--nssFlags:-oe -i {ROOT / 'nwn-base-scripts'}",
    ]
    # nasher skips packing when its own cache says nothing changed, even if the
    # output file is currently a full module. Remove it so the pack always runs.
    MODULE_OUT.parent.mkdir(parents=True, exist_ok=True)
    MODULE_OUT.unlink(missing_ok=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("areas", nargs="*", help="area resrefs to include. Leave empty to reuse the last selection")
    args = parser.parse_args()

    requested = [area.strip().lower() for area in args.areas if area.strip()]
    if requested:
        save_selection(requested)
    else:
        requested = saved_selection()
    areas = chosen_areas(requested)

    original = NASHER_CFG.read_bytes()
    text = original.decode("utf-8")
    if re.search(r'(?im)^\s*name\s*=\s*"dev"\s*$', text):
        raise SystemExit('nasher.cfg already has a target named "dev"')
    newline = "\r\n" if "\r\n" in text else "\n"
    target = dev_target(areas).replace("\n", newline)
    updated = text.rstrip("\r\n") + newline * 2 + target
    updated_bytes = updated.encode("utf-8")

    print(f"Building dev module with {len(areas)} areas: {', '.join(areas)}", flush=True)
    seed_dev_cache(areas)
    try:
        NASHER_CFG.write_bytes(updated_bytes)
        try:
            build()
        except subprocess.CalledProcessError as error:
            print("\nDev module build failed.", file=sys.stderr)
            return error.returncode or 1
    finally:
        if NASHER_CFG.read_bytes() == updated_bytes:
            NASHER_CFG.write_bytes(original)
        else:
            print("nasher.cfg changed while building, so it was not restored.", file=sys.stderr)

    print("\nBuilt .build/modules/TFN.mod. Start it as usual.")
    print("To go back to the full module, build it in the control panel or run linux_nasher_install.sh.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
