"""Runs the in-game tests on a real, headless server in Docker.

    python tests/engine/run.py                 every suite
    python tests/engine/run.py test_quest      just that one
    python tests/engine/run.py --no-pack       skip packing, when only tests changed
    python tests/engine/run.py --boot          start the server, load the module, read the log, stop
    python tests/engine/run.py --plain-image   use the stock server image: no fake players, so only
                                               --boot and the suites that don't call MakePC can run

Every run reads the server log for script errors ("Script error: ... ERROR: TOO MANY
INSTRUCTIONS" and the like). One that no line of known_script_errors.txt matches fails the run.

Everything it makes goes in .build/test. The container has no network, no
published port and no secrets, so it can't reach the live server or Discord.
"""
import argparse
import fnmatch
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import env  # noqa: E402
import tfn  # noqa: E402
from test_compile import compile_scripts  # noqa: E402

HOME = tfn.ROOT / ".build" / "test"
NSS = HERE / "nss"
WIN = sys.platform == "win32"
TOOLS = tfn.ROOT / "tools" / ("win" if WIN else "linux")
EXE = ".exe" if WIN else ""


STALLED = 60  # seconds without a result before a suite counts as stuck
PLAIN_IMAGE = "nwnxee/unified:2f732e7"  # keep in step with NWNX_TAG in the Dockerfile
KNOWN_ERRORS = HERE / "known_script_errors.txt"
SCRIPT_ERROR = re.compile(r"Script error: (.*)$")


def step(text):
    print(f"[{time.strftime('%H:%M:%S')}] {text}", flush=True)


def build_image(image):
    if subprocess.run(["docker", "info"], capture_output=True).returncode:
        raise SystemExit("Docker isn't running. Start Docker Desktop and try again.")
    if image == PLAIN_IMAGE:
        if subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode:
            step(f"pulling {image}")
            subprocess.run(["docker", "pull", image], check=True)
        return
    if subprocess.run(["docker", "image", "inspect", image], capture_output=True).returncode:
        step(f"building {image} (a few minutes, first time only)")
        subprocess.run(["docker", "build", "-t", image, str(HERE)], check=True)


def pack():
    step("packing the module")
    nwn = TOOLS / ("neverwinter64" if WIN else "neverwinter")
    cmd = [str(TOOLS / "nasher" / f"nasher{EXE}"), "pack", "test", "--yes", "--no-color", "--quiet",
           f"--erfUtil:{nwn / f'nwn_erf{EXE}'}", f"--gffUtil:{nwn / f'nwn_gff{EXE}'}",
           f"--tlkUtil:{nwn / f'nwn_tlk{EXE}'}", f"--nssCompiler:{TOOLS / 'nwnsc' / f'nwnsc{EXE}'}",
           f"--nssFlags:-oe -i {tfn.BASE_NSS}"]
    (HOME / "modules").mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, cwd=tfn.ROOT, capture_output=True, text=True, errors="replace")
    if r.returncode or not (HOME / "modules" / "TFN.mod").exists():
        raise SystemExit(f"packing failed:\n{r.stdout[-3000:]}{r.stderr[-3000:]}")


def seed_databases():
    """Load seeded_database/*.txt once, then start every run from clean copies."""
    clean, live = HOME / "seeded", HOME / "database"
    clean.mkdir(parents=True, exist_ok=True)

    def load(dump):
        target = clean / f"{dump.stem}.sqlite3"
        if target.exists() and target.stat().st_mtime > dump.stat().st_mtime:
            return
        part = target.with_suffix(".part")
        part.unlink(missing_ok=True)
        db = sqlite3.connect(part)
        db.executescript(dump.read_text(encoding="utf-8"))
        db.close()
        part.replace(target)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(load, (tfn.ROOT / "seeded_database").glob("*.txt")))
    shutil.rmtree(live, ignore_errors=True)
    shutil.copytree(clean, live)


def compile_tests():
    out = HOME / "development"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    failed = compile_scripts([p for p in NSS.glob("*.nss") if not p.stem.startswith(("inc_", "nwnx_"))], out, [NSS])
    if failed:
        raise SystemExit("test scripts don't compile:\n" + "\n".join(failed))


# Khadala's script returns early on purpose, and Mayne only identifies items.
EMPTY_STORES = {"mer_khadala", "mer_mayne"}
# In the journal, but nothing in the module gives them out.
UNUSED_QUESTS = {"q_luskan_ghoul"}


def write_test_list():
    """tfn_tests.2da: what test_module and test_blueprints should find."""
    rows = []
    for kind in ("utc", "uti", "utp"):
        rows += [(kind, tfn.resref(p)) for p in tfn.files(kind)]
    for p in tfn.files("are"):
        name = (tfn.val(tfn.load(p), "Name") or {}).get("0", "")
        if not p.name.startswith("_") and not name.startswith("_PREFAB_"):
            rows.append(("area", tfn.resref(p)))
    rows += [("quest", tag) for tag, q in tfn.journal().items() if q["stages"] and tag not in UNUSED_QUESTS]
    for p in tfn.files("utm"):
        if re.fullmatch(r"merchant([1-9]|1\d|2[0-4])", tfn.resref(p)):  # the ones on_mod_load opens
            tag = tfn.val(tfn.load(p), "Tag")
            rows.append(("emptystore" if tag in EMPTY_STORES else "store", tag))
    text = "2DA V2.0\n\n   Kind Name\n" + "".join(f"{i} {k} {n}\n" for i, (k, n) in enumerate(rows))
    (HOME / "override" / "tfn_tests.2da").write_text(text, newline="\n")


def server_env(suites):
    values = dict(re.findall(r"^(?:export\s+)?(\w+)=(.*)$", (tfn.ROOT / "config" / "common.env").read_text(), re.M))
    values = {k: v.strip().strip('"') for k, v in values.items()}
    values.update(NWN_SERVERNAME="The Frozen North DEV TEST", NWN_PUBLICSERVER="0", NWNX_TESTPLAYER_SKIP="n",
                  NWNX_TESTPLAYER_ENABLE="true", NWNX_PROFILER_SKIP="y", NWNX_METRICS_INFLUXDB_SKIP="y",
                  NWNX_SERVERLOGREDIRECTOR_LOG_LEVEL="6", TFN_TESTS=",".join(suites))
    return [a for k, v in values.items() for a in ("-e", f"{k}={v}")]


def run_server(image, suites, timeout):
    """The server log, as lines. Always removes its own container."""
    for old in HOME.glob("nwserver-crash*"):
        old.unlink()
    name = f"tfn-test-{uuid.uuid4().hex[:8]}"
    shutil.rmtree(HOME / "override", ignore_errors=True)
    shutil.copytree(tfn.ROOT / "override", HOME / "override", ignore=shutil.ignore_patterns("env.2da"))
    write_test_list()
    subprocess.run(["docker", "run", "-d", "-i", "--name", name, "--network", "none", *server_env(suites),
                    "-v", f"{HOME}:/nwn/home", image], check=True, capture_output=True)
    lines, start = [], time.time()
    seen, changed = 0, start
    try:
        while True:
            r = subprocess.run(["docker", "logs", name], capture_output=True, text=True, encoding="utf-8", errors="replace")
            lines = (r.stdout + r.stderr).splitlines()
            alive = subprocess.run(["docker", "inspect", "-f", "{{.State.Running}}", name],
                                   capture_output=True, text=True).stdout.strip() == "true"
            crashed = any(p.name.startswith("nwserver-crash") for p in HOME.iterdir())
            if any("[TEST] DONE" in line for line in lines) or not alive or crashed:
                return lines
            count = sum("[TEST]" in line for line in lines)
            if count != seen:
                seen, changed = count, time.time()
            if seen and time.time() - changed > STALLED:
                step(f"no test output for {STALLED} seconds, stopping")
                return lines
            if time.time() - start > timeout:
                step(f"gave up after {timeout} seconds")
                return lines
            time.sleep(2)
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
        (HOME / "server.log").write_text("\n".join(lines), encoding="utf-8")


def normalise_error(text):
    """A script error without the object ID, which changes from run to run."""
    return re.sub(r"OID: [0-9a-fA-F]+", "OID: *", text.strip())


def known_errors():
    if not KNOWN_ERRORS.exists():
        return set()
    return {l.strip() for l in KNOWN_ERRORS.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")}


def script_errors(lines):
    """[(error text, is new)] for every distinct script error in the log, in order."""
    known, seen, out = known_errors(), set(), []
    for line in lines:
        m = SCRIPT_ERROR.search(line)
        if m:
            text = normalise_error(m.group(1))
            if text not in seen:
                seen.add(text)
                out.append((text, not any(fnmatch.fnmatchcase(text, k) for k in known)))
    return out


def report(lines, suites, boot=False):
    results = [m.groups() for m in (re.search(r"\[TEST\] (\w+) (\w+): (.*)", line) for line in lines) if m]
    bad = [r for r in results if r[0] == "FAIL"]
    ended = {suite for kind, suite, _ in results if kind == "END"}
    errors = script_errors(lines)
    for kind, suite, text in results:
        if kind in ("FAIL", "KNOWN", "INFO"):
            print(f"{kind:5} {suite}: {text}")
    unfinished = [s for s in suites if s not in ended]
    for suite in unfinished:
        if suite:
            bad.append(suite)
            own = [t for t, _ in errors if t.startswith(suite + " ")]
            why = f"script error: {own[0]}" if own else "it crashed, hit an error, or didn't call EndSuite()"
            print(f"FAIL  {suite}: never finished, {why}. Suites after it didn't run.")
    if not any("Server: Module loaded" in line for line in lines):
        bad.append("the module never loaded")
        print("FAIL  boot: the module never loaded")
    elif not unfinished and not any("[TEST] DONE" in line for line in lines):
        bad.append("start-up never finished")
        print("FAIL  boot: on_mod_load never finished, so no suite ran")
    new = [t for t, is_new in errors if is_new]
    for text in new:
        bad.append(f"script error: {text}")
        print(f"FAIL  log: new script error: {text}")
    if new:
        print(f"      If one is expected and harmless, add it to {KNOWN_ERRORS.relative_to(tfn.ROOT)} and say why.")
    if bad and os.environ.get("GITHUB_ACTIONS"):  # shows up on the run's summary page
        for r in bad[:20]:
            text = f"{r[1]}: {r[2]}" if not isinstance(r, str) else f"{r}: never finished" if r in suites else r
            print("::error::" + text)
    count = {k: sum(r[0] == k for r in results) for k in ("PASS", "KNOWN")}
    print(f"\n{count['PASS']} passed, {len(bad)} failed, {count['KNOWN']} known bugs, {len(suites)} suites, "
          f"{len(errors) - len(new)} known script errors in the log")
    if boot and not bad:
        print("The module loaded, start-up finished, and the log has no new script errors.")
    if bad:
        print(f"Server log: {(HOME / 'server.log').relative_to(tfn.ROOT)}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("suites", nargs="*")
    ap.add_argument("--no-pack", action="store_true")
    ap.add_argument("--boot", action="store_true", help="run no suites: load the module and check the log")
    ap.add_argument("--plain-image", action="store_true",
                    help=f"use {PLAIN_IMAGE}, which has no fake players, and skip suites that need them")
    args = ap.parse_args()
    known = sorted(p.stem for p in NSS.glob("test_*.nss"))
    suites = [] if args.boot else (args.suites or known)
    if set(suites) - set(known):
        ap.error(f"no such suite: {', '.join(sorted(set(suites) - set(known)))}. There is: {', '.join(known)}")
    image = env.get("TFN_TEST_IMAGE", "tfn-test-server:2f732e7")
    if args.plain_image:
        image = PLAIN_IMAGE
        need = [s for s in suites if "MakePC" in (NSS / f"{s}.nss").read_text(encoding="latin-1")]
        if need:
            print(f"NOT RUN (need fake players, so the full test image or CI): {', '.join(need)}")
            suites = [s for s in suites if s not in need]
    build_image(image)
    if not args.no_pack:
        pack()
    step("preparing databases and test scripts")
    seed_databases()
    compile_tests()
    step("starting the server")
    start = time.time()
    lines = run_server(image, suites, int(env.get("TFN_TEST_TIMEOUT", "600")))
    step(f"server ran for {time.time() - start:.0f} seconds\n")
    return report(lines, suites, args.boot)


if __name__ == "__main__":
    sys.exit(main())
