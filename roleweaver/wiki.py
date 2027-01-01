"""Downloads the Forgotten Realms Wiki and makes a small database of it for lookup.py. Ours, not Role Weaver's.

Off unless ROLEWEAVER_WIKI=y. It all lives in the "wiki" folder of the service's data folder:

- a .zip or .md dump. One that's already there is used, and nothing is downloaded. If there are several, the newest wins.
- wiki.db, made from the dump. It's only made again when the dump changes. It's enough by itself, so the dump can go.

To get a newer wiki, put a dump made with https://github.com/geospatial-grimoire/forgotten-realms-wiki-parser there.

The text is from https://forgottenrealms.fandom.com and its authors, under CC BY-SA. Don't commit it to this repo.
"""
import hashlib
import io
import os
import re
import sqlite3
import sys
import threading
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

from .lookup import key

# One exact version, so nobody can change what our NPCs say by changing that repo.
URL = ("https://raw.githubusercontent.com/geospatial-grimoire/forgotten-realms-wiki-parser/"
       "03f7f7824a036a31e87028087116773537954623/script/output/forgottenrealms_pages.zip")
SHA256 = "8a500d2c34ba7baf7045b0591bcbf529767061f0f5241e66514caa14744bd214"
LARGEST = 100_000_000
VERSION = "1"  # raise it when build() changes, so everyone's wiki.db is made again

NOW = 1372  # the year in the module. What comes later hasn't happened.
LONGEST = 320  # letters kept from an article
KNOWN = 2000  # letters in an article about something well known. An innkeeper in Cormyr gets less, and nobody here knows him.

YEAR = re.compile(r"\b(1[0-9]{3})(?:s| ?[-–] ?\d+)?(?= ?DR\b|[,.;) ])")
LATER = re.compile(r"\b(?:15(?:th)? century|late 14(?:th)? century|spellplague|second sundering|sundering|fifth edition|4e|5e)\b", re.I)
# Articles about our own world: books, games and the people who made them.
OUTSIDE = re.compile(
    r"\b(?:video game|computer game|role-?playing game|board game|novel|novella|short story|anthology|sourcebook|supplement|"
    r"accessory|campaign setting|comic|magazine|trilogy|paperback|hardcover|published|publisher|author of|writer|freelance|"
    r"Dungeons & Dragons|D&D|Wizards of the Coast|TSR|BioWare|Obsidian|Larian|expansion pack|adventure module|episode|"
    r"edition|podcast|web series|film)\b")
# Spells and rules. Plague is a spell there.
RULES = re.compile(r"^[^.]*\b(?:was|were)\b[^.]*\b(?:spell|cantrip|feat|invocation|domain|class feature|psionic power|skill)\b")
TITLE = re.compile(r"[/:]|\b(?:disambiguation|List of|timeline|1[0-9]{3}|DR)\b")


def source(folder):
    """The newest dump in the folder, or nothing."""
    found = [p for p in folder.glob("*") if p.suffix.lower() in (".zip", ".md") and p.is_file()]
    return max(found, key=lambda p: p.stat().st_mtime) if found else None


def stamp(dump):
    info = dump.stat()
    return f"{VERSION} {dump.name} {info.st_size} {int(info.st_mtime)}"


def made_from(db):
    if not db.exists():
        return None
    try:
        connection = sqlite3.connect(db)
        try:
            return connection.execute("SELECT stamp FROM source").fetchone()[0]
        finally:
            connection.close()
    except (sqlite3.Error, TypeError):
        return None


def download(folder, url=URL, sha256=SHA256):
    """Gets the dump. It only takes its real name once all of it is there and it's the one we expect."""
    target, part = folder / "forgottenrealms_pages.zip", folder / "download.part"
    digest, size = hashlib.sha256(), 0
    try:
        with urllib.request.urlopen(url, timeout=60) as answer, part.open("wb") as out:
            while block := answer.read(1 << 20):
                size += len(block)
                if size > LARGEST:
                    raise ValueError("The wiki download is far bigger than it should be")
                digest.update(block)
                out.write(block)
        if digest.hexdigest() != sha256:
            raise ValueError("The wiki download isn't the file we expected")
        os.replace(part, target)
    finally:
        part.unlink(missing_ok=True)
    return target


def lines(dump):
    if dump.suffix.lower() == ".md":
        with dump.open(encoding="utf-8", errors="replace") as text:
            yield from text
        return
    with zipfile.ZipFile(dump) as box:
        name = next(n for n in box.namelist() if n.lower().endswith(".md"))
        with box.open(name) as raw:
            yield from io.TextIOWrapper(raw, encoding="utf-8", errors="replace")


def articles(dump):
    """(title, address, first paragraph, length) for each article. A title is a heading with its address under it."""
    title = address = intro = heading = ""
    size = 0
    for line in lines(dump):
        line = line.strip()
        if line.startswith("# "):
            heading = line[2:].strip()
        elif line.startswith("> Article source:") and heading:
            if title and intro:
                yield title, address, intro, size
            title, address, intro, heading, size = heading, line.split(":", 1)[1].strip(), "", "", 0
            continue
        size += len(line)
        if line and not intro and len(line) > 60 and line[0] not in "#>|*-" and not line.startswith(("For ", "This article")):
            intro = line
    if title and intro:
        yield title, address, intro, size


def shorten(text):
    """The sentences that are true in the year of the module, up to LONGEST letters."""
    text = re.sub(r"\[\d+\]|\*+", "", text)
    text = re.sub(r"\b(\d+) century", r"\1th century", text)  # the dump drops the th
    text = re.sub(r"\(\s*[,;]?\s*", "(", text).replace("()", "")
    text = re.sub(r"\s+([,.;:)])", r"\1", re.sub(r"\s+", " ", text)).strip()
    kept = ""
    for number, sentence in enumerate(re.split(r"(?<=[.!?])\s+(?=[A-Z\"'])", text)):
        late = LATER.search(sentence) or any(int(y) > NOW for y in YEAR.findall(sentence))
        joined = re.search(r"[a-z]{3}[A-Z][a-z]", sentence)  # a footnote ran into the text
        # The dump lost some dates and leaves half a sentence: "in Mirtul of the."
        broken = re.search(r"\b(?:the|in|of|by|from|until|since|during)[,.]", sentence)
        if late or broken or joined:
            if number == 0:
                return ""  # the whole article is about something later
            continue
        if kept and len(kept) + len(sentence) > LONGEST:
            break
        kept += " " * bool(kept) + sentence
    if len(kept) > LONGEST * 1.5:
        kept = kept[:LONGEST].rsplit(" ", 1)[0] + "..."
    return kept


def wanted(title, intro):
    return not TITLE.search(title) and not OUTSIDE.search(intro) and not RULES.search(intro)


def build(dump, db):
    """Makes the database. Returns how many articles are in it."""
    rows, sizes, first = {}, {}, {}
    for title, address, intro, size in articles(dump):
        name = key(re.sub(r"\s*\([^)]*\)$", "", title))
        # "Helm (deity)" is found by Helm, unless there's an article that is just called that.
        if (name and size >= KNOWN and wanted(title, intro) and (name not in rows or "(" not in title)
                and (text := shorten(intro))):
            rows[name] = [title, address, text]
            word = name.split()[0]
            if name != word and "'s" not in title and size > sizes.get(word, 0):
                sizes[word], first[word] = size, name
    # Drizzt finds Drizzt Do'Urden. The longest article gets the short name.
    short = {w: n for w, n in first.items() if w not in rows and len(w) > 3}
    # A name the wiki itself mostly writes without a capital is an ordinary word.
    small, big = Counter(), Counter()
    single = {n for n in rows if " " not in n} | set(short)
    for line in lines(dump):
        for word in re.findall(r"[^\W\d_]+(?:['-][^\W\d_]+)*", line):
            if word.lower() in single:
                (small if word.islower() else big)[word.lower()] += 1
    rows.update({w: rows[n] for w, n in short.items() if small[w] * 20 < big[w]})
    part = db.with_suffix(".part")
    part.unlink(missing_ok=True)
    connection = sqlite3.connect(part)
    try:
        with connection:
            connection.execute("CREATE TABLE articles (name TEXT PRIMARY KEY, title TEXT, address TEXT, text TEXT, common INTEGER)")
            connection.executemany("INSERT INTO articles VALUES (?,?,?,?,?)",
                                   ((n, *row, int(small[n] > big[n])) for n, row in rows.items()))
            connection.execute("CREATE TABLE source (stamp TEXT)")
            connection.execute("INSERT INTO source VALUES (?)", (stamp(dump),))
    finally:
        connection.close()
    os.replace(part, db)
    return len(rows)


def prepare(folder, fetch=download):
    """Makes sure wiki.db is there and up to date. Returns what it did, for the log."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    db, dump = folder / "wiki.db", source(folder)
    have = made_from(db)
    if have and (not dump or have == stamp(dump)):
        return "The wiki is ready."
    got = "" if dump else "Downloaded the wiki. "
    dump = dump or fetch(folder)
    return f"{got}Made wiki.db from {dump.name}, with {build(dump, db):,} articles."


def start(folder):
    """Does it in the background, because the first time takes a minute. NPCs talk without it until then."""
    def work():
        try:
            print(prepare(folder), flush=True)
        except Exception as error:
            print(f"ERROR The wiki isn't available, so NPCs go by this module's own facts: {error}", flush=True)

    if not (Path(folder) / "wiki.db").exists():
        print("Getting the wiki, this once. It takes a minute or so.", flush=True)
    thread = threading.Thread(target=work, name="wiki", daemon=True)
    thread.start()
    return thread


if __name__ == "__main__":
    print(prepare(sys.argv[1]))
