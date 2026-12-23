"""Quest rules that need more than one file to check."""
import pytest

import tfn

JOURNAL = tfn.journal()


@pytest.fixture(scope="module")
def sources(facts):
    """{"NN_tag": [file:owner]} for every quest slot in the module."""
    out = {}
    for name, fact in facts.items():
        for q in fact["quests"]:
            for var, value in q["vars"].items():
                if var[5:].isdigit():
                    out.setdefault(value, []).append(f"{name}:{q['owner']}")
    return out


@pytest.mark.parametrize("tag", JOURNAL)
def test_journal_entry(tag, baseline):
    quest = JOURNAL[tag]
    found = []
    if not tag.startswith(("q_", "b_")):
        found.append("tag doesn't start with q_ or b_, so logins won't restore it")
    if len(tag) > 27:
        found.append("tag is over 27 characters")
    if not quest["name"]:
        found.append("no name")
    if not any(s["end"] for s in quest["stages"].values()):
        found.append("no stage ends the quest")
    found += [f"stage {n} has no text" for n, s in quest["stages"].items() if not s["text"]]
    found += [f"stage {n} is over 99" for n in quest["stages"] if n > 99]
    baseline("journal", tag, found)


@pytest.mark.parametrize("tag", JOURNAL)
def test_every_stage_can_be_reached(tag, sources, baseline):
    """Something has to grant each stage: a quest slot, or a script that names it."""
    import re
    if not hasattr(test_every_stage_can_be_reached, "text"):
        test_every_stage_can_be_reached.text = "\n".join(
            tfn.script(p) for p in tfn.files("nss"))
    text = test_every_stage_can_be_reached.text
    found = []
    for n in JOURNAL[tag]["stages"]:
        slot = f"{n:02}_{tag}"
        by_script = re.search(rf'SetQuestEntry\s*\([^;]*"{re.escape(tag)}"\s*,\s*{n}\b', text) or f'"{slot}"' in text
        if slot not in sources and not by_script:
            found.append(f"nothing found that grants stage {n}")
    baseline("unreachable_stages", tag, found)


def test_dialogue_quest_hooks_match_a_speaker(facts, baseline):
    """A hook for slot N needs a speaker using that dialogue who has questN."""
    slots = {}
    for fact in facts.values():
        for conv, _, found in fact["speakers"]:
            slots.setdefault(conv, set()).update(found)
    for name, fact in facts.items():
        if fact.get("hooks"):
            have = slots.get(tfn.resref(name), set())
            baseline("hook_speakers", name, {f"no speaker has quest{slot} for {script}"
                                             for script, slot, _ in fact["hooks"] if int(slot) not in have})
