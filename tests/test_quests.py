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


SCRIPT_QUEST_CALLS = [
    # (pattern, what it does). Group 1 is the tag, group 2 the stage if there is one.
    (r'\b(?:Get|Set)QuestEntry\s*\([^,;()]*,\s*"([^"]*)"\s*(?:,\s*(\d+)\s*)?\)', "quest call"),
    (r'\bGetQuestEntry\s*\([^,;()]*,\s*"([^"]*)"\s*\)\s*(?:==|!=|>=|<)\s*(\d+)', "stage comparison"),
    (r'\b(?:Add|Remove)JournalQuestEntry\s*\(\s*"([^"]*)"\s*(?:,\s*(\d+))?', "journal call"),
    (r'"(\d\d?)_([qb]_[a-z0-9_]+)"', "stage string"),
]


def quest_references(text):
    """[(tag, stage or None, kind)] for every quest a script names in a literal."""
    import re
    found = []
    for pattern, kind in SCRIPT_QUEST_CALLS:
        for m in re.finditer(pattern, text):
            if kind == "stage string":
                found.append((m[2], int(m[1]), kind))
            else:
                found.append((m[1], int(m[2]) if m[2] else None, kind))
    return found


@pytest.mark.parametrize("path", [p for p in tfn.files("nss") if not tfn.VENDORED.match(p.stem)],
                         ids=lambda p: p.stem)
def test_scripts_name_real_quests(path, baseline):
    found = []
    for tag, stage, kind in quest_references(tfn.script(path)):
        if tag not in JOURNAL:
            found.append(f"{kind} names missing journal quest {tag!r}")
        elif stage and stage not in JOURNAL[tag]["stages"]:
            found.append(f"{kind} uses stage {stage} of {tag}, which it doesn't have")
    baseline("script_quest_references", path.name, found)


def test_quest_reference_patterns():
    """Guards the patterns above against silently matching nothing."""
    text = '''
        if (GetQuestEntry(oPC, "q_a") == 3) SetQuestEntry(oPC, "q_b", 2);
        AddJournalQuestEntry("q_c", 4, oPC); SetLocalString(OBJECT_SELF, "quest1", "05_b_d");
    '''
    assert sorted(quest_references(text), key=str) == sorted([
        ("q_a", None, "quest call"), ("q_a", 3, "stage comparison"), ("q_b", 2, "quest call"),
        ("q_c", 4, "journal call"), ("b_d", 5, "stage string")], key=str)
