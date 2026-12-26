"""Read-only party context and memories scoped to the same player's companions."""

import hashlib
import json
from . import story


def identity(world, salt, owner):
    if not world or not isinstance(owner, str) or not 1 <= len(owner) <= 256:
        return ""
    return hashlib.sha256(
        (world + "|" + salt + "|party|" + owner).encode()
    ).hexdigest()[:32]


def shared_owner(a, b):
    return bool(
        a.get("party_context_protocol") == b.get("party_context_protocol") == 1
        and a.get("player_companion")
        and b.get("player_companion")
        and a.get("party_owner")
        and a.get("party_owner") == b.get("party_owner")
        and a.get("party_identity")
        and a.get("party_identity") == b.get("party_identity")
    )


def context(raw):
    value = story.context(raw)
    rows = value.get("quests", [])
    if value.get("read_only_quests") is not True or not isinstance(rows, list):
        rows = []
    quests = []
    for row in rows[:64]:
        if (
            not isinstance(row, dict)
            or type(row.get("stage")) is not int
            or row["stage"] <= 0
            or not isinstance(row.get("journal"), str)
            or not row["journal"].strip()
        ):
            continue
        quests.append(
            dict(
                title=str(row.get("title", "Current objective"))[:120],
                journal=row["journal"][:2400],
                stage=row["stage"],
                completed=row.get("completed") in (1, True),
            )
        )
        if len(json.dumps(quests)) > 12000:
            quests.pop()
            break
    return dict(
        protocol=1,
        token="party-discussion",
        actions=[],
        read_only_quests=True,
        quests=quests,
        knowledge_scope="Only the shared owner's currently reached journal entries. Missing quests and later stages are unknown. Discussion cannot advance objectives or grant rewards.",
    )


def thread(scope, peer):
    return "party:" + scope + ":" + peer


def relationship(store, actor, peer, scope):
    key = thread(scope, peer)
    rows = store.transcript(actor, key, 32)
    with store.lock:
        counts = dict(
            store.db.execute(
                "SELECT speaker,COUNT(*) FROM messages WHERE npc=? AND player=? GROUP BY speaker",
                (actor, key),
            )
        )
    exchanges = min(counts.get("npc", 0), counts.get("player", 0))
    return dict(
        remembered_exchanges=exchanges,
        familiarity=(
            "new acquaintances"
            if exchanges < 3
            else (
                "getting acquainted"
                if exchanges < 8
                else "familiar travelling companions"
            )
        ),
        shared_conversations=[dict(speaker=r["speaker"], text=r["text"]) for r in rows],
        guidance="Let warmth, humour, disagreements and friendship grow from what was actually said. Familiarity is not automatic trust or affection. Respect both personalities. A companion's account is attributed testimony, not independently verified fact. Do not invent shared history or know their unsaid background.",
    )


def topic_hint(info, current_story):
    topics = ["surroundings", "background"]
    if any(not q["completed"] for q in current_story["quests"]):
        topics.insert(0, "quest")
    topic = topics[info["remembered_exchanges"] % len(topics)]
    return {
        "quest": "Discuss one current concern or possible next step from the shared player's reached journal. Speak as a companion, not a quest log. Suggest, wonder or ask for your partner's opinion, without assuming any future outcome.",
        "surroundings": "Comment on one detail you can currently see, the place you are travelling through or a companion's observable condition. Use the fresh perception snapshot. Do not invent weather, sounds, dangers, hidden rooms or encounters.",
        "background": "Ask about your companion's interests or background, or share a small non-secret detail of your own established personal background or preferences. Your own profile is not permission to reveal future quest information. Let the other character answer for themselves. Do not invent biography when none is supplied.",
    }[topic]


def prompt(info, current_story, turn):
    if turn:
        return "Answer your travelling companion's last remark naturally. Add a brief thought, practical suggestion or gentle humour grounded in your own personality and the current observations. Do not change the subject into a generic greeting. One spoken sentence, at most 20 words."
    return (
        topic_hint(info, current_story)
        + " Build naturally on prior shared conversation and vary the subject. One spoken sentence, ideally 8–15 words and at most 20."
    )
