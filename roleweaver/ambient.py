"""Small dialogue cues derived from the two speakers' delivered lines."""

import re


def name_forms(label):
    """Include common short addresses such as Berna in Berna the Quartermaster."""
    parts = label.split()
    if not parts:
        return r"(?!)"
    titles = {
        "captain",
        "sir",
        "lady",
        "lord",
        "master",
        "mistress",
        "brother",
        "sister",
    }
    short = parts[1] if len(parts) > 1 and parts[0].lower() in titles else parts[0]
    forms = [label]
    if short != label and short.lower() not in {"a", "an", "the"}:
        forms.append(short)
    return "(?:" + "|".join(map(re.escape, forms)) + ")"


def conversation(rows, turn, partner):
    """Remove transport labels without changing saved testimony or its ownership."""
    history = []
    for row in rows[-10:]:
        text = row["text"]
        if row["speaker"] == "player":
            text = re.sub(r"^.{1,80}? (?:reported|said) \(unverified\): ", "", text)
        history.append(dict(speaker=row["speaker"], text=text))

    # Don't count this conversation toward familiarity halfway through it.
    prior = history[:-turn] if turn else history
    familiar = all(
        sum(row["speaker"] == side for row in prior) >= 2 for side in ("npc", "player")
    )
    introduction = re.compile(
        r"\b(?:call me|my name is|my name's|i'm|i am)\s+"
        + name_forms(partner)
        + r"(?=$|[\s,!.?:])",
        re.I,
    )
    known = familiar or any(
        row["speaker"] == "player"
        and introduction.search(re.sub(r"\*[^*]*\*", "", row["text"]))
        for row in history
    )
    if turn == 2:
        cue = (
            "Give the last remark a brief payoff in your own voice. Answer any question, "
            "concede a point or land a gentle joke. End here, without a new question."
        )
    elif turn == 1:
        cue = (
            "React to the exact words or gesture you just heard. Answer the question if there was one. "
            "Add a specific preference, objection, practical detail or dry joke. Avoid echoing the opener."
        )
    else:
        cue = (
            "Pick up a specific loose end from your earlier words together. Ask how it went, "
            "tease gently or reconsider a detail. Don't recap or repeat it. If that topic is spent, switch naturally. "
            if prior
            else "Start mid-thought, as if the listener is beside you. "
        )
        cue += (
            "Give them something concrete to respond to from what you see or care about. "
            "Let a small want, worry or difference of opinion come through. Skip general wisdom and duty reports."
        )
    return history, known, cue


def omit_address(text, partner):
    """Catch stray direct addresses while leaving *gestures toward a named NPC* intact."""
    name = name_forms(partner)
    parts = re.split(r"(\*[^*]*\*)", text)
    for i in range(0, len(parts), 2):
        words = parts[i]
        if not re.search(name, words, re.I):
            continue
        words = re.sub(r"^\s*" + name + r"\s*[,!?:.]+\s*", "", words, flags=re.I)
        words = re.sub(
            r"(\b(?:hello|hey|hi|thanks|thank you|morning|evening)|,)\s+"
            + name
            + r"(?=\s*[,!?.:]|\s*$)",
            r"\1",
            words,
            flags=re.I,
        )
        words = re.sub(r",(?=\s*[,!?.:]|\s*$)", "", words).strip()
        if words and not parts[i].lstrip().startswith(words):
            words = words[0].upper() + words[1:]
        parts[i] = words
    return " ".join(part.strip() for part in parts if part.strip())
