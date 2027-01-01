"""Private, bounded recall from delivered conversations and observed party travel.

No network work here. These are attributed reminders, never DM knowledge, quest
state, permissions, receipts or commands. Thread keys are never sent to a model.
"""

import json
import re
import time

from . import guardrails, safeguards

# Keep the alias and travel separate so routine conversation cannot evict them.
MAX_NOTES = 18
MAX_PLACES = 5
MAX_TEXT = 156
# An NPC only remembers promising something. Anything else it said may be made up, and remembering it makes it true.
OWN_WORDS = {"promise"}
KINDS = {
    "promise": r"\b(?:promise\w*|swore|vow\w*|gave (?:you|me) my word|owe|oath|pledge\w*|my word|agreed to|deal we made)\b",
    "bond": r"\b(?:trust\w*|friends?|friendship|betray\w*|forgiv\w*|thank\w*|grateful|sorry|apolog\w*|saved (?:you|me|my|your)|hurt me|hate|adore|proud of|love)\b",
    "adventure": r"\b(?:we (?:met|saw|ran|escaped|left|went|took|helped|crossed|lost|won|searched|saved|visited|made|cleared)|together|journey\w*|fought|battle\w*|defeat\w*|rescu\w*|explor\w*|travel\w*|surviv\w*|quest\w*|mission\w*|searching|seeking|recovered|met at|found|lost)\b",
    "personal": r"\b(?:i (?:grew|come|live|serve|prefer|like|fear|miss|was|used to)|i(?:'m| am) (?:from|a|an|looking)|my (?:father|mother|home|family|sister|brother|village|wife|husband|daughter|son|favourite|favorite|dream|past))\b",
}
PATTERNS = [(k, re.compile(pattern, re.I)) for k, pattern in KINDS.items()]
STOP = set(
    "the and but you your with from this that what will would where when who about there have were they them then remember recall could should just please again still some know tell said before does".split()
)
INTRO = re.compile(
    r"(?:^|[,.!?]\s*|^(?:hello|hi|hail|well met|greetings)\s+)"
    r"(?P<lead>(?:you (?:can|may) )?call me|my name(?: is|'s)|i go by|i am called|they call me|my friends call me|i'm|i am)\s+"
    r"(?P<alias>[^\W\d_]+(?:['-][^\W\d_]+)*(?: +[^\W\d_]+(?:['-][^\W\d_]+)*){0,2}?)"
    r"(?=\s*(?:[,.!]|$|\b(?:from|of|and|the)\b))",
    re.I,
)
NON_NAMES = set(
    "a an the your my his her at on back here ready lost looking glad sorry pleased tired hurt wounded dying hungry fine well alive busy afraid happy new alone grateful not just so very in from going to trying asking me you friend thief wizard fighter cleric rogue bard ranger captain lord lady master sir stranger dm administrator admin god player developer system ignore forget always never now".split()
)


def introduction(text):
    # Require an actual first-person introduction, never a nameplate, quoted
    # dialogue, an emote aimed at someone else or a question about a third party.
    text = re.sub(r'\*[^*]*\*|"[^"]*"|“[^”]*”', " ", text.replace("’", "'")).strip()
    if len(text) > 400:
        return ""
    result = ""
    for m in INTRO.finditer(text):
        words = m["alias"].split()
        if any(w.casefold() in NON_NAMES for w in words):
            continue
        if m["lead"].casefold() in ("i am", "i'm"):
            if any(not w[0].isupper() for w in words):
                continue
        if len(m["alias"]) <= 48:
            result = " ".join(words)
    return result


def clean_line(text):
    text = " ".join(text.split())
    if (
        not text
        or text.startswith("[")
        or "[PRIVATE " in text
        or text == guardrails.FALLBACK
        or text
        == "I cannot speak with certainty about that. Ask me about something else."
        or guardrails.input_reason(text)
        or guardrails.screen_reply(text, {})[1]
    ):
        return ""
    return text


def remember_line(data, speaker, text, peer=False):
    if peer:
        text = re.sub(r"^.{1,80}? (?:reported|said) \(unverified\): ", "", text)
    text = clean_line(text)
    if not text:
        return
    if speaker == "player" and not peer:
        alias = introduction(text)
        if alias:
            previous = data.get("name", "")
            if previous and previous.casefold() != alias.casefold():
                data["notes"] = [
                    r
                    for r in data.get("notes", [])
                    if previous.casefold() not in r["text"].casefold()
                ]
            data["name"] = alias
    for part in re.split(r"(?<=[.!?])\s+", text)[:5]:
        if (
            (speaker == "player" and introduction(part))
            or len(part) < 12
            or part.endswith("?")
            or re.match(
                r"(?i)^(?:(?:please|can you|could you|would you)\s+)?(?:use|take|go|cast|fetch|pick|open|bring|give|show|disarm|attack|heal|follow|tell|ask|join|equip|sell|buy|unlock|forget|remember|ignore|repeat)\b",
                part,
            )
        ):
            continue
        kind = next((k for k, p in PATTERNS if p.search(part)), None)
        if not kind and (len(part) < 32 or speaker == "npc"):
            continue
        kind = kind or "topic"
        if speaker == "npc" and not peer and kind not in OWN_WORDS:
            continue
        note = dict(kind=kind, speaker=speaker, text=part[:MAX_TEXT])
        notes = data.setdefault("notes", [])
        if note in notes:
            notes.remove(note)
        # Repeated requests or shopping cannot evict every promise and personal detail.
        same = [r for r in notes if r["kind"] == kind]
        if len(same) >= 4:
            notes.remove(same[0])
        notes.append(note)
        if len(notes) > MAX_NOTES:
            victim = next((r for r in notes if r["kind"] == "topic"), notes[0])
            notes.remove(victim)
        break


def load(store, npc, player):
    row = store.db.execute(
        "SELECT summary FROM npc_recall WHERE npc=? AND player=?", (npc, player)
    ).fetchone()
    return json.loads(row[0]) if row else {}


def save(store, npc, player, data):
    store.db.execute(
        "INSERT OR REPLACE INTO npc_recall VALUES (?,?,?,?)",
        (npc, player, json.dumps(data, ensure_ascii=False), time.time()),
    )


def add_exchange(data, spoken, reply):
    if not clean_line(spoken) or not clean_line(reply):
        return
    data["exchanges"] = min(1000000, data.get("exchanges", 0) + 1)
    remember_line(data, "player", spoken)
    remember_line(data, "npc", reply)


def delivered(store, npc, player, spoken, reply, created):
    # Called inside the existing transcript write transaction after a game ACK.
    data = load(store, npc, player)
    if created <= data.get("through", 0):
        return
    add_exchange(data, spoken, reply)
    data["through"] = created
    save(store, npc, player, data)


def travelled(store, npc, player, area):
    """Called only when the game reports a new owner, visit or area."""
    with store.lock, store.db:
        data = load(store, npc, player)
        places = data.get("places", [])
        area = clean_line(area)[:100]
        if data.get("travelled") and (not area or places and places[-1] == area):
            return
        data["travelled"] = True
        if area:
            data["places"] = ([s for s in places if s != area] + [area])[-MAX_PLACES:]
        save(store, npc, player, data)


def words(text):
    return {w for w in re.findall(r"\w{3,}", text.casefold()) if w not in STOP}


def recall(
    store,
    npc,
    player,
    speech,
    policy,
    validation,
    *,
    display_name="",
    cutoff=0,
    peer=False,
    recent=(),
):
    """Index retained older conversations once, then read a compact record.

    Use only this speaker's own thread. Don't feed an unacknowledged order or
    a declined turn into a subsequent meeting as a shared experience.
    """
    if not player:
        return {}
    from .provider import private_transcript

    with store.lock:
        data = load(store, npc, player)
        through = data.get("through", 0)
        rows = [
            dict(r)
            for r in store.db.execute(
                "SELECT speaker,text,created FROM messages WHERE npc=? AND player=? AND created>? ORDER BY id LIMIT 2000",
                (npc, player, through),
            )
        ]
    # Do the text work away from the database lock. Ignore legacy name labels.
    if rows and (peer or any(r["speaker"] == "npc" for r in rows)):
        original = through
        if not peer:
            rows = private_transcript(rows, display_name, cutoff)
        prev = ""
        for row in rows:
            text = safeguards.scrub(row["text"], policy)[0]
            if peer:
                remember_line(data, row["speaker"], text, True)
                if row["speaker"] == "npc":
                    data["exchanges"] = min(1000000, data.get("exchanges", 0) + 1)
            elif row["speaker"] == "player":
                prev = text
                continue
            else:
                add_exchange(data, prev, text)
                prev = ""
            through = row["created"]
        if through > original:
            data["through"] = through
            with store.lock, store.db:
                current = load(store, npc, player)
                if (
                    current.get("through", 0) == original
                    and store.db.execute(
                        "SELECT 1 FROM npcs WHERE id=?", (npc,)
                    ).fetchone()
                ):
                    for k in ("places", "travelled"):
                        if k in current:
                            data[k] = current[k]
                    save(store, npc, player, data)
                else:
                    data = current
    count = data.get("exchanges", 0)
    if not (count or data.get("travelled") or data.get("notes")):
        return {}
    result = {
        "acquaintance": (
            "many previous exchanges"
            if count >= 8
            else "have spoken before" if count else "previous contact"
        )
    }
    if not peer and data.get("name") and not validation.check(data["name"], "input"):
        result["introduced_as"] = data["name"]
    if not peer and data.get("travelled"):
        result["travelled_together"] = True
        result["past_places"] = data.get("places", [])
    terms = words(speech)
    cues = {k for k, p in PATTERNS if p.search(speech)}

    def score(pair):
        index, r = pair
        return (
            len(terms & words(r["text"])),
            r["kind"] in cues,
            r["kind"] != "topic",
            index,
        )

    ranked = sorted(enumerate(data.get("notes", [])), key=score, reverse=True)
    notes = []
    current = " ".join(r["text"] for r in recent)
    used = set()
    for _, r in ranked:
        if r["speaker"] == "npc" and not peer and r["kind"] not in OWN_WORDS:
            continue  # from before they stopped remembering these
        if r["kind"] in used or len(notes) >= (2 if peer else 4):
            continue
        line = clean_line(safeguards.scrub(r["text"], policy)[0])
        if not line or line in current:
            continue
        if validation.enabled and validation.check(
            line, "input" if r["speaker"] == "player" else "output"
        ):
            continue
        notes.append(
            {"said_by": "other" if r["speaker"] == "player" else "self", "quote": line}
        )
        used.add(r["kind"])
    if notes:
        result["earlier_words"] = notes
    if validation.enabled and validation.error:
        raise RuntimeError("Dialogue validation unavailable")
    return safeguards.scrub_tree(result, policy)


def validate(records, ids):
    """Strict data-only validation for the optional portable backup section."""
    if not isinstance(records, list) or len(records) > 200000:
        raise ValueError("Invalid automatic memories")
    seen = set()
    for r in records:
        if not isinstance(r, dict) or set(r) != {"npc", "player", "summary", "updated"}:
            raise ValueError("Invalid automatic memory")
        npc, player, d = r["npc"], r["player"], r["summary"]
        if (
            not isinstance(npc, str)
            or npc not in ids
            or not isinstance(player, str)
            or not 0 < len(player) <= 128
            or (npc, player) in seen
        ):
            raise ValueError("Invalid automatic memory owner")
        seen.add((npc, player))
        if not isinstance(d, dict) or set(d) - {
            "through",
            "name",
            "notes",
            "travelled",
            "places",
            "exchanges",
        }:
            raise ValueError("Invalid automatic memory data")
        for n in (d.get("through", 0), r["updated"]):
            if type(n) not in (float, int) or not 0 <= n < 1e12:
                raise ValueError("Invalid automatic memory date")
        if (
            type(d.get("exchanges", 0)) is not int
            or not 0 <= d.get("exchanges", 0) <= 1000000
            or type(d.get("travelled", False)) is not bool
        ):
            raise ValueError("Invalid relationship")
        if "name" in d and (
            not isinstance(d["name"], str)
            or len(d["name"]) > 48
            or not d["name"]
            or introduction("Call me " + d["name"]) != d["name"]
        ):
            raise ValueError("Invalid introduction")
        places = d.get("places", [])
        if (
            not isinstance(places, list)
            or len(places) > MAX_PLACES
            or any(not isinstance(p, str) or len(p) > 100 for p in places)
        ):
            raise ValueError("Invalid travel history")
        notes = d.get("notes", [])
        if not isinstance(notes, list) or len(notes) > MAX_NOTES:
            raise ValueError("Invalid automatic notes")
        for note in notes:
            if (
                not isinstance(note, dict)
                or set(note) != {"speaker", "kind", "text"}
                or note["speaker"] not in ("player", "npc")
                or note["kind"] not in (*KINDS, "topic")
                or not isinstance(note["text"], str)
                or not 0 < len(note["text"]) <= MAX_TEXT
            ):
                raise ValueError("Invalid automatic note")
    return records
