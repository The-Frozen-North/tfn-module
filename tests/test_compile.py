"""Compiles every script for real, and checks each one that should produce code did."""
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import tfn

NWNSC = tfn.ROOT / "tools" / ("win/nwnsc/nwnsc.exe" if sys.platform == "win32" else "linux/nwnsc/nwnsc")


def compile_scripts(paths, out, include=()):
    """Compiler output for every batch that failed."""
    dirs = [a for d in (*include, tfn.NSS, tfn.BASE_NSS) for a in ("-i", str(d))]
    # Bare names, run from their own folder. The Linux nwnsc glues the whole input
    # path onto the output folder and then can't open the file.
    folders = {}
    for p in paths:
        folders.setdefault(p.parent, []).append(p.name)
    batches = [(d, names[i:i + 100]) for d, names in folders.items() for i in range(0, len(names), 100)]

    # Some syntax errors make nwnsc loop forever. The last file it names is the broken one.
    def run(batch):
        folder, names = batch
        try:
            r = subprocess.run([str(NWNSC), "-oe", *dirs, "-b", str(out), *names], cwd=folder,
                               capture_output=True, text=True, errors="replace", timeout=90)
        except subprocess.TimeoutExpired as e:
            seen = (e.stdout or b"").decode(errors="replace").strip()[-300:]
            return f"Error: the compiler got stuck in {names[0]} to {names[-1]}. Last output: {seen or 'none'}"
        return r.stdout[-4000:] + r.stderr[-1000:] if r.returncode else ""
    with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        return [text for text in pool.map(run, batches) if text]


def test_every_script_compiles(tmp_path):
    paths = tfn.files("nss")
    failed = compile_scripts(paths, tmp_path)
    errors = [line for text in failed for line in text.splitlines() if "Error" in line]
    assert not failed, "\n".join(errors or failed)
    want = {p.stem for p in paths if re.search(r"^\s*(void\s+main|int\s+StartingConditional)\s*\(",
                                               tfn.script(p), re.M)}
    assert not want - {p.stem for p in tmp_path.glob("*.ncs")}


def test_the_compiler_reports_errors(tmp_path):
    """Guards the test above: a broken script has to fail."""
    bad = tmp_path / "bad.nss"
    bad.write_text("void main() { NoSuchFunction(); }")
    assert compile_scripts([bad], tmp_path)
