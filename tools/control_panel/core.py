"""Everything the control panel does, without any window code.

Each job takes a Job, which carries the log, the Stop button and the commands it
starts. Anything the person should read is raised as a Problem.
"""
import json
import os
import platform
import re
import shutil
import signal
import sqlite3
import struct
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import config

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "src"
BUILD = ROOT / ".build"
LIVE = ROOT / "server"
DUMPS = ROOT / "seeded_database"
MODULE = BUILD / "modules" / "TFN.mod"
DEVELOPMENT = BUILD / "development"
WIN = sys.platform == "win32"
MAC = sys.platform == "darwin"
EXE = ".exe" if WIN else ""
PORT = 5134
READY = "Module startup complete."
SEEDED = "Finished seeding!"
# nwnsc loops forever on some syntax errors, a missing semicolon among them.
STUCK = "The script compiler got stuck, which it does when a ; or a bracket is missing. Look at the script you changed last."
AREA_TYPES = (".are.json", ".git.json", ".gic.json")

# stage constant in on_mod_load.nss -> the database it fills
STAGES = {
    "SEED_TREASURES": "treasures",
    "SEED_SPAWNS": "spawns",
    "SEED_AREA_CONNECTIONS": "areadistances",
    "SEED_PRETTIFY_PLACEABLES": "prettify",
    "SEED_TREASUREMAPS": "tmapsolutions",
    "SEED_SPELLBOOKS": "randspellbooks",
}


class Problem(Exception):
    """Something the person has to know about, in words they can act on."""


class Stopped(Exception):
    """The person pressed Stop."""


# Running commands

def hidden():
    """Keep Windows from flashing a console for every command."""
    if WIN:
        return {"creationflags": subprocess.CREATE_NO_WINDOW}
    return {"start_new_session": True}


def docker_env(folder):
    env = dict(os.environ)
    # The compose files build paths from PWD. On Windows it's normally unset, and
    # Git Bash sets it to a path Docker can't read. Elsewhere it has to match.
    env.pop("PWD", None)
    if not WIN:
        env["PWD"] = str(folder)
    if MAC:
        # The server image only exists for Intel and AMD. Docker Desktop emulates it.
        env["DOCKER_DEFAULT_PLATFORM"] = "linux/amd64"
    return env


def ask(cmd, timeout=10, cwd=ROOT, env=None):
    """A quick question to another program: (worked, output)."""
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout, encoding="utf-8", errors="replace", **hidden())
        return r.returncode == 0, r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return False, ""


class Job:
    """One thing the panel is doing. Only one runs at a time."""

    def __init__(self, log=print, note=lambda text: None):
        self.log = log      # a line for the log
        self.note = note    # what's going on right now, for next to the timer
        self.stopped = threading.Event()
        self._process = None

    def check(self):
        if self.stopped.is_set():
            raise Stopped

    def stop(self):
        self.stopped.set()
        kill(self._process)

    def wait(self, seconds):
        if self.stopped.wait(seconds):
            raise Stopped

    def run(self, cmd, cwd=ROOT, env=None, each=None, quiet=False, stuck_after=None):
        """Run a command and log its output. Returns the exit code.

        `each` sees every line and ends the command early by returning True.
        `stuck_after` gives up after that many seconds without a new line.
        """
        self.check()
        try:
            process = self._process = subprocess.Popen(
                [str(c) for c in cmd], cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", bufsize=1, **hidden())
        except OSError as error:
            raise Problem(f"Couldn't start {Path(str(cmd[0])).name}: {error.strerror or error}") from error
        ended, heard, stuck = False, time.time(), threading.Event()

        def watch():
            while process.poll() is None:
                if time.time() - heard > stuck_after:
                    stuck.set()
                    kill(process)
                    return
                time.sleep(1)

        if stuck_after:
            threading.Thread(target=watch, daemon=True).start()
        try:
            for line in process.stdout:
                heard = time.time()
                line = line.rstrip()
                if not quiet:
                    self.log(plain(line))
                if each and each(line):
                    ended = True
                    break
        finally:
            if ended or self.stopped.is_set():
                kill(process)
            process.stdout.close()
            code = process.wait()
            self._process = None
        self.check()
        if stuck.is_set():
            raise Problem(STUCK)
        return 0 if ended else code


def kill(process):
    if process is None or process.poll() is not None:
        return
    try:
        if WIN:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True, **hidden())
        else:
            os.killpg(process.pid, signal.SIGTERM)
    except (OSError, ProcessLookupError):
        pass


def plain(line):
    """A server log line without its colours and the plugin's own prefix."""
    line = re.sub(r"\x1b\[[0-9;]*m", "", line)
    return re.sub(r"^\W*[A-Z] \[\d{4}-\d\d-\d\d ([\d:]+)\] \[NWNX_ServerLogRedirector\] \[[^\]]*\] \(Server\) ",
                  r"\1  ", line)


# Docker

def docker():
    """Where docker is, or None. Apps opened from Finder don't get the usual PATH."""
    found = shutil.which("docker")
    if found:
        return found
    if WIN:
        places = [Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Docker/Docker/resources/bin/docker.exe"]
    else:
        places = [Path("/usr/local/bin/docker"), Path("/opt/homebrew/bin/docker"), Path.home() / ".docker/bin/docker",
                  Path("/Applications/Docker.app/Contents/Resources/bin/docker")]
    return next((str(p) for p in places if p.exists()), None)


def docker_desktop():
    if WIN:
        app = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Docker/Docker/Docker Desktop.exe"
    else:
        app = Path("/Applications/Docker.app")
    return app if app.exists() else None


def open_docker_desktop():
    app = docker_desktop()
    if not app:
        raise Problem("Couldn't find Docker Desktop. Start it yourself, and this window will notice.")
    if WIN:
        os.startfile(app)
    else:
        subprocess.Popen(["open", "-a", str(app)], **hidden())


_compose = None


def compose_command():
    global _compose
    if _compose is None:
        exe = docker()
        if exe and ask([exe, "compose", "version"])[0]:
            _compose = [exe, "compose"]
        elif shutil.which("docker-compose"):
            _compose = [shutil.which("docker-compose")]
        else:
            raise Problem("Docker is here, but Docker Compose isn't. Installing Docker Desktop adds it.")
    return _compose


def compose(job, folder, file, *args):
    lines = []

    def each(line):
        lines.append(line)
        if re.search(r"\bPull", line):
            job.note("downloading the server image, first time only")

    if job.run([*compose_command(), "-f", file, *args], cwd=folder, env=docker_env(folder), each=each, quiet=True):
        for line in lines[-20:]:
            job.log("  " + line)
        if re.search(r"port is already allocated|address already in use|ports are not available", "\n".join(lines), re.I):
            raise Problem(f"Another program is using port {PORT}. Close any other server, or a game you're hosting, "
                          "and try again.")
        raise Problem("Docker couldn't do that. The reason is at the end of the log.")


@dataclass
class Server:
    id: str
    kind: str    # dev, seed, live or other
    folder: str


@dataclass
class Status:
    docker: str = "checking"    # ok, missing, off, windows
    dev: Server = None          # the dev or seed server, they share a container
    live: Server = None
    other: Server = None        # someone else's server on our port
    ready: bool = False


def same_folder(a, b):
    a, b = os.path.normcase(os.path.normpath(a)), os.path.normcase(os.path.normpath(b))
    if a == b:
        return True
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


_ready = set()


def status():
    exe = docker()
    if not exe:
        return Status("missing")
    label = '{{.Label "com.docker.compose.%s"}}'
    fields = ["{{.ID}}", label % "project.working_dir", label % "project.config_files", label % "service", "{{.Ports}}"]
    works, out = ask([exe, "ps", "--format", "\t".join(fields)])
    if not works:
        return Status("off")
    now = Status("ok")
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) != 5:
            continue
        ident, folder, files, service, ports = parts
        if folder and same_folder(folder, BUILD) and service == "tfn-server-dev":
            now.dev = Server(ident, "seed" if "seed" in Path(files).name else "dev", folder)
        elif folder and same_folder(folder, LIVE) and service == "tfn-server":
            now.live = Server(ident, "live", folder)
        elif f":{PORT}->" in ports:
            now.other = Server(ident, "other", folder)
    server = now.live or now.dev
    if server:
        now.ready = server.id in _ready or READY in ask([exe, "logs", server.id], timeout=20)[1]
        if now.ready:
            _ready.add(server.id)
    elif not now.other and ask([exe, "version", "--format", "{{.Server.Os}}"])[1] == "windows":
        now.docker = "windows"
    return now


def need_docker():
    now = status()
    if now.docker == "missing":
        raise Problem("Docker isn't installed. The server runs inside it.")
    if now.docker == "off":
        raise Problem("Docker isn't running. Start Docker Desktop and try again.")
    if now.docker == "windows":
        raise Problem("Docker is set to Windows containers. Right-click its tray icon and choose "
                      "\"Switch to Linux containers\".")
    return now


def need_free_port(now, live=False):
    if now.other:
        where = f" It was started from {now.other.folder}." if now.other.folder else ""
        raise Problem(f"Another server is already using port {PORT}.{where} Stop that one first.")
    if live and now.dev:
        raise Problem("The dev server is running on the same port. Stop it first.")
    if not live and now.live:
        raise Problem("The live server is running on this computer, on the same port. Stop it first.")


def wait_until_ready(job, folder, file, service=None):
    """Watch the server log until players could log in. Returns how long that took."""
    start, tail, reason = time.time(), [], []
    job.log("Waiting for the module to load...")
    server = container(folder, file, service)

    def each(line):
        tail.append(line)
        del tail[:-15]
        if "database is not complete" in line:
            reason.append("The server is missing seeded data, so it won't open. Build the full module again.")
        return bool(reason) or READY in line

    job.run([docker(), "logs", "-f", server], each=each, quiet=True)
    if reason:
        raise Problem(reason[0])
    if not any(READY in line for line in tail):
        for line in tail:
            job.log("  " + plain(line))
        raise Problem("The server stopped while it was loading. Its last lines are in the log.")
    _ready.add(server[:12])
    return f"after {time.time() - start:.0f} seconds"


def container(folder, file, service=None):
    """The id of a container. Name the service when others, such as Role Weaver, run beside the server."""
    works, out = ask([*compose_command(), "-f", file, "ps", "-a", "-q", *([service] if service else [])], cwd=folder, env=docker_env(folder), timeout=30)
    ids = [line for line in out.splitlines() if re.fullmatch(r"[0-9a-f]{12,}", line)]
    if not works or not ids:
        raise Problem("The server didn't start. The log says why.")
    return ids[0]


# The module

def tools_dir():
    if WIN:
        return ROOT / "tools" / "win"
    if MAC:
        # A Python made for Intel says x86_64 on Apple silicon too, so ask the chip.
        if platform.machine() != "arm64" and ask(["sysctl", "-n", "hw.optional.arm64"])[1] != "1":
            raise Problem("The build tools in this repo are for Macs with Apple silicon. They won't run on an Intel Mac.")
        return ROOT / "tools" / "macos_arm64"
    return ROOT / "tools" / "linux"


def python():
    """The console Python. pythonw has nowhere to print."""
    exe = Path(sys.executable)
    console = exe.with_name(exe.name.lower().replace("pythonw", "python"))
    return str(console if console.exists() else exe)


def area_names():
    """{resref: name} for every area in src."""
    names = {}
    for path in sorted((SRC / "are").glob("*.are.json")):
        name = json.loads(path.read_text(encoding="utf-8"))["Name"]["value"]
        names[path.name[:-len(".are.json")]] = name.get("0", "")
    return names


@dataclass
class Module:
    areas: int      # in the built module
    total: int      # in src
    current: bool   # nothing in src is newer

    @property
    def full(self):
        return self.areas == self.total


def module_areas(path):
    """The area resrefs inside a .mod file."""
    with open(path, "rb") as f:
        head = f.read(160)
        count, _, keys = struct.unpack_from("<III", head, 16)
        if head[:3] != b"MOD" or head[4:8] != b"V1.0":
            raise ValueError("not a module")
        f.seek(keys)
        table = f.read(count * 24)
    return {table[i:i + 16].rstrip(b"\0").decode("ascii", "replace").lower()
            for i in range(0, len(table), 24) if struct.unpack_from("<H", table, i + 20)[0] == 2012}


def module_state():
    """What's in .build/modules/TFN.mod, or None. nasher stamps it with the time of the newest source file."""
    try:
        areas = module_areas(MODULE)
        built = MODULE.stat().st_mtime + 2
    except (OSError, ValueError, struct.error):
        return None
    total, current = 0, True
    for folder in os.scandir(SRC):
        if not folder.is_dir():
            continue
        for entry in os.scandir(folder.path):
            name = entry.name.lower()
            total += name.endswith(".are.json")
            if not current or not name.endswith((".json", ".nss")):
                continue
            if name.endswith(AREA_TYPES) and name[:-len(".are.json")] not in areas:
                continue
            current = entry.stat().st_mtime <= built
    return Module(len(areas), total, current)


class keep_old_module:
    """If a build fails or is stopped, put the last good module back."""

    def __enter__(self):
        self.old = MODULE.with_name("TFN.previous")
        MODULE.parent.mkdir(parents=True, exist_ok=True)
        if MODULE.exists():
            MODULE.replace(self.old)

    def __exit__(self, kind, error, trace):
        if kind is None:
            self.old.unlink(missing_ok=True)
        elif self.old.exists():
            self.old.replace(MODULE)


class BuildOutput:
    """Turns nasher's thousands of lines into a count, and keeps the ones worth reading."""

    NOISE = ("Warning: Could not locate NWN root", "Located ", "Prompt: ")

    def __init__(self, job):
        self.job, self.errors, self.counts, self.line = job, [], {"scripts": 0, "files": 0}, ""
        self.failed = []    # scripts nasher says it has no compiled file for

    def __call__(self, line):
        # nasher wraps long lines and starts the rest with dots.
        if line.startswith("... "):
            self.line += " " + line[4:]
            return
        self.finish()
        self.line = line

    def finish(self):
        line, self.line = self.line.strip(), ""
        found = re.match(r"(Converting|Copying|Compiling):? \S", line)
        if found:
            kind = "scripts" if found.group(1) == "Compiling" else "files"
            self.counts[kind] += 1
            self.job.note(f"{self.counts[kind]:,} {'scripts compiled' if kind == 'scripts' else 'files converted'}")
        elif line and not line.startswith(self.NOISE):
            if line.startswith("Packing files"):
                self.job.note("packing")
            error = re.match(r"(?:Error: )?(\w+\.nss\(\d+\)):? (?:Error: )?(?:NSC\d+:? )?(.+)", line)
            if error:
                line = ": ".join(error.groups())
                self.errors.append(line)
            if line.startswith("Warning: Compiled only"):
                self.failed = re.findall(r"(\w+)\.nss\b", line)
            self.job.log(line)


def run_build(job, cmd):
    """Run nasher. The last good module comes back if it doesn't work."""
    if not WIN and " " in str(ROOT):
        raise Problem(f"The build tools can't work in a folder with a space in its path. Move this one:\n\n{ROOT}")
    output = BuildOutput(job)
    with keep_old_module():
        code = job.run(cmd, each=output, quiet=True, stuck_after=300)
        output.finish()
        if output.failed and not output.errors:
            find_lost_errors(job, output)
        if code or output.errors or not MODULE.exists():
            raise build_problem(output.errors)


def find_lost_errors(job, output):
    """nasher stops reading when the compiler exits, so it can miss the last errors. Ask the compiler again."""
    for name in output.failed[:6]:
        try:
            compile_script(job, name, out=BUILD / "script-check")
        except Problem as problem:
            for line in str(problem).splitlines():
                output(line)
    output.finish()


def build_problem(errors):
    if not errors:
        return Problem("The build failed. The reason is at the end of the log.")
    names = {line.split("(")[0] for line in errors}
    many = "1 script doesn't" if len(names) == 1 else f"{len(names)} scripts don't"
    return Problem(f"{many} compile, so nothing was built:\n\n" + "\n".join(errors[:6]))


def pack(job, description=None):
    tools = tools_dir()
    nwn = tools / ("neverwinter64" if WIN else "neverwinter")
    cmd = [tools / "nasher" / f"nasher{EXE}", "pack", "mod", "--no", "--no-color", "--verbose",
           "--abortOnCompileError",
           f"--erfUtil:{nwn / f'nwn_erf{EXE}'}", f"--gffUtil:{nwn / f'nwn_gff{EXE}'}",
           f"--tlkUtil:{nwn / f'nwn_tlk{EXE}'}", f"--nssCompiler:{tools / 'nwnsc' / f'nwnsc{EXE}'}",
           f"--nssFlags:-oe -i \"{ROOT / 'nwn-base-scripts'}\""]
    if description:
        cmd.append(f"--modDescription:{description}")
    run_build(job, cmd)


def build_full(job):
    """The whole module, with fresh copies of everything the dev server reads."""
    job.log("Building the full module...")
    pack(job)
    clear_sent_scripts()
    load_databases(job, BUILD / "database")
    return "The full module is built."


# Seeded databases

def load_databases(job, folder, names=None):
    """Replace the seeded databases in a folder with the ones from seeded_database/."""
    folder.mkdir(parents=True, exist_ok=True)
    sqlite = tools_dir() / "sqlite" / f"sqlite3{EXE}"

    def load(name):
        part, target = folder / f"{name}.part", folder / f"{name}.sqlite3"
        part.unlink(missing_ok=True)
        with open(DUMPS / f"{name}.txt", "rb") as dump:
            r = subprocess.run([str(sqlite), str(part)], stdin=dump, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, **hidden())
        if r.returncode or not part.exists():
            raise Problem(f"Couldn't load seeded_database/{name}.txt: {r.stdout.decode(errors='replace')[-300:]}")
        for extra in ("-journal", "-wal", "-shm"):
            Path(f"{target}{extra}").unlink(missing_ok=True)
        part.replace(target)

    job.check()
    job.log("Loading the seeded databases...")
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(load, names or STAGES.values()))


def missing_databases(folder):
    return [name for name in STAGES.values() if not (folder / f"{name}.sqlite3").exists()]


# Dev server

def prepare_dev(job):
    """Bring the settings and override files in .build up to date."""
    (BUILD / "config").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "config" / "common.env", BUILD / "config" / "common.env")
    settings = config.dev_settings(ROOT)
    for file in ("docker-compose-dev.yml", "docker-compose-dev-seed.yml"):
        text = config.read(ROOT / file)
        if file == "docker-compose-dev.yml":
            text = config.set_compose(text, "NWN_DMPASSWORD", settings["dm_password"])
            text = config.set_compose(text, "TFN_SKIP_PRETTIFY", "0" if settings["decoration"] else "1")
        config.write(BUILD / file, text)
    copy_override(BUILD)
    (BUILD / "movies").mkdir(exist_ok=True)
    shutil.copy2(ROOT / "movies" / "prelude.wbm", BUILD / "movies" / "prelude.wbm")
    missing = missing_databases(BUILD / "database")
    if missing:
        load_databases(job, BUILD / "database", missing)


def copy_override(folder, extra=()):
    new, live = folder / "override.new", folder / "override"
    shutil.rmtree(new, ignore_errors=True)
    shutil.copytree(ROOT / "override", new)
    for path in extra:
        shutil.copy2(path, new / path.name)
    if live.exists():
        shutil.rmtree(live)
    new.replace(live)


def start_dev(job):
    if not module_state():
        raise Problem("There's no module yet. Build one first.")
    need_free_port(need_docker())
    stop_dev(job)
    prepare_dev(job)
    job.log("Starting the dev server...")
    compose(job, BUILD, "docker-compose-dev.yml", "up", "-d")
    return f"The dev server is running, ready {wait_until_ready(job, BUILD, 'docker-compose-dev.yml')}."


def stop_dev(job):
    """Stops the dev or the seed server. They're the same container to Docker."""
    if not (BUILD / "docker-compose-dev.yml").exists():
        return
    job.log("Stopping the server...")
    compose(job, BUILD, "docker-compose-dev.yml", "down", "--remove-orphans")
    return "The server is stopped."


# Seeding

def stages_in_source():
    """{constant: on} from the top of on_mod_load.nss."""
    text = config.read(SRC / "nss" / "on_mod_load.nss")
    return {name: re.search(rf"const int {name} = (\d)", text).group(1) == "1" for name in STAGES}


def seed(job, stages):
    """Run the seed server and save what it worked out to seeded_database/.

    Nothing in seeded_database/ changes until the server has finished on its own.
    """
    chosen = [name for name in STAGES if name in stages]
    if not chosen:
        raise Problem("Tick at least one thing to seed.")
    state = module_state()
    if not state or not state.full or not state.current:
        raise Problem("Seeding needs a full module that's up to date. Build the full module first.")
    need_free_port(need_docker())
    stop_dev(job)
    prepare_dev(job)
    database, file = BUILD / "database", "docker-compose-dev-seed.yml"
    load_databases(job, database)
    clear_sent_scripts()
    maps_before = map_ids(database) if "SEED_TREASUREMAPS" in chosen else set()
    start, finished, done = time.time(), [], False
    try:
        if stages_in_source() != {name: name in chosen for name in STAGES}:
            compile_stages(job, chosen)
        compose(job, BUILD, file, "up", "-d")
        server = container(BUILD, file)

        def each(line):
            # on_mod_load says this last, then shuts the server down.
            finished.extend([line] if SEEDED in line else [])

        job.run([docker(), "logs", "-f", server], each=each)
        if not finished:
            raise Problem("The seed server stopped before it finished, so seeded_database wasn't changed. "
                          "The log shows how far it got.")
        compose(job, BUILD, file, "down")
        lost = maps_before - map_ids(database) if maps_before else set()
        changed = save_dumps(job, [STAGES[name] for name in chosen])
        done = True
    finally:
        clear_sent_scripts()
        if not done:
            tidy = Job(job.log)
            try:
                compose(tidy, BUILD, file, "down")
                load_databases(tidy, database)
            except Problem as problem:
                job.log(str(problem))
    minutes = max(1, round((time.time() - start) / 60))
    text = f"Seeding finished in {minutes} minute{'s' if minutes > 1 else ''}. "
    text += f"These changed in seeded_database, so look over the diff and commit it: {', '.join(changed)}." if changed \
        else "Nothing changed, so there's nothing to commit."
    if lost:
        text += f"\n\n{len(lost)} treasure map locations are gone. Players holding those maps will get a different spot."
    return text


def compile_stages(job, chosen):
    """A copy of on_mod_load with other stages switched on. The server prefers it to the one in the module."""
    text = config.read(SRC / "nss" / "on_mod_load.nss")
    for name in STAGES:
        text = re.sub(rf"(const int {name} = )\d", rf"\g<1>{int(name in chosen)}", text)
    folder = BUILD / "seed-output"
    folder.mkdir(exist_ok=True)
    config.write(folder / "on_mod_load.nss", text)
    compile_script(job, "on_mod_load", folder)


def map_ids(database):
    db = sqlite3.connect(database / "tmapsolutions.sqlite3")
    try:
        return {row[0] for row in db.execute("SELECT puzzleid FROM treasuremaps")}
    finally:
        db.close()


def save_dumps(job, names):
    """Write the dumps next to the real ones first, so a failure leaves seeded_database/ alone."""
    job.log("Saving the results...")
    out = BUILD / "seed-output" / "seeded_database"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    sqlite = tools_dir() / "sqlite" / f"sqlite3{EXE}"
    for name in names:
        source = BUILD / "database" / f"{name}.sqlite3"
        if not source.exists():
            raise Problem(f"The seed server didn't make {name}.sqlite3, so seeded_database wasn't changed.")
        with open(out / f"{name}.txt", "wb") as dump:
            code = subprocess.run([str(sqlite), str(source), ".dump"], stdout=dump, stderr=subprocess.DEVNULL,
                                  **hidden()).returncode
        text = (out / f"{name}.txt").read_bytes()
        if code or not text.rstrip().endswith(b"COMMIT;") or b"INSERT INTO" not in text:
            raise Problem(f"The {name} results look incomplete, so seeded_database wasn't changed.")
    # The script works on ../seeded_database, which is the copy from here.
    if job.run([python(), ROOT / "tools" / "replace_database_migration_numbers.py"], cwd=out, quiet=True):
        raise Problem("Couldn't tidy the results, so seeded_database wasn't changed.")
    changed = []
    for name in names:
        old, new = DUMPS / f"{name}.txt", out / f"{name}.txt"
        if not old.exists() or lines_of(old) != lines_of(new):
            shutil.copyfile(new, old)
            changed.append(f"{name}.txt")
    return changed


def lines_of(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


# Live server

def git(*args, timeout=10):
    exe = shutil.which("git")
    return ask([exe, "-C", str(ROOT), *args], timeout=timeout) if exe else (False, "")


def source_version():
    """(branch, commit, uncommitted files in the parts a build reads) or None."""
    works, branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if not works:
        return None
    _, changed = git("status", "--porcelain", "--", "src", "override", "config", "seeded_database", "nasher.cfg", timeout=60)
    return branch, git("rev-parse", "HEAD")[1][:6], len(changed.splitlines())


def need_live_setup():
    text = config.read(LIVE / "docker-compose.yml") if (LIVE / "docker-compose.yml").exists() else None
    if text is None:
        raise Problem("The live server isn't set up on this computer yet. Fill in Settings, Live server.")
    name = config.get_compose(text, "NWN_SERVERNAME") or ""
    problem = config.live_name_problem(name)
    if problem:
        raise Problem(problem)


def update_live(job, pull):
    """Build, then swap the new module in. The old server keeps running until the build has worked."""
    need_live_setup()
    need_free_port(need_docker(), live=True)
    if pull:
        job.log("Getting the latest code...")
        exe = shutil.which("git")
        if not exe:
            raise Problem("Git isn't installed, so this can't get the latest code.")
        if job.run([exe, "pull", "--ff-only"], env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}):
            raise Problem("Git couldn't get the latest code, so nothing was changed. The reason is in the log.")
    description = config.read(ROOT / "mod_desc.txt").strip()
    works, date = git("log", "-1", "--format=%cd", "--date=format:%d %b %y")
    if works:
        description += f"\nLast Updated: {date} ({git('rev-parse', 'HEAD')[1][:6]})"
    job.log("Building the full module...")
    pack(job, description)
    clear_sent_scripts()
    state = module_state()
    if not state or not state.full:
        raise Problem("The build left some areas out, so the live server wasn't touched.")
    staged = LIVE / "next"
    shutil.rmtree(staged, ignore_errors=True)
    staged.mkdir(parents=True)
    shutil.copy2(MODULE, staged / "TFN.mod")
    load_databases(job, staged / "database")
    job.check()
    stop_live(job)
    # Nothing in the swap looks at the Stop button, so the folder never ends up half changed.
    for folder in ("modules", "database"):
        (LIVE / folder).mkdir(exist_ok=True)
    (staged / "TFN.mod").replace(LIVE / "modules" / "TFN.mod")
    for name in STAGES.values():
        (staged / "database" / f"{name}.sqlite3").replace(LIVE / "database" / f"{name}.sqlite3")
    shutil.rmtree(staged, ignore_errors=True)
    return f"The new version is live. {start_live(job)}"


def restart_live(job):
    """Apply changed settings without a new build."""
    need_live_setup()
    need_free_port(need_docker(), live=True)
    if not (LIVE / "modules" / "TFN.mod").exists():
        raise Problem("The live server has no module yet. Use Build and start.")
    stop_live(job)
    return start_live(job)


def start_live(job):
    (LIVE / "config").mkdir(exist_ok=True)
    shutil.copy2(ROOT / "config" / "common.env", LIVE / "config" / "common.env")
    if (ROOT / "settings.tml").exists():
        shutil.copy2(ROOT / "settings.tml", LIVE / "settings.tml")
    copy_override(LIVE, [p for p in (LIVE / "env" / "env.2da", LIVE / "env" / "env_dm.2da") if p.exists()])
    job.log("Starting the live server...")
    compose(job, LIVE, "docker-compose.yml", "up", "-d")
    return f"The live server is running, ready {wait_until_ready(job, LIVE, 'docker-compose.yml')}."


def stop_live(job):
    job.log("Stopping the live server...")
    compose(job, LIVE, "docker-compose.yml", "down", "--remove-orphans")
    return "The live server is stopped."


# Scripts

def script_name(text):
    name = text.strip().lower()
    name = name[:-4] if name.endswith(".nss") else name
    if not re.fullmatch(r"\w{1,16}", name) or not (SRC / "nss" / f"{name}.nss").exists():
        raise Problem(f"There's no script called {name or 'that'} in src/nss.")
    return name


def compile_script(job, name, source=SRC / "nss", out=DEVELOPMENT):
    """Compile one script into a folder. Raises a Problem with the compiler's reason if it can't."""
    out.mkdir(parents=True, exist_ok=True)
    includes = ";".join(str(p) for p in (SRC / "nss", ROOT / "nwn-base-scripts"))
    errors = []

    def each(line):
        if "Error" in line:
            errors.append(line)

    # A bare name, because nwnsc on Linux and Mac adds the source path to the output path.
    code = job.run([tools_dir() / "nwnsc" / f"nwnsc{EXE}", "-oe", "-i", includes, "-b", out, f"{name}.nss"],
                   cwd=source, each=each, quiet=True, stuck_after=20)
    if code or not (out / f"{name}.ncs").exists():
        raise Problem(f"{name} doesn't compile.\n\n" + "\n".join(errors))


def compilable(text):
    name = script_name(text)
    if not has_main(name):
        raise Problem(f"{name} is an include, so it does nothing by itself. Pick a script that uses it.")
    return name


def check_script(job, text):
    name = compilable(text)
    compile_script(job, name, out=BUILD / "script-check")
    return f"{name} compiles."


def has_main(name):
    text = (SRC / "nss" / f"{name}.nss").read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
    return re.search(r"\b(void\s+main|int\s+StartingConditional)\s*\(", text) is not None


def sent_scripts():
    return sorted(p.stem for p in DEVELOPMENT.glob("*.ncs"))


def send_script(job, text):
    """Compile a script into the folder a running dev server checks first."""
    name = compilable(text)
    compile_script(job, name)
    return f"{name} is on the dev server now. It stays there until you build again or clear it."


def clear_sent_scripts():
    """They hide the module's own version, so a build makes them out of date."""
    for path in DEVELOPMENT.glob("*.ncs"):
        path.unlink()


# Moonglow

NO_MOONGLOW = "Couldn't download Moonglow. Close it if it's open, check your internet connection and try again."


def moonglow():
    folder = ROOT / ".tools" / "moonglow"
    return folder / ("moonglow.exe" if WIN else "Moonglow Toolset.app")


def open_moonglow(job, update=False):
    if MAC:
        # The same starter people can run themselves. It downloads, then opens.
        if job.run(["bash", ROOT / "macos_moonglow.sh", *(["update"] if update else [])]):
            raise Problem(NO_MOONGLOW)
        return "Moonglow is opening."
    # win_moonglow.bat does the same, but it would keep this job going until Moonglow is closed.
    if update or not moonglow().exists():
        job.log("Downloading the latest Moonglow Toolset...")
        if job.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                    ROOT / "tools" / "install_moonglow.ps1", "-Destination", moonglow().parent]):
            raise Problem(NO_MOONGLOW)
    subprocess.Popen([str(moonglow()), "--user-dir", str(ROOT), str(ROOT)], cwd=ROOT)
    return "Moonglow is opening."


def open_path(path):
    """Open a folder or file the way a double-click would."""
    if not path.exists():
        raise Problem(f"{path.relative_to(ROOT)} doesn't exist yet.")
    if WIN:
        os.startfile(path)
    else:
        subprocess.Popen(["open" if MAC else "xdg-open", str(path)], **hidden())
