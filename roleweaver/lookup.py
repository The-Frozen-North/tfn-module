"""Finds facts about whatever a player just asked, so an NPC has something true to say. Ours, not Role Weaver's.

It runs before the AI is asked and only compares words, so it takes about a millisecond and no extra AI request.

- facts.json: this module's people and places, written by hand. Always wins.
- areas/: more of the same, one file for each area. Made by dev/area_facts.py.
- places.json: which areas border each other. Made by dev/facts.py.
- wiki.db: the wider world, from the Forgotten Realms Wiki. Optional, see wiki.py.
"""
import difflib
import json
import math
import re
import sqlite3
import threading
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 4  # facts for one answer
LONGEST = 6  # words in a name

WORD = re.compile(r"[^\W_]+(?:['-][^\W_]+)*")
# Too common to mean anything when they match.
STOP = set(
    "a about after all also am an and any anyone anything are around as ask at away back be been before believe bit but by "
    "call came can come could day did do does don't down else ever every everyone far feel few find first for from get give "
    "go going gone good got had happen happened has have he hear heard hello her here hey hi him his how i i'm if in into is it "
    "it's its just keep kind know last leave left let like little live long look lot made make man many may me mean met might "
    "more most much must my name near need never new next no nobody not nothing now of off old on once one only or other our "
    "out over people place please put really right run said same say see seen she should some somebody someone something "
    "soon still stop story such sure take talk tell than thank thanks that that's the their them then there these they thing "
    "things think this those thought time to told too town try two up us use used very wait want was way we well went were "
    "what what's when where where's which while who who's whole why will with woman work world would yes yet you your "
    "you're".replace("'", "").split()
)
HERE_WORDS = re.compile(r"\b(?:here|around|nearby|this (?:place|town|village|city|district|area|tavern|inn|shop|temple))\b", re.I)
POINTS_BACK = re.compile(r"\b(?:it|he|she|they|him|her|them|there|that|those|his|its|their)\b", re.I)


def words(text):
    """Without apostrophes, because players leave them out: helms hold, baldurs gate."""
    return [w.lower().replace("'", "") for w in WORD.findall(text.replace("’", "'"))]


def key(name):
    return " ".join(words(name))


SAME = {"buy": "sell", "shop": "sell", "armor": "armour", "blacksmith": "smith", "tavern": "inn", "healer": "heal"}


def stem(word):
    word = word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word
    return SAME.get(word, word)


def topics(text):
    return {stem(w) for w in words(text)} - STOP


def spans(line, names):
    """Names in a line, longest first. A word only counts once, so Neverwinter Wood isn't Neverwinter too."""
    line, found, used = words(line), [], set()
    for size in range(LONGEST, 0, -1):
        for i in range(len(line) - size + 1):
            place = set(range(i, i + size))
            if place & used:
                continue
            for name in dict.fromkeys((" ".join(line[i:i + size]), " ".join(line[i:i + size]).removesuffix("s"))):
                if name in names:
                    found.append(name)
                    used |= place
                    break
    return found, [w for i, w in enumerate(line) if i not in used]


class Facts:
    """The module's own facts."""

    def __init__(self, folder=HERE):
        data = json.loads((folder / "facts.json").read_text(encoding="utf-8"))
        rows = data["facts"] + [row for path in sorted((folder / "areas").glob("*.json"))
                                for row in json.loads(path.read_text(encoding="utf-8"))["facts"]]
        self.rows = [dict(row, topics=topics(f"{row['where']} {row['fact']}"), text=key(f"{row['where']} {row['fact']}")) for row in rows]
        # A rare word says more about what someone wants. Lots of people sell things, but hardly anyone sells bows.
        times = Counter(w for row in self.rows for w in row["topics"])
        self.weight = {w: 4 * (1 - math.log(n) / math.log(len(self.rows) + 1)) for w, n in times.items()}
        self.names = {}
        for row in self.rows:
            for name in row["names"]:
                self.names.setdefault(key(name), []).append(row)
        self.places = json.loads((folder / "places.json").read_text(encoding="utf-8"))
        self.borders = {key(name): name for name in self.places}
        # Anything in the module is ours to tell. The wiki has the later story and would spoil it.
        self.ours = set(self.names) | set(self.borders) | {key(n) for n in data["not_from_wiki"]}
        self.alone = {n for n in self.ours if " " not in n}
        self.plot = re.compile(r"\b(?:" + "|".join(re.escape(n) for n in data["not_from_wiki"] if n != "Neverwinter") + r")\b")
        self.single = [n for n in self.names if " " not in n and len(n) > 4]

    def find(self, line, area="", only=""):
        """(facts, names that were asked about)"""
        rows = [r for r in self.rows if r["where"].startswith(only)]
        asked, rest = spans(line, self.names.keys() | self.borders.keys())
        for word in rest:  # Kendrik for Kendrack
            if len(word) > 4 and word not in STOP:
                asked += difflib.get_close_matches(word, self.single, 1, 0.8)
        said, about = {stem(w) for w in rest} - STOP, set()
        scores = []
        for place, row in enumerate(rows):
            named = [n for n in asked if row in self.names.get(n, ())]
            inside = [n for n in asked if n not in named and re.search(rf"\b{re.escape(n)}\b", row["text"])]
            shared = said & row["topics"]
            if named or (inside and shared) or len(shared) > 1:
                score = 10 * bool(named) + 2 * bool(inside) + sum(self.weight[w] for w in shared)
                scores.append((-score, place, row["fact"]))
                about.update(named)
        found = [fact for _, _, fact in sorted(scores)]
        for name in asked:
            place = self.borders.get(name)
            if place and place.startswith(only) and self.places[place]:
                found.append(f"Next to {place}: {', '.join(self.places[place])}.")
                about.add(name)
        if area and HERE_WORDS.search(line):
            # The more exact the place, the better.
            here = [r["fact"] for r in rows if r["where"] == area or area in r["names"]]
            found += here[:3]
            if self.places.get(area) and area.startswith(only):
                found.append(f"Next to {area}: {', '.join(self.places[area])}.")
        return list(dict.fromkeys(found)), asked


class Wiki:
    """The optional database that wiki.py makes. It can turn up while the service is running."""

    def __init__(self, path):
        self.path, self.db, self.lock = Path(path) if path else None, None, threading.Lock()

    def find(self, line, ours, only=""):
        """Articles about what's named in the line. `ours` is a Facts, whose people and places it stays away from."""
        blocked = ours.ours
        if not self.path or not (self.db or self.path.exists()):
            return []
        with self.lock:
            if not self.db:
                self.db = sqlite3.connect(f"file:{self.path.as_posix()}?mode=ro", uri=True, check_same_thread=False)
            tokens = words(line)
            tries = {" ".join(tokens[i:i + size]) for size in range(1, LONGEST + 1) for i in range(len(tokens) - size + 1)} - STOP
            tries |= {w.removesuffix("s") for w in tries}  # after STOP, so "was" isn't the land of Wa
            tries -= blocked | STOP
            marks = ",".join("?" * len(tries))
            rows = {r[0]: r for r in self.db.execute(
                f"SELECT name, title, text, common FROM articles WHERE name IN ({marks})", sorted(tries))}
        # A word like "bridge" has an article too. Only tell it to someone who asks what one is.
        text = " ".join(tokens)
        asking = {n for n, title, article, common in rows.values()
                  if not ours.alone & set(key(title).split()) and not ours.plot.search(article)
                  and (not common or re.search(rf"\b(?:whats?|whos?|of|about|know|seen)(?: is| are)?(?: an?| the| any)? {re.escape(n)}\b", text)
                       # Several of them. In "who leads" it's what someone does.
                       or re.search(rf"\b(?:are|of|about|know|seen)(?: the| any)? {re.escape(n)}s\b", text))}
        # Names of our own take their words with them, so Neverwinter Wood never finds an article about wood.
        found, _ = spans(line, blocked | asking)
        known = None
        if only:
            # A character who knows one region only gets wiki articles about things in its own facts there.
            written = " ".join(
                f"{r['text']} {key(' '.join(r['names']))}" for r in ours.rows if r["where"].startswith(only)
            )
            known = {n for n in asking if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", written)}
        return [f"{rows[n][1]}: {rows[n][2]}" for n in found if n in asking and n not in blocked and (known is None or n in known)]


class Lookup:
    def __init__(self, wiki_db=""):
        self.facts, self.wiki = Facts(), Wiki(wiki_db)

    def find(self, line, before="", area="", only=""):
        """Facts for a line a player said. `before` is what they said before it, for "and who runs it?"."""
        found = self._find(line, area, only)
        if not found and before and POINTS_BACK.search(line):
            found = self._find(before, "", only)
        return found[:LIMIT]

    def _find(self, line, area, only):
        facts, _ = self.facts.find(line, area, only)
        try:
            return facts + self.wiki.find(line, self.facts, only)
        except sqlite3.Error as error:  # an NPC can do without it
            print(f"ERROR Couldn't read the wiki: {error}", flush=True)
            return facts
