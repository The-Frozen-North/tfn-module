"""Has an AI write facts about every area, from the game's own files and the wiki, for the NPCs who talk with AI.

    python dev/area_facts.py status     what's done and what's left
    python dev/area_facts.py run        Haiku does one area after another until nothing is left, and commits as it goes
    python dev/area_facts.py run 3      only the next 3
    python dev/area_facts.py run --only highcliff lith --no-commit      these areas again, to try something out
    python dev/area_facts.py read       every fact so far, to read through

run needs Claude Code. Every answer it gets, and what was wrong with it, is in .build/area-facts/log. To use another AI, or to do it by hand, repeat these two until next says "All done":

    python dev/area_facts.py next       puts all there is to know about one area in .build/area-facts/sheet.md
    python dev/area_facts.py save       checks .build/area-facts/draft.json. If it's good, it goes in roleweaver/areas
    python dev/area_facts.py later      leaves this area for the end, when it won't come right

An area is done when roleweaver/areas has a file for it, so you can stop at any time. If the area changes in the game, it
comes up again. What the AI has to do is in dev/area_facts.md, and the plan is in docs/plans/area-facts-plan.md.

It needs the game, because most of what people say is in its dialog.tlk. It looks in NWN_ROOT from .env.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from functools import cached_property
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "dev")]
import facts as borders  # noqa: E402
import lines  # noqa: E402
from roleweaver import wiki  # noqa: E402
from roleweaver.lookup import STOP, key, topics, words  # noqa: E402

AREAS = ROOT / "roleweaver/areas"
GUIDE = ROOT / "dev/area_facts.md"
WORK = ROOT / ".build/area-facts"
SPEECH = 5000  # letters of what one person says
SHORTEST, LONGEST = 30, 260  # letters in a fact
SAME = 0.7  # this much of a fact in one we have means it adds nothing
COPIED = 8  # this many words in a row that are also in the wiki count as a copy
TRIES = 5
COMMIT_EVERY = 10

# Anyone can hear these lines. Every other condition is about a quest, and would give it away.
ANYONE = re.compile(r"^$|^nw_d2_(?!\w*intl$)|^dlg_chk_talked$|^dlg_q_chk_eli\d?$")
# What someone says once you've done something for them.
AFTER = re.compile(r"^dlg_q_")
STRENGTH = re.compile(r"_(?:weak|moderate|strong|high|low|easy|hard|\d+)$|\d+$")
# The short names of some spawn groups. None means it would give something away or says nothing.
GROUPS = {"luskan": "Luskan soldiers", "lizard": "lizardfolk", "behold": "beholders", "mindfly": "mind flayers", "shaddru": "shadow druids",
          "hobgob": "hobgoblins", "trog": "troglodytes", "gel cubes": "gelatinous cubes", "rats bats": "rats and bats",
          "wolf north": "wolves", "wolf winter": "winter wolves", "wolf dire": "dire wolves", "wolves dire": "dire wolves",
          "bear polar": "polar bears", "spider forest": "spiders", "undead": "the walking dead", "wildlife": "deer and other game",
          "polar wildlife": None, "helms hold ext": None, "elementf moderat": None, "raven": None, "stinger": "stingers"}
# An article about a person has to be about one from around here. There are two Gorts.
REGION = re.compile(r"Sword Coast|Neverwinter|Luskan|Port Llast|Highcliff|Thundertree|Helm's Hold|Icewind|Lith My'athar|Mere of Dead Men")
RACES = ("dwarf", "elf", "gnome", "halfling", "half-elf", "half-orc", "human")
STOCK = {"Melee": "melee weapons", "Range": "bows, crossbows and ammunition", "Armor": "armor", "Apparel": "clothes, boots, belts and cloaks",
         "Scroll": "scrolls", "Potion": "potions", "Wand": "wands", "Jewel": "rings and amulets", "Trap": "traps",
         "Misc": "odds and ends"}
# What the wiki says happened to someone mostly hasn't happened yet.
FATE = re.compile(r"\b(?:killed|slain|murder\w*|died|dies|death|betray\w*|executed|hanged|defeated|destroyed|secretly|covert\w*|"
                  r"kidnap\w*|abduct\w*|traitor|disguised?)\b", re.I)


def value(row, name):
    return borders.value(row, name)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def plain(text):
    """For comparing quotes: no markers, and every kind of quotation mark and space is the same."""
    text = re.sub(r"</?Start\w*>", "", text).replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(text.split())


def short(name):
    """Highcliff - Inn of Good Omens is called Inn of Good Omens."""
    return name.split(" - ")[-1]


class World:
    """Everything the game and the wiki say."""

    def __init__(self, talk=None, dump=None):
        self.talk, self.dump = talk, dump
        self.known = load(ROOT / "roleweaver/facts.json")
        self.secret = re.compile(r"\b(?:" + "|".join(map(re.escape, self.known["secret"])) + r")\b")
        self.names = {}
        for path in sorted((ROOT / "src/are").glob("*.are.json")):
            name = self.text(load(path).get("Name"))
            if name and not name.startswith(("_", "z_", "On a ")) and (ROOT / f"src/git/{resref(path)}.git.json").exists():
                self.names[resref(path)] = name
        self.places = borders.places()

    def text(self, field):
        """A piece of text in a game file. Most are only a number in dialog.tlk."""
        inside = (field or {}).get("value")
        if not isinstance(inside, dict):
            return str(inside or "")
        number = (field or {}).get("id", inside.get("id", -1))
        return inside.get("0") or (self.talk[number] if self.talk and number >= 0 else "")

    @cached_property
    def placed(self):
        """{area: [everyone who stands there and can talk]}"""
        out = {}
        for area in self.names:
            here = {}
            for c in value(load(ROOT / f"src/git/{area}.git.json"), "Creature List") or []:
                name = " ".join(filter(None, (self.text(c.get("FirstName")).strip(), self.text(c.get("LastName")).strip())))
                talk = (value(c, "Conversation") or "").lower()
                if name and talk and talk != "gossip":
                    here.setdefault(name, dict(c, talk=talk))
            out[area] = here
        return out

    @cached_property
    def common(self):
        """Names like Waitress and Cat, which are in more than one area."""
        seen = Counter(name for here in self.placed.values() for name in here)
        return {name for name, times in seen.items() if times > 1}

    @cached_property
    def lower(self):
        """Words the game writes without a capital, so they aren't names."""
        if not self.talk:
            return set()
        text = self.talk.data[self.talk.start:].decode("cp1252", "replace")
        return set(re.findall(r"\b[a-z]{2,}\b", text))

    @cached_property
    def articles(self):
        return {key(title): (title, intro) for title, _, intro, _ in wiki.articles(self.dump)} if self.dump else {}

    def hidden(self, name):
        return bool(self.secret.search(name)) or any(name == h or name.startswith(h + " - ") for h in self.known["hidden_places"])

    def people(self, area):
        return {n: c for n, c in self.placed[area].items() if n not in self.common and not self.secret.search(n)}

    def work(self):
        """The areas to do: everywhere outdoors, and indoors where someone with a name lives. The rest are quests."""
        return [a for a, name in self.names.items() if not self.hidden(name) and (name in self.places or self.people(a))]

    def says(self, conversation):
        """What someone says to anyone who asks, in the order they'd say it."""
        path = ROOT / f"src/dlg/{conversation}.dlg.json"
        if not path.exists():
            return []
        file = load(path)
        said, heard = value(file, "EntryList"), value(file, "ReplyList")
        queue, seen, out = [("npc", link) for link in value(file, "StartingList")], set(), []
        for kind, link in queue:  # it grows while we go through it
            spot = (kind, value(link, "Index"))
            if spot in seen or not ANYONE.match((value(link, "Active") or "").lower()):
                continue
            seen.add(spot)
            node = (said if kind == "npc" else heard)[spot[1]]
            if AFTER.match((value(node, "Script") or "").lower()):
                continue
            if kind == "npc":
                text = plain(self.text(node.get("Text")))
                if text and text not in out:
                    out.append(text)
            queue += [("pc" if kind == "npc" else "npc", next_) for next_ in value(node, "RepliesList" if kind == "npc" else "EntriesList") or []]
        return out

    def roams(self, git):
        """Kinds of creatures that are really spawned here, from the area's own variables."""
        own = {value(v, "Name"): value(v, "Value") for v in value(git, "VarTable") or []}
        kinds = [own.get(f"random{n}") for n in range(1, 10) if own.get(f"random{n}_spawns")]
        kinds = [STRENGTH.sub("", k.lower()).removeprefix("ud_").replace("_", " ") for k in kinds if isinstance(k, str)]
        kinds = [GROUPS.get(k, k) for k in kinds if not k.startswith("commoner")]
        return [k for k in dict.fromkeys(kinds) if k]

    def stock(self, creature):
        shop = next((value(v, "Value") for v in value(creature, "VarTable") or [] if value(v, "Name") == "merchant"), None)
        path = ROOT / f"src/nss/{shop}.nss"
        if not shop or not path.exists():
            return ""
        code = re.sub(r"/\*.*?\*/|//[^\n]*", "", path.read_text(encoding="utf-8", errors="replace"), flags=re.S)
        if "LOOT_TYPE_ANY" in code:
            return "a bit of everything, and buys what people bring in"
        found = set(re.findall(r'"_(Melee|Range|Armor|Apparel|Scroll|Potion|Wand|Jewel|Trap|Misc)', code))
        found |= {w.capitalize() for w in re.findall(r"LOOT_TYPE_(?:WEAPON_)?(MELEE|RANGE|ARMOR|APPAREL|SCROLL|POTION|WAND|JEWEL|TRAP|MISC)", code)}
        return ", ".join(STOCK[w] for w in STOCK if w in found)

    def to_cover(self, area):
        """What needs a fact, or a reason why not."""
        known = {key(n) for row in self.known["facts"] for n in row["names"]}
        people = [n for n in self.people(area) if not any(re.search(rf"\b{re.escape(k)}\b", key(n)) for k in known)]  # Olgerd the Merchant
        name = self.names[area]
        return [name] * (key(name) not in known and key(short(name)) not in known) + people

    def game(self, area):
        name = self.names[area]
        git = load(ROOT / f"src/git/{area}.git.json")
        notes = [self.text(w.get("MapNote")) for w in value(git, "WaypointList") or [] if value(w, "HasMapNote")]
        signs = []
        for o in value(git, "Placeable List") or []:
            label, about = plain(self.text(o.get("LocName"))), plain(re.sub(r"\s*\n\s*", "; ", self.text(o.get("Description")).strip()))
            if "sign" in (label + (value(o, "Conversation") or "") + (value(o, "TemplateResRef") or "")).lower() and about:
                signs.append(f"{label}: {about}" if label != about else about)
        inside = [n for n in self.names.values() if n.startswith(name + " - ") and not self.hidden(n)]
        out = [f"Area: {name}"]
        for title, rows in (("Next to it", self.places.get(name, [])), ("Names on its map", notes),
                            ("Places inside it", inside), ("What lives in the open there", self.roams(git) if name in self.places else []),
                            ("Signs", signs)):
            rows = [r for r in dict.fromkeys(rows) if r and not self.hidden(r)]
            if rows:
                out.append(f"{title}:\n" + "\n".join("- " + r for r in rows))
        for person, c in self.people(area).items():
            race, sex = value(c, "Race"), {0: "man", 1: "woman"}.get(value(c, "Gender"), "")
            rows = [f"## {person}", " ".join(filter(None, (sex, RACES[race] if race in range(len(RACES)) else "")))]
            if self.stock(c):
                rows.append("Sells " + self.stock(c))
            rows.append("Looks: " + (plain(self.text(c.get("Description"))) or "nothing written"))
            size = 0
            for line in self.says(c["talk"]):
                size += len(line)
                if size > SPEECH:
                    break
                if not self.secret.search(line):
                    rows.append("Says: " + line)
            out.append("\n".join(rows))
        return "\n\n".join(out)

    def wider(self, area):
        """{title: what the wiki says} about the places and people here, without what comes after 1372."""
        blocked = {key(n) for n in self.known["not_from_wiki"]}
        rank = r"^(?:Captain|Elder|Instructor|Gate Captain|Guard Captain|High Wizard|The)\s+"
        people = [n for p in self.people(area) for n in (p, re.sub(rank, "", p)) if " " in n or n.lower() not in self.lower]
        out = {}
        places = [n for n in self.names[area].split(" - ") if n.lower() not in self.lower]  # Healer, Blacksmith
        for name in dict.fromkeys(map(key, [*places, *people])):
            title, intro = self.articles.get(name, ("", ""))
            text = wiki.shorten(intro) if title and name not in blocked and wiki.wanted(title, intro) else ""
            if text and not self.secret.search(text) and (name not in map(key, people) or REGION.search(text)):
                out[title] = text
        return out


def resref(path):
    return path.name.split(".")[0]


def mark(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def saved(area):
    path = AREAS / f"{area}.json"
    return load(path) if path.exists() else None


def put_off():
    path = WORK / "later.json"
    return load(path) if path.exists() else []


def left(world):
    """Areas without facts, or that changed since. The ones that wouldn't come right are last."""
    later = put_off()
    todo = [a for a in world.work() if (saved(a) or {}).get("seen") != mark(world.game(a))]
    return sorted(todo, key=lambda a: later.index(a) + 1 if a in later else 0)


def sheet(world, area):
    cover, wider, before = world.to_cover(area), world.wider(area), saved(area)
    if before and before["seen"] == mark(world.game(area)):
        before = None  # nothing changed, so it's being done again from the start
    near = {key(n) for n in [*world.names[area].split(" - "), *world.people(area)]}
    known = [r["fact"] for r in world.known["facts"] if (r["where"] + " - ").startswith(world.names[area] + " - ") or near & {key(n) for n in r["names"]}]
    parts = [
        f"# {world.names[area]}",
        "# TO COVER\n\n" + ("\n".join("- " + n for n in cover) or "Nothing has to be covered. Add facts if something useful is missing."),
        "# ALREADY KNOWN\n\nDon't write these again.\n\n" + ("\n".join("- " + f for f in known) or "Nothing yet."),
        "# THE GAME\n\n" + world.game(area),
        "# THE WIKI\n\n" + ("\n".join(f"- {t}: {text}" for t, text in wider.items()) or "Nothing about this area."),
    ]
    if before:
        parts.insert(3, "# LAST TIME\n\nThe area changed since this was written. Keep what's still true.\n\n"
                     + json.dumps({k: before[k] for k in ("facts", "skipped", "ask")}, indent=1, ensure_ascii=False))
    return "\n\n".join(parts) + "\n"


def runs(text, size):
    found = words(text)
    return {tuple(found[i:i + size]) for i in range(len(found) - size + 1)}


def problems(world, area, draft):
    """What's wrong with a draft, each in a sentence the AI can act on."""
    shape = {"area": str, "facts": list, "skipped": dict, "ask": list}
    if not isinstance(draft, dict) or any(not isinstance(draft.get(k), t) for k, t in shape.items()):
        return ['The JSON needs "area" (text), "facts" (list), "skipped" (object) and "ask" (list).']
    if draft["area"] != world.names[area]:
        return [f'"area" has to be "{world.names[area]}".']
    game, wider, cover = plain(world.game(area)), world.wider(area), world.to_cover(area)
    people, out = world.people(area), []
    places = {w for n in [*world.names.values(), *world.places] if not world.hidden(n) for w in words(n)}
    places |= {w for r in world.known["facts"] for w in words(" ".join(r["names"]) + " " + r["fact"])}
    known = {key(n) for r in world.known["facts"] for n in r["names"]}
    starts = {key(n.split(" - ")[0].rsplit(" ", i)[0]) for n in world.names.values() for i in (0, 1) if " " in n.split(" - ")[0]}
    for number, row in enumerate(draft["facts"], 1):
        here = f"Fact {number}: "
        fields = {"about": str, "names": list, "fact": str, "game": str}
        if not isinstance(row, dict) or any(not isinstance(row.get(k), t) or not row[k] for k, t in fields.items()):
            out.append(here + 'it needs "about", "names", "fact" and "game", and none of them empty.')
            continue
        if extra := set(row) - {*fields, "wiki"}:
            out.append(here + f"remove {', '.join(sorted(extra))}.")
        fact, names, titles = row["fact"], row["names"], row.get("wiki", [])
        if not all(isinstance(n, str) and n for n in names) or not isinstance(titles, list):
            out.append(here + '"names" and "wiki" are lists of text.')
            continue
        if row["about"] not in (*cover, *people, world.names[area], "place"):
            out.append(here + f'"about" has to be a name from TO COVER, or "place". "{row["about"]}" is neither.')
        if not SHORTEST <= len(fact) <= LONGEST:
            out.append(here + f"it has {len(fact)} letters. It needs {SHORTEST} to {LONGEST}.")
        same = next((r["fact"] for r in world.known["facts"] if {*map(key, names)} & {*map(key, r["names"])} and topics(fact) and len(topics(fact) & topics(r["fact"])) >= SAME * len(topics(fact))), None)
        if same:
            out.append(here + f'we already know that: "{same}" Leave it out, and put its name in "skipped" if it is in TO COVER.')
        if not any(key(n) in key(fact) for n in names):
            out.append(here + 'none of its "names" is in the fact. Say who or what it is about.')
        for name in names:
            if key(name) not in key(game):
                out.append(here + f'nobody in THE GAME says the name "{name}". Use only names that are there.')
            elif (name not in people and key(name) not in starts and key(name) not in known
                  and all(w in world.lower or w in STOP for w in words(name))):
                out.append(here + f'"{name}" could be anywhere, so leave it out of "names". Use a name only this one has, or the name of the bigger place it is in.')
        if len(words(row["game"])) < 3 or plain(row["game"]).lower() not in game.lower():
            out.append(here + f'this isn\'t in THE GAME word for word: "{row["game"]}". Copy a piece of one line, without the word in front such as "Says:".')
        for title in titles:
            if title not in wider:
                out.append(here + f'THE WIKI has nothing called "{title}".')
        source = game + " " + " ".join(f"{t} {wider[t]}" for t in titles if t in wider)
        allowed = set(words(source)) | places
        for token in re.finditer(r"(?<![\w'])[A-Z][\w'’-]*|\b\d+\b", fact):
            word = words(token[0])[0]
            if not {word, word.removesuffix("s")} & allowed and word not in world.lower | STOP:
                out.append(here + f'"{token[0]}" isn\'t in THE GAME' + (" or the wiki articles you named" if titles else "") + ". Don't add anything.")
        if secret := world.secret.search(fact):
            out.append(here + f'"{secret[0]}" gives a quest away. Write it without that, or leave it out.')
        if titles and (fate := FATE.search(fact)):
            out.append(here + f'"{fate[0]}" sounds like something the wiki knows and people here don\'t. Leave it out.')
        if any(int(y) > wiki.NOW for y in re.findall(r"\b1[3-9]\d\d\b", fact)):
            out.append(here + f"it is {wiki.NOW} here. Later years haven't happened.")
        copied = runs(fact, COPIED) & set().union(*(runs(t, COPIED) for t in wider.values()))
        if copied:
            out.append(here + f'this is copied from the wiki: "{" ".join(sorted(copied)[0])}". Say it in your own words.')
    told = {r.get("about") for r in draft["facts"] if isinstance(r, dict)}
    for name in cover:
        if name not in told and not (isinstance(draft["skipped"].get(name), str) and len(draft["skipped"][name]) > 9):
            out.append(f'"{name}" has no fact. Write one, or put "{name}" in "skipped" with the reason.')
    out += [f'"skipped" has "{name}", which isn\'t in TO COVER. Remove it.' for name in draft["skipped"] if name not in cover]
    if any(not isinstance(a, str) for a in draft["ask"]):
        out.append('"ask" is a list of sentences.')
    return out


def write(world, area, draft):
    facts = [{"about": r["about"], "names": r["names"], "where": world.names[area], "fact": r["fact"], "game": r["game"],
              **({"wiki": r["wiki"]} if r.get("wiki") else {})} for r in draft["facts"]]
    AREAS.mkdir(exist_ok=True)
    data = {"area": world.names[area], "seen": mark(world.game(area)), "facts": facts, "skipped": draft["skipped"], "ask": draft["ask"]}
    (AREAS / f"{area}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    if area in put_off():
        (WORK / "later.json").write_text(json.dumps([a for a in put_off() if a != area]), encoding="utf-8")


def read_json(text):
    """The JSON in an answer, with or without something around it."""
    start, end = text.find("{"), text.rfind("}")
    try:
        return json.loads(text[start:end + 1])
    except ValueError as error:
        return f"That isn't JSON I can read: {error}"


CHECK = """You check facts that someone else wrote for a game. Below are the facts, and the sheet they were written from.

A fact is wrong if any part of it isn't on the sheet, if it mixes two people or places up, if it turns a rumour or an opinion
into a truth, or if it says more than the line it was taken from. Another way of saying the same thing is fine. So is leaving
things out. If the game and the wiki disagree, the game is right.

Answer with JSON only: {"wrong": {"2": "The sheet says she sells bows, not armor."}}
Use the number of the fact. If they are all right, answer {"wrong": {}}
"""


def ask(prompt, model):
    claude = shutil.which("claude")
    if not claude:
        sys.exit("ERROR I can't find Claude Code. Install it, or use next and save with another AI.")
    with tempfile.TemporaryDirectory() as empty:  # so it doesn't read this project's CLAUDE.md each time
        # It can't use any tools. It only reads what we send and answers.
        answer = subprocess.run(
            [claude, "-p", "--model", model, "--tools", "", "--strict-mcp-config", "--no-session-persistence",
             "--system-prompt", "You turn game files into short facts. You never add anything of your own. Answer with JSON only."],
            input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=empty)
    if answer.returncode:
        sys.exit(f"ERROR Claude stopped: {(answer.stderr or answer.stdout).strip()[:500]}\nWhat's done is saved. Run it again to carry on.")
    return answer.stdout


def wrong(world, area, draft, model):
    """A second look by someone who didn't write it."""
    if not draft["facts"]:
        return []
    numbered = "\n".join(f"{i}. {r['fact']}" for i, r in enumerate(draft["facts"], 1))
    answer = read_json(ask(f"{CHECK}\n# FACTS\n\n{numbered}\n\n{sheet(world, area)}", model))
    found = answer.get("wrong") if isinstance(answer, dict) else None
    if not isinstance(found, dict):
        return ["The second look gave no answer. Send the same facts again."]
    return [f"Fact {number}: {why}" for number, why in found.items()]


def one(world, area, model):
    """Writes the facts of one area. False if it wouldn't come right."""
    first = f"{GUIDE.read_text(encoding='utf-8')}\n\n{sheet(world, area)}\nAnswer with the JSON only."
    prompt, found = first, []
    log = WORK / "log" / f"{area}.md"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(sheet(world, area), encoding="utf-8", newline="\n")
    for number in range(1, TRIES + 1):
        text = ask(prompt, model)
        draft = read_json(text)
        found = [draft] if isinstance(draft, str) else problems(world, area, draft) or wrong(world, area, draft, model)
        with log.open("a", encoding="utf-8", newline="\n") as out:
            out.write(f"\n# ANSWER {number}\n\n{text.strip()}\n\n" + ("\n".join("- " + p for p in found) or "Accepted.") + "\n")
        if not found:
            write(world, area, draft)
            return True
        print(f"  try {number}: {found[0]}" + f" (and {len(found) - 1} more)" * (len(found) > 1), flush=True)
        prompt = (f"{first}\n\n# YOUR LAST ANSWER\n\n{text}\n\n# WHAT'S WRONG WITH IT\n\n" + "\n".join("- " + p for p in found)
                  + "\n\nFix only that, keep the rest, and answer with the whole JSON again.")
    return False


def git(*command):
    return subprocess.run(["git", *command], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def commit():
    if not git("status", "--porcelain", "--", "roleweaver/areas").stdout.strip():
        return
    git("add", "--", "roleweaver/areas")
    done = git("commit", "-m", "More facts about areas for the Role Weaver NPCs", "--", "roleweaver/areas")
    print("Committed." if not done.returncode else f"ERROR Couldn't commit: {(done.stderr or done.stdout).strip()}", flush=True)


def delay(area):
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "later.json").write_text(json.dumps([a for a in put_off() if a != area] + [area]), encoding="utf-8")


def run(world, limit, model, only=(), commits=True):
    if commits and git("branch", "--show-current").stdout.strip() in ("master", "main", ""):
        sys.exit("ERROR Switch to a branch of your own first. This commits what it writes.")
    if unknown := [a for a in only if a not in world.work()]:
        sys.exit(f"ERROR Not an area to do: {', '.join(unknown)}. Use the file names from src/are, such as highcliff.")
    todo, done, stuck = list(only) or left(world), 0, []
    todo = todo[:limit] if limit else todo
    try:
        while todo:
            stuck, before = [], done
            for area in todo:
                print(f"{world.names[area]}", flush=True)
                if one(world, area, model):
                    done += 1
                    if commits and done % COMMIT_EVERY == 0:
                        commit()
                else:
                    delay(area)
                    stuck.append(area)
            if limit or only or done == before:
                break
            todo = stuck  # once more, for as long as that helps
    except KeyboardInterrupt:
        sys.exit("\nStopped. What's done is saved. Run it again to carry on.")
    finally:
        if commits and done:
            commit()
    print(f"\n{done} done, {len(left(world))} left.")
    if stuck:
        print("These wouldn't come right. Do them by hand with next and save:\n" + "\n".join("  " + world.names[a] for a in stuck))


def dump():
    folder = ROOT / ".build/roleweaver/wiki"
    folder.mkdir(parents=True, exist_ok=True)
    if not wiki.source(folder):
        print("Downloading the wiki, once.", flush=True)
        wiki.download(folder)
    wiki.prepare(folder)  # dev/talk.py uses what this makes
    return wiki.source(folder)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("status", "run", "read", "next", "save", "later"))
    p.add_argument("areas", nargs="?", type=int, default=0, help="how many areas to run")
    p.add_argument("--model", default="haiku")
    p.add_argument("--only", nargs="+", default=[], metavar="AREA", help="run these, done or not")
    p.add_argument("--no-commit", action="store_true")
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    files = sorted(AREAS.glob("*.json"))
    if args.what == "read":
        for path in files:
            data = load(path)
            print(f"\n{data['area']}  ({path.name})")
            print("\n".join([f"  {r['fact']}" for r in data["facts"]] + [f"  QUESTION {a}" for a in data["ask"]]))
        return
    world = World(lines.game_text(), dump())
    todo = left(world)
    if args.what == "status":
        rows = [load(f) for f in files]
        print(f"{len(world.work()) - len(todo)} of {len(world.work())} areas done, with {sum(len(r['facts']) for r in rows)} facts "
              f"and {sum(len(r['ask']) for r in rows)} questions for you.")
        print("\n".join(f"  {world.names[a]}{'  (changed since)' if saved(a) else ''}" for a in todo))
        for path in files:
            if resref(path) not in world.work():
                print(f"  {path.name} is for an area that's gone or hidden now. Delete it.")
        return
    if args.what == "run":
        return run(world, args.areas, args.model, args.only, not args.no_commit)
    if not todo:
        return print("All done")
    area = todo[0]
    WORK.mkdir(parents=True, exist_ok=True)
    draft = WORK / "draft.json"
    if args.what == "later":
        delay(area)
        draft.unlink(missing_ok=True)
        return print(f"{world.names[area]} is at the end now.")
    if args.what == "next":
        draft.unlink(missing_ok=True)
        (WORK / "sheet.md").write_text(sheet(world, area), encoding="utf-8", newline="\n")
        return print(f"{len(todo)} left. Next is {world.names[area]}.\nRead .build/area-facts/sheet.md\nWrite .build/area-facts/draft.json")
    if not draft.exists():
        sys.exit("ERROR Write .build/area-facts/draft.json first.")
    data = read_json(draft.read_text(encoding="utf-8"))
    found = [data] if isinstance(data, str) else problems(world, area, data)
    if found:
        print(f"Not saved. Fix .build/area-facts/draft.json:\n" + "\n".join("- " + f for f in found))
        sys.exit(1)
    write(world, area, data)
    draft.unlink()
    print(f"Saved roleweaver/areas/{area}.json. {len(todo) - 1} left.")


if __name__ == "__main__":
    main()
