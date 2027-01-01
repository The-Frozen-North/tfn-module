"""Prints everything an NPC says in the game, to study how they talk before you write their voice in npcs.json.

    python dev/lines.py hen_linu               every line of their conversation and banter
    python dev/lines.py hen_linu --sample 60   60 lines spread over the whole conversation
    python dev/lines.py --find "Drogan" --sample 40       lines anywhere in the game with that text, with their numbers
    python dev/lines.py --range 54400 54900               everything between two of those numbers
    python dev/lines.py hen_linu --check       checks their examples in npcs.json: the ones without "heard" have to be
                                               in the game word for word, the others can't copy it

Someone with few lines here often has a lot more in the original campaigns. Find one of their lines, then read the numbers
around it, because a conversation is stored in one piece.

It needs the game, because most text is in its dialog.tlk. It looks in NWN_ROOT from .env. See
docs/roleweaver-voices.md.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COPIED = 5  # this many words in a row that are also in the game count as a copy


class Talk:
    """The game's text table."""

    def __init__(self, path):
        self.data = path.read_bytes()
        self.count, self.start = struct.unpack_from("<II", self.data, 12)

    def __getitem__(self, number):
        if not 0 <= number < self.count:
            return ""
        offset, size = struct.unpack_from("<II", self.data, 20 + 40 * number + 28)
        return self.data[self.start + offset:self.start + offset + size].decode("cp1252", "replace")

    def sound(self, number):
        start = 20 + 40 * number + 4
        return self.data[start:start + 16].rstrip(b"\0").decode("latin-1").lower()


def game_text():
    env = (ROOT / ".env").read_text(encoding="utf-8") if (ROOT / ".env").exists() else ""
    found = re.search(r"^NWN_ROOT=(.+)$", env, re.M)
    path = Path(found[1].strip().strip('"')) / "lang" / "en" / "data" / "dialog.tlk" if found else None
    if not path or not path.exists():
        sys.exit("ERROR I can't find the game's dialog.tlk. Set NWN_ROOT in .env.")
    return Talk(path)


def entries(npc):
    creature = json.loads((ROOT / "src/utc" / f"{npc}.utc.json").read_text(encoding="utf-8"))
    path = ROOT / "src/dlg" / f"{creature['Conversation']['value']}.dlg.json"
    return json.loads(path.read_text(encoding="utf-8"))["EntryList"]["value"] if path.exists() else []


def conversation(npc, talk):
    """What they say in their own conversation, in the order of the file."""
    out = []
    for entry in entries(npc):
        text = entry["Text"].get("value", {})
        number = entry["Text"].get("id", text.get("id", -1))
        out.append(text.get("0") or talk[number])
    return [" ".join(re.sub(r"</?Start\w*>", "", t).split()) for t in out if t.strip()]


def voiced(npc, talk):
    """Every recorded line of theirs in the whole game, campaigns included."""
    sounds = [e["Sound"]["value"].lower().rsplit("_", 1)[0] + "_" for e in entries(npc) if e.get("Sound", {}).get("value")]
    own = max(set(sounds), key=sounds.count) if sounds else None
    return list(dict.fromkeys(talk[i].strip() for i in range(talk.count) if own and talk.sound(i).startswith(own)))


def banter(npc):
    """What they say while walking around, from hen_banter."""
    code = (ROOT / "src/nss/hen_banter.nss").read_text(encoding="utf-8", errors="replace")
    block = re.search(rf'sResRef == "{npc}"\)(.*?)(?=sResRef == "|\Z)', code, re.S)
    return re.findall(r'"banter"\s*\+\s*IntToString\(nCount\),\s*"((?:[^"\\]|\\.)*)"', block[1]) if block else []


def clean(text):
    """A line the way npcs.json has it: no markers, no quotation marks and no spot for the player's name."""
    text = " ".join(re.sub(r"</?Start\w*>|^\s*\[(?:Success|Failure)\]", "", text).split())
    return re.sub(r", <FirstName>(?=[,.?!])", "", text).strip('"')


def words(text):
    return re.findall(r"[a-z']+", text.lower())


def copies(npc, lines):
    """Runs of words in the examples we wrote that are also in the game's text."""
    data = json.loads((ROOT / "roleweaver/npcs.json").read_text(encoding="utf-8"))["npcs"][npc]
    known = {tuple(w[i:i + COPIED]) for w in map(words, lines) for i in range(len(w) - COPIED + 1)}
    return [(e["says"], " ".join(w[i:i + COPIED])) for e in data.get("examples", []) if "heard" in e for w in [words(e["says"])]
            for i in range(len(w) - COPIED + 1) if tuple(w[i:i + COPIED]) in known]


def made_up(npc, talk, lines):
    """Examples that should be real lines but aren't in the game."""
    data = json.loads((ROOT / "roleweaver/npcs.json").read_text(encoding="utf-8"))["npcs"][npc]
    known = {clean(t) for t in lines} | {clean(talk[i]) for i in range(talk.count)}
    return [e["says"] for e in data.get("examples", []) if "heard" not in e and e["says"] not in known]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("npc", nargs="?")
    p.add_argument("--find", metavar="TEXT")
    p.add_argument("--range", nargs=2, type=int, metavar=("FROM", "TO"))
    p.add_argument("--sample", type=int, default=0, metavar="N")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.find or args.range:
        talk = game_text()
        low, high = args.range or (0, talk.count - 1)
        found = [f"{i}  {' '.join(talk[i].split())}" for i in range(low, high + 1)
                 if talk[i].strip() and (not args.find or args.find.lower() in talk[i].lower())]
        print("\n".join(found[::max(1, len(found) // args.sample) if args.sample else 1]))
        return
    if not args.npc:
        p.error("say who, or use --find or --range")
    if not (ROOT / "src/utc" / f"{args.npc}.utc.json").exists():
        sys.exit(f"ERROR There's no creature called {args.npc}.")
    talk = game_text()
    said, walking, spoken = conversation(args.npc, talk), banter(args.npc), voiced(args.npc, talk)
    if args.check:
        found = [f"COPIED '{run}' in: {line}" for line, run in copies(args.npc, said + walking + spoken)]
        found += [f"NOT IN THE GAME: {line}" for line in made_up(args.npc, talk, said + walking + spoken)]
        print("\n".join(found) or "All good.")
        sys.exit(1 if found else 0)
    step = max(1, len(said) // args.sample) if args.sample else 1
    print(f"CONVERSATION ({len(said)} lines)\n" + "\n".join(said[::step]))
    print(f"\nBANTER ({len(walking)} lines)\n" + "\n".join(walking))
    print(f"\nRECORDED ({len(spoken)} lines)\n" + "\n".join(spoken))


if __name__ == "__main__":
    main()
