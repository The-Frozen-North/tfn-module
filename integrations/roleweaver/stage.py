"""Create a disposable native build from the TFN source tree and matching NWNX headers."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


def check_headers(repo, includes):
    src = repo / "src"
    # Overlay the official NWNX include set, retaining TFN's legacy includes
    # that have no replacement. The converter rejects legacy ABI in bytecode.
    names = sorted(p.name for p in includes.glob("nwnx_*.nss"))
    required = {p.name for p in (src / "nss").glob("nwnx_*.nss")}
    required.difference_update(
        {"nwnx_lua.nss", "nwnx_regex.nss", "nwnx_spellcheck.nss"}
    )
    required.update({"nwscript.nss", "nwnx_core.nss"})
    missing = sorted(name for name in required if not (includes / name).is_file())
    if not names or missing:
        raise ValueError("Check NWNX and nwscript.nss headers: " + str(missing))
    return names


def stage(repo, includes, out):
    names = check_headers(repo, includes)
    src = repo / "src"
    if any(
        out == folder or folder in out.parents
        for folder in (src, repo / "nwn-base-scripts", includes)
    ):
        raise ValueError("Build directory must be outside the source and include trees")
    out.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(repo / "nasher.cfg", out / "nasher.cfg")
    for folder in ("src", "nwn-base-scripts"):
        shutil.copytree(repo / folder, out / folder)
    # The stock nwscript declarations predate NWNXCall and NWNXPushInt.
    # Point the staged compiler at the server-matched declarations.
    shutil.copyfile(includes / "nwscript.nss", out / "nwn-base-scripts/nwscript.nss")
    for name in names:
        shutil.copyfile(includes / name, out / "src/nss" / name)
    print("Staged", len(names), "matching NWNX headers", flush=True)


def tool_paths(repo):
    win = os.name == "nt"
    if not win and not sys.platform.startswith("linux"):
        raise ValueError("Use stage.py --stage-only and local tools on this platform")
    tools = repo / "tools" / ("win" if win else "linux")
    suffix = ".exe" if win else ""
    utils = tools / ("neverwinter64" if win else "neverwinter")
    nasher = tools / "nasher" / ("nasher" + suffix)
    compiler = tools / "nwnsc" / ("nwnsc" + suffix)
    return (
        nasher,
        compiler,
        {name: utils / f"nwn_{name}{suffix}" for name in ("erf", "gff", "tlk")},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", type=Path, default=Path(__file__).resolve().parents[2]
    )
    parser.add_argument("--includes", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--stage-only",
        action="store_true",
        help="Use your own Nasher pack command afterwards",
    )
    args = parser.parse_args()
    repo, includes, out = [p.resolve() for p in (args.repo, args.includes, args.output)]
    stage(repo, includes, out)
    if args.stage_only:
        return
    nasher, compiler, utilities = tool_paths(repo)
    options = [f"--{name}Util:{tool}" for name, tool in utilities.items()]
    (out / ".build/modules").mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(nasher),
            "pack",
            "mod",
            *options,
            "--nssCompiler:" + str(compiler),
            '--nssFlags:-oe -i "' + str(out / "nwn-base-scripts") + '"',
            "--no",
        ],
        cwd=out,
        check=True,
    )
    if not (out / ".build/modules/TFN.mod").is_file():
        raise ValueError("Nasher did not produce a module")


if __name__ == "__main__":
    main()
