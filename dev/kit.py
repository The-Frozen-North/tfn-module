"""Runs the dev server with cheats, and controls it from the command line.

    python dev/kit.py start [--ai]       start the dev server with the devkit (--ai adds Role Weaver)
    python dev/kit.py push [script ...]  compile scripts onto the running server. No names: everything changed
    python dev/kit.py do tp core         any /dev command. `do help` lists them
    python dev/kit.py run file.nss       compile and run a script of your own, and print what it reports
    python dev/kit.py run -e "Out(GetName(oPC));"
    python dev/kit.py log [text]         the server log, or only lines with that text
    python dev/kit.py stop

Everything prints what happened and exits with 1 when it failed. See dev/README.md.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "control_panel"))
import config  # noqa: E402
import core  # noqa: E402

KIT = Path(__file__).resolve().parent / "nss"
NSS = ROOT / "src" / "nss"
REQUEST = core.DEVELOPMENT / "devkit_req.txt"
LOG = core.BUILD / "logs" / "nwserverLog1.txt"
FILES = ["docker-compose-dev.yml", "docker-compose-devkit.yml"]
SERVICE = "tfn-server-dev"
AI = "../docker-compose-roleweaver.yml"
RUN_HEADER = """#include "devkit_inc"
void Out(string sText)
{
    string sOld = GetLocalString(GetModule(), "devkit_out");
    SetLocalString(GetModule(), "devkit_out", sOld + (sOld == "" ? "" : "\\n") + sText);
}
"""


def job():
    return core.Job(lambda line: print(line, flush=True))


def container():
    return core.container(core.BUILD, FILES[0], SERVICE)


def server_log():
    r = subprocess.run([core.docker(), "logs", container()], capture_output=True, encoding="utf-8", errors="replace")
    return [core.plain(line) for line in (r.stdout + r.stderr).splitlines()]


def compile_kit(j):
    for path in sorted(KIT.glob("devkit_*.nss")):
        if path.stem not in ("devkit_inc", "devkit_lock"):
            core.compile_script(j, path.stem, source=KIT)


def allowed_keys():
    """Public CD keys from .env. They stay out of git."""
    path = ROOT / ".env"
    text = (config.get_env(config.read(path), "TFN_DEVKIT_CDKEYS") if path.exists() else "") or ""
    keys = [k.strip().upper() for k in text.split(",") if k.strip()]
    if not keys or not all(re.fullmatch(r"[A-Z0-9]{8}", k) for k in keys):
        raise core.Problem("Put your public CD key in .env first, like TFN_DEVKIT_CDKEYS=ABCD1234. "
                           "Use commas for more than one. Nobody else can use the devkit.")
    return ",".join(keys)


def start(ai):
    j, keys = job(), allowed_keys()
    if not core.module_state():
        raise core.Problem("There's no module yet. Build one in the control panel, or run: python tools/dev_module.py core")
    core.need_free_port(core.need_docker())
    core.stop_dev(j)
    core.prepare_dev(j)
    text = config.set_compose(config.read(ROOT / FILES[1]), "TFN_DEVKIT_CDKEYS", keys)
    config.write(core.BUILD / FILES[1], text)
    REQUEST.unlink(missing_ok=True)
    compile_kit(j)
    extra = ["-f", FILES[1]] + (["-f", AI] if ai else [])
    print("Starting the dev server with the devkit" + (" and Role Weaver" if ai else ""))
    core.compose(j, core.BUILD, FILES[0], *extra, "up", "-d")
    print("Ready " + core.wait_until_ready(j, core.BUILD, FILES[0], SERVICE))
    print(f"The devkit is {ask('ping')}, for {keys}")


def ask(line, timeout=20):
    """Send one request to devkit_tick and wait for its answer in the log."""
    number = uuid.uuid4().hex[:12]
    start = LOG.stat().st_size if LOG.exists() else 0
    part = REQUEST.with_suffix(".part")
    part.write_text(f"{number}\n{line}", encoding="latin-1", errors="replace", newline="\n")
    os.replace(part, REQUEST)
    end = time.time() + timeout
    while time.time() < end:
        if LOG.exists():
            with open(LOG, "rb") as f:
                f.seek(start if start <= LOG.stat().st_size else 0)    # a restart begins a new file
                found = re.search(rf"\[DEVKIT\] {number} (\".*\")", f.read().decode("latin-1"))
            if found:
                return json.loads(found[1])
        time.sleep(0.05)
    raise core.Problem("The server didn't answer. Is it running with the devkit? Start it with: python dev/kit.py start")


def includes(path):
    return set(re.findall(r'^\s*#include\s+"(\w+)"', path.read_text(encoding="utf-8", errors="replace"), re.M))


def changed_scripts():
    """Scripts newer than the module, and every script that includes one of them."""
    built = core.MODULE.stat().st_mtime
    graph = {p.stem: includes(p) for p in NSS.glob("*.nss")}
    dirty = {p.stem for p in NSS.glob("*.nss") if p.stat().st_mtime > built}
    while True:
        more = {name for name, uses in graph.items() if name not in dirty and uses & dirty}
        if not more:
            return sorted(name for name in dirty if core.has_main(name))
        dirty |= more


def push(names):
    j = job()
    names = [core.compilable(n) for n in names] or changed_scripts()
    for name in names:
        core.compile_script(j, name)
    compile_kit(j)
    print(f"{len(names)} on the dev server: {', '.join(names) or 'nothing has changed since the module was built'}")


def run(path, code):
    body = given = code if code is not None else Path(path).read_text(encoding="utf-8")
    if not re.search(r"\bvoid\s+main\s*\(", body):
        body = "void main()\n{\n    object oPC = OBJECT_SELF;\n" + body + "\n}\n"
    folder = core.BUILD / "devkit"
    folder.mkdir(parents=True, exist_ok=True)
    for old in core.DEVELOPMENT.glob("dkr_*.ncs"):
        old.unlink()
    name = "dkr_" + uuid.uuid4().hex[:10]    # a new name each time, so the server can't run an old copy
    source = folder / f"{name}.nss"
    source.write_text(RUN_HEADER + body, encoding="utf-8")
    try:
        r = subprocess.run([core.tools_dir() / "nwnsc" / f"nwnsc{core.EXE}", "-oe", "-i",
                            ";".join(map(str, (KIT, NSS, ROOT / "nwn-base-scripts"))), "-b", core.DEVELOPMENT, source.name],
                           cwd=folder, capture_output=True, text=True, errors="replace", timeout=30)
    except subprocess.TimeoutExpired:
        raise core.Problem("The compiler got stuck. Look for a missing ; or bracket.") from None
    finally:
        source.unlink(missing_ok=True)
    if not (core.DEVELOPMENT / f"{name}.ncs").exists():
        errors = "\n".join(x for x in r.stdout.splitlines() if "Error" in x) or r.stdout
        # Line numbers as in the file you wrote.
        above = (RUN_HEADER + body).count("\n") - given.count("\n")
        above -= 2 if body != given else 0
        raise core.Problem(re.sub(r"\w+\.nss\((\d+)\)", lambda m: f"line {int(m[1]) - above}", errors))
    return ask("run " + name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    sub.add_parser("start").add_argument("--ai", action="store_true")
    sub.add_parser("stop")
    sub.add_parser("push").add_argument("scripts", nargs="*")
    sub.add_parser("do").add_argument("command", nargs=argparse.REMAINDER)
    p = sub.add_parser("run")
    p.add_argument("file", nargs="?")
    p.add_argument("-e", dest="code")
    p = sub.add_parser("log")
    p.add_argument("text", nargs="?", default="")
    p.add_argument("-n", type=int, default=60)
    a = ap.parse_args()
    if a.what == "start":
        start(a.ai)
    elif a.what == "stop":
        print(core.stop_dev(job()))
        for path in [*core.DEVELOPMENT.glob("devkit_*"), *core.DEVELOPMENT.glob("dkr_*")]:
            path.unlink()
    elif a.what == "push":
        push(a.scripts)
    elif a.what == "log":
        print("\n".join([x for x in server_log() if a.text.lower() in x.lower()][-a.n:]))
    else:
        if a.what == "run" and not (a.file or a.code):
            ap.error("run needs a file or -e")
        text = ask("cmd " + " ".join(a.command)) if a.what == "do" else run(a.file, a.code)
        print(text)
        return 1 if text.startswith("ERROR") else 0
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except core.Problem as problem:
        sys.exit(str(problem))
