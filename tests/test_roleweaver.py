"""Role Weaver, the NPC AI: the switch, the IDs, and Role Weaver's service with a pretend game and AI."""
import importlib.util
import json
import re
import sys
import time
import zipfile

import pytest

import tfn

sys.path.insert(0, str(tfn.ROOT))
from roleweaver import actions, conversation, inventory, lookup, provider, run, story, wiki  # noqa: E402
from roleweaver.service import Service  # noqa: E402

QWEN = {"ROLEWEAVER_URL": "http://192.168.1.5:8080/v1", "ROLEWEAVER_MODEL": "m", "ROLEWEAVER_API_KEY": "k"}


def respawned():
    return set(re.findall(r'TFNRespawnHenchman\("(\w+)"\)', (tfn.NSS / "hen_respawn.nss").read_text()))


def talkers():
    return set(constant("RW_NPCS").strip(",").split(","))


def constant(name):
    text = (tfn.NSS / "rw_settings.nss").read_text(encoding="utf-8")
    return re.search(rf'const string {name} = "([^"]+)";', text)[1]


class Redis:
    """Just enough to catch what the service sends to the game."""

    def __init__(self):
        self.sent = []

    def call(self, name, key, *rest):
        if name in ("RPUSH", "LPUSH"):
            self.sent.append(json.loads(rest[0]))


@pytest.fixture
def app(tmp_path):
    a = Service(tmp_path / "data", run.settings(QWEN))
    a.redis = Redis()
    run.seed(a)
    yield a
    a.close()


def say(app, text, monkeypatch, answer="", player="SECRETKEY:Arlen Moss", state=None, **extra):
    """A player says something to Tomi. Returns what the AI was told and what the game was told to do."""
    prompts = []

    def attempt(url, body, headers, timeout, limit, decode, config=None):
        prompts.append(json.loads(body)["messages"])
        return decode({"choices": [{"message": {"content": answer}}]})

    monkeypatch.setattr(provider, "_attempt", attempt)
    base = dict(npc="hen_tomi", session="s", epoch=1, tick=10, world="tfn")
    app.last_reply.clear()
    app.event({**base, "kind": "state", "mode": "auto", "object": "a1", "area": "Trade of Blades", "combat": 0,
               "dead": 0, "possessed": 0, "nearby_players": 1, "player_companion": 0, "perception_protocol": 3,
               "perception_tick": 10, "surroundings": [], **(state or {})})
    app.redis.sent.clear()
    say.count += 1
    app.event(dict(base, kind="chat", event_id=f"s:{say.count}", player=player, listener="b2", text=text,
                   speech_format=1, conversation_revision=app.conversation_revision, **extra))
    end = time.monotonic() + 10
    while app.busy and time.monotonic() < end:
        time.sleep(0.01)
    sent = [c for c in app.redis.sent if c["kind"] in ("say", "field_order", "item_order")]
    for c in sent:
        app.event(dict(base, kind="ack", request=c["request"], ok=1))
    return prompts, sent


say.count = 0


def test_every_henchman_can_talk():
    assert constant("RW_NPCS").endswith(",")
    assert respawned() <= talkers()


def test_every_talker_exists_and_has_a_personality(app):
    assert {p["id"] for p in app.store.list_npcs()} == talkers()
    for name in talkers():
        blueprint = json.loads((tfn.ROOT / "src/utc" / f"{name}.utc.json").read_text(encoding="utf-8"))
        assert blueprint["Tag"]["value"] == name
    for p in app.store.list_npcs():
        assert p["mode"] == "auto" and all(p[k] for k in ("name", "role", "personality", "voice", "lore", "guidance"))


def test_the_service_and_the_game_use_the_same_names():
    assert (run.WORLD, run.PREFIX) == (constant("RW_WORLD"), constant("RW_REDIS_PREFIX"))


def test_it_is_off_by_default():
    config = (tfn.ROOT / "config" / "common.env").read_text(encoding="utf-8")
    assert re.findall(r"TFN_ROLEWEAVER=(\w+)", config) == ["n"]
    assert "TFN_ROLEWEAVER=y" not in (tfn.ROOT / "docker-compose-dev.yml").read_text(encoding="utf-8")


def test_dashboard_changes_survive_a_restart(app, monkeypatch):
    app.store.save(dict(app.store.get("hen_tomi"), voice="Whispers."))
    lore, rows = run.profiles()
    monkeypatch.setattr(run, "profiles", lambda: (lore, [dict(r, voice="New.") for r in rows]))
    run.seed(app)
    assert app.store.get("hen_tomi")["voice"] == "Whispers."
    assert app.store.get("hen_linu")["voice"] == "New."


def test_only_henchmen_say_they_are_for_hire():
    rows = {r["id"]: r for r in run.profiles()[1]}
    assert "for hire" not in run.profiles()[0] and "for hire" in rows["hen_tomi"]["lore"]


@pytest.mark.parametrize("url, kind", [
    ("https://api.openai.com/v1", "openai"), ("http://192.168.1.5:8080/v1", "lmstudio"),
    ("http://host.docker.internal:8080/v1", "lmstudio"), ("https://openrouter.ai/api/v1", ""),
])
def test_addresses(url, kind):
    assert run.provider(url) == kind


def test_the_ai_never_gets_cd_keys_or_character_names(app, monkeypatch):
    said = say(app, "Who are you?", monkeypatch, "Tomi, at your service.")
    assert [c["text"] for c in said[1]] == ["Tomi, at your service."]
    again = say(app, "Say that again?", monkeypatch, "Still Tomi.")
    sent = json.dumps([said[0], again[0]])
    assert "SECRETKEY" not in sent and "Arlen" not in sent and "Trade of Blades" in sent
    assert "Tomi, at your service." in json.dumps(again[0])


def test_memories_are_kept_apart(app, monkeypatch):
    say(app, "My favourite colour is purple.", monkeypatch, "Good choice.")
    prompts, _ = say(app, "Hello.", monkeypatch, "Hi.", player="OTHERKEY:Arlen Moss")
    assert "purple" not in json.dumps(prompts)


def field(**target):
    return dict(targets=[dict(dict(kind="chest", name="Old Chest", metres=3, open=0, trap=0), **target)],
                spells=[dict(name="Bless", left=1, mask=3)], creatures=[dict(kind="leader", name="Arlen", wounded=0)],
                kits=0, potions=0, pack=[], combat=0)


def test_orders_only_work_for_whoever_hired_them(app, monkeypatch):
    hired = {"player_companion": 1, "party_owner_key": "SECRETKEY:Arlen Moss"}
    _, sent = say(app, "Tomi, open the chest", monkeypatch, "Right away.", state=hired, field_orders=field())
    assert [c["order_action"] for c in sent] == ["order:0:open"]
    _, sent = say(app, "Tomi, open the chest", monkeypatch, "I'd need hiring first.")
    assert [c["order_action"] for c in sent] == [""]


def test_orders_in_a_fight_skip_the_talking(app, monkeypatch):
    prompts, sent = say(app, "Tomi, cast Bless on me", monkeypatch, state={"player_companion": 1, "combat": 1},
                        field_orders=dict(field(), combat=1, targets=[]))
    assert not prompts and [(c["kind"], c["order_action"]) for c in sent] == [("field_order", "order:cast:0:0")]


def test_gestures_play_once_the_line_is_said(app, monkeypatch):
    hello = dict(kind="hello", npc="", session="s", epoch=0, tick=10, world="tfn", actions_protocol=6,
                 conversation_protocol=2, conversation_revision=app.conversation_revision)
    app.event(hello)
    prompts, sent = say(app, "Tomi, take a bow", monkeypatch, '{"speech": "Ta-da!", "action": "gesture:bow"}')
    assert [c["text"] for c in sent] == ["Ta-da!"] and "gesture:salute" in json.dumps(prompts)
    done = [c for c in app.redis.sent if c["kind"] == "controlled_action"]
    assert [(c["npc"], c["action"], c["target"]) for c in done] == [("hen_tomi", "gesture", "bow")]


def test_a_local_ai_can_think_out_loud_before_its_answer(app, monkeypatch):
    answer = 'The operation is "order:0:open". Here goes.\n\n{"speech": "Right away.", "action": "order:0:open"}'
    hired = {"player_companion": 1, "party_owner_key": "SECRETKEY:Arlen Moss"}
    prompts, sent = say(app, "Tomi, open the chest", monkeypatch, answer, state=hired, field_orders=field())
    assert len(prompts) == 1 and [(c["text"], c["order_action"]) for c in sent] == [("Right away.", "order:0:open")]


@pytest.mark.parametrize("thought", [
    "I need to answer as Tomi. The user asked about the plague, so keep it under 25 words.",
    '{"speech": "The user wants a story. Stay in character.", "action": ""}',
    '{"speech": "Good, keep it. Hmm, wait. That last line doesn\'t fit here. Good, keep it.", "action": ""}',
])
def test_a_local_ai_never_says_its_thoughts_out_loud(app, monkeypatch, thought):
    app.event(dict(kind="hello", npc="", session="s", epoch=0, tick=10, world="tfn", actions_protocol=6,
                   conversation_protocol=2, conversation_revision=app.conversation_revision))
    prompts, sent = say(app, "Does it ever get to you?", monkeypatch, thought)
    assert len(prompts) == 2 and not [c for c in sent if "user" in c["text"]]


def test_a_local_ai_never_says_its_thoughts_when_there_are_no_gestures(app, monkeypatch):
    app.action_config["npcs"]["hen_tomi"]["gestures"] = []
    prompts, sent = say(app, "You go first.", monkeypatch, "No. Let me try again in character: Fine!")
    assert len(prompts) == 2 and not [c for c in sent if "character" in c["text"]]
    prompts, sent = say(app, "You go first.", monkeypatch, "Fine!")
    assert len(prompts) == 1 and [c["text"] for c in sent] == ["Fine!"]


def test_examples_of_how_someone_sounds_reach_the_ai(app, monkeypatch):
    lines = run.examples()["hen_tomi"]
    prompt = say(app, "Hello.", monkeypatch, "Oy!")[0][-1][0]["content"]
    assert all((f"They: {e['heard']}\nYou: {e['says']}" if "heard" in e else "\n- " + e["says"]) in prompt for e in lines)
    assert prompt.index("LINES OF YOURS") < prompt.index("HOW YOU SOUND")
    app.examples = {}
    assert lines[0]["says"] not in say(app, "Hello.", monkeypatch, "Oy!")[0][-1][0]["content"]


def test_an_npc_can_have_their_own_reply_length(monkeypatch):
    data = run.load()
    del data["npcs"]["hen_linu"]["length"]
    monkeypatch.setattr(run, "load", lambda: data)
    rows = {r["id"]: r["guidance"] for r in run.profiles()[1]}
    own = data["npcs"]["hen_tomi"]["length"]
    assert own in rows["hen_tomi"] and data["length"] not in rows["hen_tomi"]
    assert data["length"] in rows["hen_linu"] and own not in rows["hen_linu"]


def test_every_henchman_has_examples_of_their_own():
    seen = set()
    for npc, row in run.load()["npcs"].items():
        says = [e["says"] for e in row.get("examples", [])]
        real = [e["says"] for e in row["examples"] if "heard" not in e]
        assert len(real) >= 6 and not [line for line in real if "<" in line], f"{npc} needs lines from the game"
        assert len(says) - len(real) >= 15, f"{npc} needs examples, see docs/roleweaver-voices.md"
        assert not seen.intersection(says) and len(set(says)) == len(says), f"{npc} repeats an example"
        seen.update(says)


def test_gestures_reach_servers_that_ran_before_there_were_any(app):
    old = actions.policy(dict(actions.DEFAULT_POLICY, inventory=dict(inventory.DEFAULT, self_care="orders")), {})
    app.action_config["npcs"].update(hen_tomi=old, hen_linu=dict(old, follow=True))
    run.seed(app)
    assert app.action_config["npcs"]["hen_tomi"]["gestures"] == list(actions.GESTURES)
    assert app.action_config["npcs"]["hen_linu"] == dict(old, follow=True)  # changed in the dashboard


STORY = dict(protocol=1, token="s", actions=[], read_only_quests=1,
             quests=[dict(name="A Favor", journal="Bring the amulet back to Lysanna.")])


def test_the_journal_reaches_the_ai(app, monkeypatch):
    prompts, sent = say(app, "What should we do now?", monkeypatch, "Back to Lysanna.", story=STORY)
    assert "Bring the amulet back to Lysanna." in json.dumps(prompts)
    assert [(c["text"], c["story_action"]) for c in sent] == [("Back to Lysanna.", "")]
    assert "already hired you" not in json.dumps(prompts)
    prompts, _ = say(app, "And now?", monkeypatch, "No idea.")
    assert "amulet" not in json.dumps(prompts)


def test_a_hired_henchman_knows_they_are_hired(app, monkeypatch):
    hired = {"player_companion": 1, "party_owner_key": "SECRETKEY:Arlen Moss"}
    prompts, _ = say(app, "What should we do now?", monkeypatch, "Back to Lysanna.", state=hired, story=STORY)
    assert "already hired you" in json.dumps(prompts)


def tale(npc, stage):
    """The personal quest an NPC opens up about, as the game sends it at that stage."""
    name = next(o["quest"] for o in run.opens_up()[npc] if "quest" in o)
    quests = json.loads((tfn.ROOT / "src/jrl/module.jrl.json").read_text(encoding="utf-8"))["Categories"]["value"]
    entries = next(q["EntryList"]["value"] for q in quests if q["Name"]["value"].get("0") == name)
    return dict(STORY, quests=[dict(name=name, journal=entries[stage - 1]["Text"]["value"]["0"])])


@pytest.mark.parametrize("npc", ["hen_daelan", "hen_linu", "hen_sharwyn", "hen_tomi"])
def test_personal_quests_open_up_one_story_at_a_time(npc):
    stories = run.opens_up()[npc]
    assert [len(story.opened(stories, s)) for s in (STORY, tale(npc, 1), tale(npc, 2))] == [1, 2, 3]


def test_a_henchman_only_opens_up_to_whoever_hired_them(app, monkeypatch):
    hired = {"player_companion": 1, "party_owner_key": "SECRETKEY:Arlen Moss"}
    first, told, last = (o["lore"] for o in run.opens_up()["hen_tomi"])

    def heard(**extra):
        prompt = "".join(m["content"] for m in say(app, "Got a story?", monkeypatch, "Aye.", **extra)[0][-1])
        return [json.dumps(text)[1:-1] in prompt for text in (first, told, last)]

    assert heard() == heard(story=tale("hen_tomi", 2)) == [False, False, False]
    assert heard(state=hired, story=STORY) == [True, False, False]
    assert heard(state=hired, story=tale("hen_tomi", 1)) == [True, True, False]
    assert heard(state=hired, story=tale("hen_tomi", 2)) == [True, True, True]


def test_nothing_gets_cut_off_when_it_is_saved(app):
    lore, rows = run.profiles()
    assert app.store.world_lore() == lore
    for row in rows:
        saved = app.store.get(row["id"])
        assert {k: saved[k] for k in row} == row


def test_the_journal_is_only_read_for_the_leader_and_never_written():
    chat = (tfn.NSS / "rw_chat_inc.nss").read_text(encoding="utf-8")
    assert chat.index("if(RWLeader(npc)==speaker)") < chat.index("RWStory(speaker)")
    code = "".join(tfn.strip_comments(p.read_text(encoding="utf-8")) for p in tfn.NSS.glob("rw_*.nss"))
    for call in ("JournalQuestEntry", "CustomJournalEntry", "GetQuestEntry", "SetQuestEntry", "AdvanceQuest", "SQLocals"):
        assert call not in code, call


def pet(app, text, monkeypatch, answer, owner="SECRETKEY:Arlen Moss", **extra):
    """A player says something to their raven."""
    prompts = []

    def attempt(url, body, headers, timeout, limit, decode, config=None):
        prompts.append(json.loads(body)["messages"])
        return decode({"choices": [{"message": {"content": answer}}]})

    monkeypatch.setattr(provider, "_attempt", attempt)
    say.count += 1
    app.redis.sent.clear()
    event = dict(kind="companion_chat", npc="", session="s", epoch=0, tick=10, world="tfn", owner=owner, object="c3",
                 name="Quoth", creature="familiar:7", species="nw_fm_rave01", token="t", sequence=say.count,
                 opted_in=1, active=1, perception_protocol=3, perception_tick=10, surroundings=[], text=text, **extra)
    app.event(event)
    end = time.monotonic() + 10
    while app.companion_work and time.monotonic() < end:
        time.sleep(0.01)
    sent = [c for c in app.redis.sent if c["kind"] == "companion_reply"]
    for c in sent:
        app.event(dict(event, kind="companion_ack", request=c["request"], ok=1))
    return json.dumps(prompts), sent


def test_familiars_talk_remember_and_follow(app, monkeypatch):
    prompts, sent = pet(app, "Quoth, I like purple. Come along.", monkeypatch,
                        '{"speech": "Right behind you.", "action": "companion:follow"}', story=STORY)
    assert [(c["text"], c["action"], c["object"]) for c in sent] == [("Right behind you.", "companion:follow", "c3")]
    assert "sardonic" in prompts and "Lysanna" in prompts and "Wailing Death" in prompts
    assert "SECRETKEY" not in prompts and "Arlen" not in prompts
    assert "cpinv:" not in prompts and "cpvisit:" not in prompts
    stay = '{"speech": "Purple.", "action": ""}'
    assert "I like purple" in pet(app, "What do I like?", monkeypatch, stay)[0]
    assert "I like purple" not in pet(app, "What do I like?", monkeypatch, stay, owner="OTHER:Arlen Moss")[0]


def test_the_game_checks_who_gives_the_orders():
    """The service can't be the only thing that does."""
    core = (tfn.NSS / "rw_core.nss").read_text(encoding="utf-8")
    assert re.search(r"object RWLeader\(object npc\)\s*{\s*object master=GetMaster\(npc\);", core)
    for name in ("rw_orders", "rw_item_ai"):
        assert "RWLeader(n)==pc" in (tfn.NSS / f"{name}.nss").read_text(encoding="utf-8")


def test_the_ai_gets_no_way_to_move_items_or_open_shops():
    """Everything that would let a player empty a henchman's pack was left out on purpose."""
    code = "".join(tfn.strip_comments(p.read_text(encoding="utf-8")) for p in tfn.NSS.glob("rw_*.nss"))
    for call in ("NWNX_Item_MoveTo", "OpenInventory", "ActionGiveItem", "ActionTakeItem", "ActionPickUpItem",
                 "CreateItemOnObject", "GiveGold", "TakeGold", "OpenStore", "CopyItem", "AddHenchman",
                 "SetEventScript", "CreateObject"):
        assert call not in code, call


def rw_default(key):
    text = (tfn.NSS / "rw_talk_inc.nss").read_text(encoding="utf-8")
    return int(re.search(rf'RWConversationValue\("{key}", (\d+)\)', text)[1])


def test_henchmen_hear_talk_up_to_20_metres():
    """The game and the service start from the same Talk distances, and either can go up to 30."""
    for key in ("close_range", "hearing_range"):
        assert conversation.DEFAULTS[key] == rw_default(key) == 20
    assert conversation.settings(dict(conversation.DEFAULTS))["hearing_range"] == 20
    with pytest.raises(ValueError):
        conversation.settings(dict(conversation.DEFAULTS, hearing_range=31))
    assert "hearing > 30" in (tfn.NSS / "rw_talk_inc.nss").read_text(encoding="utf-8")


def test_the_first_henchman_asks_once_about_ai_talk():
    for name in ("hen_hire", "hen_hirepe", "hen_none_hire"):
        code = tfn.script(tfn.NSS / f"{name}.nss")
        assert code.index("SetMaster(") < code.index('ExecuteScript("hen_ai_ask", OBJECT_SELF)')

    ask = tfn.script(tfn.NSS / "inc_hench_ai.nss")
    assert 'GetLocalInt(GetModule(), "rw_on")' in ask
    assert "HenchmanAIAsked(oPC)" in ask
    assert ask.index("NuiCreate(") < ask.index('"option_rw_asked", TRUE')
    assert "Player Options" in ask and 'NPCs Talk With AI' in ask

    entry = tfn.script(tfn.NSS / "hen_ai_ask.nss")
    assert "ShowHenchmanAIOffer(OBJECT_SELF)" in entry

    evt = tfn.script(tfn.NSS / "hen_ai_ask_evt.nss")
    assert '"turn_on"' in ask and '"leave_off"' in ask
    assert 'AnswerHenchmanAIOffer(oPC, nToken, NuiGetEventElement())' in evt
    assert 'SetCampaignInt(sKey, "option_rw_off", TRUE)' in ask
    assert 'DeleteCampaignVariable(sKey, "option_rw_off")' in ask
    assert 'SetLocalInt(oPC, "rw_off", bOff)' in ask


# Looking things up, so nobody has to make them up.

AREA = "Neverwinter - Docks"


def facts_file():
    """facts.json, with the facts from every file in areas."""
    data = json.loads((tfn.ROOT / "roleweaver/facts.json").read_text(encoding="utf-8"))
    for path in sorted((tfn.ROOT / "roleweaver/areas").glob("*.json")):
        data["facts"] += json.loads(path.read_text(encoding="utf-8"))["facts"]
    return data


def dev_tool(name):
    spec = importlib.util.spec_from_file_location(f"dev_{name}", tfn.ROOT / f"dev/{name}.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


def area_names():
    return {json.loads(p.read_text(encoding="utf-8"))["Name"]["value"].get("0"): p.name.split(".")[0]
            for p in (tfn.ROOT / "src/are").glob("*.are.json")}


def test_places_are_up_to_date():
    assert (tfn.ROOT / "roleweaver/places.json").read_text(encoding="utf-8") == dev_tool("facts").text(), "run python dev/facts.py"


def test_every_fact_is_about_somewhere_real():
    data, areas = facts_file(), area_names()
    assert not [r["where"] for r in data["facts"] if r["where"] not in areas]
    assert not set(data["hidden_places"]) - set(areas)
    assert not [r["names"] for r in data["facts"] if len(r["fact"]) > 260]


def test_everyone_in_the_facts_is_in_the_game():
    """Every name written by hand is somewhere in the module's areas, people, conversations, shops or journal.
    dev/area_facts.py checks the others, with the game's dialog.tlk."""
    text = "".join(p.read_text(encoding="utf-8") for kind in ("are", "utc", "utm", "jrl", "dlg")
                   for p in (tfn.ROOT / "src" / kind).glob("*.json"))
    people = {" ".join((c.get(f, {}).get("value") or {}).get("0", "") for f in ("FirstName", "LastName"))
              for p in (tfn.ROOT / "src/git").glob("*.git.json") if not p.stem.startswith("ven_")
              for c in json.loads(p.read_text(encoding="utf-8")).get("Creature List", {}).get("value", [])}
    text = (text + " ".join(people)).lower()
    # Said another way in the game's own files, or only in dialog.tlk.
    known = {"many-starred cloak", "druid circle", "ferryman", "ferrymen", "uncus riverdweller", "house of tyr", "adventurer's academy"}
    hand = json.loads((tfn.ROOT / "roleweaver/facts.json").read_text(encoding="utf-8"))["facts"]
    missing = [n for r in hand for n in r["names"] if n.lower() not in text and n.lower() not in known]
    assert not missing


def test_facts_give_nothing_away():
    """Nobody tells where a missing or wanted person is, or what happens later."""
    text = " ".join(r["fact"] + " ".join(r["names"]) for r in facts_file()["facts"])
    text += (tfn.ROOT / "roleweaver/places.json").read_text(encoding="utf-8")
    secret = facts_file()["secret"]
    assert "Desther" in secret and "Cave" in secret
    for name in secret:
        assert not re.search(rf"\b{name}\b", text), name


def test_area_files_are_complete():
    """What dev/area_facts.py saves, so nobody breaks one by hand."""
    areas = {ref: name for name, ref in area_names().items()}
    for path in (tfn.ROOT / "roleweaver/areas").glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["area"] == areas[path.stem], path.name
        assert set(data) == {"area", "seen", "facts", "skipped", "ask"}, path.name
        for row in data["facts"]:
            assert set(row) - {"wiki"} == {"about", "names", "where", "fact", "game"} and row["where"] == data["area"], path.name


@pytest.fixture(scope="module")
def area_facts():
    return dev_tool("area_facts")


@pytest.fixture(scope="module")
def world(area_facts):
    """Without the game's dialog.tlk or the wiki, which aren't on every computer."""
    return area_facts.World()


def good_draft():
    return {"area": "Highcliff", "ask": [], "skipped": {}, "facts": [
        {"about": "Juni", "names": ["Juni"], "fact": "Juni lives in Highcliff. Her husband William went out for stones and hasn't come back.",
         "game": "My husband, William, disappeared two days ago."}]}


def test_a_good_draft_is_taken(area_facts, world):
    assert world.to_cover("highcliff") == ["Juni"]
    assert area_facts.problems(world, "highcliff", good_draft()) == []


@pytest.mark.parametrize("change, complaint", [
    ({"fact": "Juni lives in Highcliff with Garrick, who is a smith."}, '"Garrick" isn\'t in THE GAME'),
    ({"fact": "Juni in Highcliff pays 350 gold to whoever finds her husband."}, '"350" isn\'t in THE GAME'),
    ({"fact": "Juni in Highcliff heard that Desther is behind it all."}, '"Desther" gives a quest away'),
    ({"fact": "She lives in Highcliff and lost her husband two days ago."}, 'none of its "names" is in the fact'),
    ({"fact": "Juni, Highcliff."}, "It needs 30 to 260"),
    ({"game": "My husband William is a smith."}, "isn't in THE GAME word for word"),
    ({"names": ["Juni", "Garrick"]}, 'the name "Garrick"'),
    ({"about": "William"}, '"William" is neither'),
    ({"wiki": ["Waterdeep"]}, 'nothing called "Waterdeep"'),
    ({"fact": ""}, "none of them empty"),
])
def test_a_bad_fact_comes_back(area_facts, world, change, complaint):
    draft = good_draft()
    draft["facts"][0].update(change)
    found = area_facts.problems(world, "highcliff", draft)
    assert any(complaint in p for p in found), found


def test_nobody_is_forgotten(area_facts, world):
    draft = dict(good_draft(), facts=[])
    assert area_facts.problems(world, "highcliff", draft) == ['"Juni" has no fact. Write one, or put "Juni" in "skipped" with the reason.']
    assert area_facts.problems(world, "highcliff", dict(draft, skipped={"Juni": "Says nothing about herself."})) == []


def test_the_wiki_is_not_copied_or_trusted_with_people(area_facts, world, monkeypatch):
    wiki_says = "Highcliff is a town near the Mere of Dead Men with docks that are always busy. Juni was killed there by lizardfolk."
    monkeypatch.setattr(world, "wider", lambda area: {"Highcliff": wiki_says})
    draft = good_draft()
    row = draft["facts"][0]
    row.update(wiki=["Highcliff"], fact="Juni lives in Highcliff, a town near the Mere of Dead Men with docks that are always busy.")
    assert any("copied from the wiki" in p for p in area_facts.problems(world, "highcliff", draft))
    row["fact"] = "Juni of Highcliff was killed by lizardfolk while her husband was away."
    assert any('"killed"' in p for p in area_facts.problems(world, "highcliff", draft))


def test_sheets_leave_out_what_gives_quests_away(world):
    """Only what anyone can hear, and no hideouts."""
    names = {world.names[a] for a in world.work()}
    assert "Highcliff" in names and not [n for n in names if world.hidden(n) or "_PREFAB" in n]
    said = world.says("mayne")
    assert any(t.startswith("Welcome to Highcliff") for t in said)
    assert not any("shipment of lumber" in t for t in said)  # what he says once you've brought the request


def test_an_area_comes_up_again_when_it_changes(area_facts, world, tmp_path, monkeypatch):
    monkeypatch.setattr(area_facts, "AREAS", tmp_path / "areas")
    monkeypatch.setattr(area_facts, "WORK", tmp_path)
    monkeypatch.setattr(world, "work", lambda: ["highcliff"])
    assert area_facts.left(world) == ["highcliff"]
    area_facts.write(world, "highcliff", good_draft())
    assert area_facts.left(world) == []
    monkeypatch.setattr(world, "game", lambda area: "Area: Highcliff\n\n## Someone new")
    assert area_facts.left(world) == ["highcliff"]
    assert "# LAST TIME" in area_facts.sheet(world, "highcliff")


def test_it_keeps_asking_until_the_facts_are_right(area_facts, world, tmp_path, monkeypatch):
    monkeypatch.setattr(area_facts, "AREAS", tmp_path / "areas")
    monkeypatch.setattr(area_facts, "WORK", tmp_path)
    bad = good_draft()
    bad["facts"][0]["fact"] = "Juni lives in Highcliff with Garrick, who is a smith."
    good = "```json\n" + json.dumps(good_draft()) + "\n```"
    answers, prompts = ["No idea.", json.dumps(bad), good, '{"wrong": {"1": "She says more."}}', good, '{"wrong": {}}'], []
    monkeypatch.setattr(area_facts, "ask", lambda prompt, model: prompts.append(prompt) or answers.pop(0))
    assert area_facts.one(world, "highcliff", "haiku") and not answers
    assert '"Garrick" isn\'t in THE GAME' in prompts[2] and "She says more." in prompts[4]
    assert json.loads((tmp_path / "areas/highcliff.json").read_text(encoding="utf-8"))["facts"][0]["where"] == "Highcliff"


@pytest.mark.parametrize("question, answer", [
    ("who runs Twenty in a Quiver?", "Jerol"),
    ("where can i buy armor", "Shining Knight"),
    ("Who sells armour in Highcliff?", "Edario"),
    ("Who sells bows in Neverwinter?", "Jerol"),  # lots of people there sell something else
    ("who can heal me in neverwinter", "Hall of Justice"),
    ("is there an inn in thundertree", "Brown Horse"),
    ("how do i get to helms hold", "Neverwinter Southeast Road"),
    ("Who is Kendrik?", "mayor of Port Llast"),
    ("Tell me about Neverwinter Wood", "druids"),
])
def test_lookup_finds_what_was_asked(question, answer):
    found = lookup.Lookup().find(question)
    assert answer in " ".join(found) or any(answer in n for n in lookup.Facts().places.get("Helm's Hold - Road", []))
    assert len(found) <= lookup.LIMIT


@pytest.mark.parametrize("line", [
    "Hello Tomi.", "How are you?", "Got a story for me?", "You go first then.", "I heard something.", "Nice work back there!",
    "Look at all this gold!", "Open the chest.", "Where is Terari?", "Do you know Garrick of Silverhollow?", "Will you marry me?",
])
def test_lookup_stays_quiet_when_there_is_nothing(line):
    assert lookup.Lookup().find(line, area=AREA) == []


def test_lookup_follows_the_talk_and_the_place():
    look = lookup.Lookup()
    assert "Jerol" in " ".join(look.find("And who runs it?", before="Is Twenty in a Quiver any good?"))
    assert look.find("Lovely weather.", before="Is Twenty in a Quiver any good?") == []
    assert "Seedy Tavern" in look.find("What is this place?", area=AREA)[0]
    assert "Ophala" not in " ".join(look.find("Who are Ophala and the Seer?", only="Underdark"))


def test_facts_reach_the_ai_in_one_request(app, monkeypatch):
    prompts, _ = say(app, "Tomi, who sells bows?", monkeypatch, "Jerol, in the Docks.")
    told = prompts[0][0]["content"]
    assert len(prompts) == 1 and "Jerol sells bows" in told and told.index("WHAT YOU KNOW") > len(told) / 2
    told = say(app, "Ever been to Silverhollow?", monkeypatch, "Never heard of it.")[0][0][0]["content"]
    assert "Jerol sells bows" not in told and "one you've never heard of" in told
    app.knows = {"hen_tomi": "Underdark"}
    assert "Jerol sells bows" not in say(app, "Who sells bows?", monkeypatch, "No idea.")[0][0][0]["content"]


def test_familiars_get_facts_too(app, monkeypatch):
    assert "Jerol sells bows" in pet(app, "Quoth, who sells bows?", monkeypatch, '{"speech": "Jerol.", "action": ""}')[0]


def test_examples_name_no_job_that_does_not_exist():
    """Small models repeat these when someone asks what to do."""
    for npc, row in run.load()["npcs"].items():
        for e in row["examples"]:
            if "next" in e.get("heard", ""):
                assert not re.search(r"\b(?:captain|thief|bandits?|bridge|ring|medicine|silver)\b", e["says"]), (npc, e["says"])


def test_an_npc_does_not_remember_what_it_made_up(app, monkeypatch):
    say(app, "I grew up by the sea. And you?", monkeypatch, "I lost my old friend Garrick at the mill in Silverhollow. I promise I'll go back.")
    for i in range(9):
        say(app, f"Nice day number {i}.", monkeypatch, "Aye.")
        app.request_budget.players.clear()
    told = json.dumps(say(app, "Tell me about Garrick and Silverhollow. You promised!", monkeypatch, "Who?")[0][0][:2])
    assert "old friend Garrick" not in told and "I promise I'll go back." in told and "I grew up by the sea." in told


def test_some_areas_can_be_tried_without_a_commit(area_facts, world, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(area_facts, "AREAS", tmp_path / "areas")
    monkeypatch.setattr(area_facts, "WORK", tmp_path)
    monkeypatch.setattr(area_facts, "git", lambda *command: pytest.fail("it used git"))
    monkeypatch.setattr(area_facts, "left", lambda world: [])  # all done, and it still does this one
    answers = ["Hm.", json.dumps(good_draft()), '{"wrong": {}}']
    monkeypatch.setattr(area_facts, "ask", lambda prompt, model: answers.pop(0))
    area_facts.run(world, 0, "haiku", ["highcliff"], commits=False)
    assert (tmp_path / "areas/highcliff.json").exists() and "1 done" in capsys.readouterr().out
    log = (tmp_path / "log/highcliff.md").read_text(encoding="utf-8")
    assert "# TO COVER" in log and "That isn't JSON" in log and log.rstrip().endswith("Accepted.")
    with pytest.raises(SystemExit, match="nowhere"):
        area_facts.run(world, 0, "haiku", ["nowhere"], commits=False)


def test_stopping_it_is_not_an_error(area_facts, world, tmp_path, monkeypatch):
    def stop(*args):
        raise KeyboardInterrupt

    monkeypatch.setattr(area_facts, "one", stop)
    with pytest.raises(SystemExit, match="Run it again to carry on"):
        area_facts.run(world, 0, "haiku", ["highcliff"], commits=False)


DUMP = """This file is a derivative work.

# Tymora

> Article source: https://forgottenrealms.fandom.com/wiki/Tymora

Tymora () was the goddess of good luck in the whole of the Faerûnian pantheon. In 1400 DR she moved to another house entirely.

## Worship
{long}

# Aribeth de Tylmarande

> Article source: https://forgottenrealms.fandom.com/wiki/Aribeth

Lady Aribeth de Tylmarande was a paladin of Tyr who came to a sad and terrible end.
{long}

# Bridge

> Article source: https://forgottenrealms.fandom.com/wiki/Bridge

Bridges were built over a river, and a bridge was often made of stone. A bridge could also be wood, and every bridge needs a bridge keeper.
{long}

# Wa

> Article source: https://forgottenrealms.fandom.com/wiki/Wa

Wa was a chain of islands far to the east, and the people of those islands had very little to do with Faerûn.
{long}

# New Town

> Article source: https://forgottenrealms.fandom.com/wiki/New_Town

New Town was a large town that was founded in 1451 DR by a group of brave settlers from the south.
{long}

# Rob

> Article source: https://forgottenrealms.fandom.com/wiki/Rob

Rob was a farmer of the town of Ghars in Cormyr, and not many people ever heard about him.
""".replace("{long}", "Tymora " * 400)


def test_the_wiki_is_only_fetched_when_it_is_not_there(tmp_path):
    calls = []

    def fetch(folder):
        calls.append(1)
        with zipfile.ZipFile(folder / "forgottenrealms_pages.zip", "w") as box:
            box.writestr("pages.md", DUMP)
        return folder / "forgottenrealms_pages.zip"

    assert "Downloaded" in wiki.prepare(tmp_path, fetch)
    assert wiki.prepare(tmp_path, fetch) == "The wiki is ready."
    (tmp_path / "wiki.db").unlink()
    assert wiki.prepare(tmp_path, fetch).startswith("Made wiki.db")  # from the dump that's still there
    (tmp_path / "forgottenrealms_pages.zip").unlink()
    assert wiki.prepare(tmp_path, fetch) == "The wiki is ready."  # the database is enough
    (tmp_path / "mine.md").write_text(DUMP.replace("good luck", "bad luck"), encoding="utf-8")
    assert "mine.md" in wiki.prepare(tmp_path, fetch)
    assert len(calls) == 1
    assert "bad luck" in lookup.Lookup(tmp_path / "wiki.db").find("Who is Tymora?")[0]


def test_the_wiki_follows_a_character_who_knows_one_region(tmp_path):
    """A character who only knows one place doesn't get an article about another."""
    (tmp_path / "pages.md").write_text(DUMP, encoding="utf-8")
    wiki.prepare(tmp_path, None)
    (tmp_path / "facts.json").write_text(
        json.dumps({
            "facts": [{"names": ["Tymora"], "where": "Neverwinter - Temple",
                       "fact": "Tymora is worshipped at the temple."}],
            "not_from_wiki": [], "hidden_places": [],
        }),
        encoding="utf-8",
    )
    (tmp_path / "places.json").write_text("{}", encoding="utf-8")
    look = lookup.Lookup(tmp_path / "wiki.db")
    look.facts = lookup.Facts(tmp_path)
    assert "Tymora" in look.find("Who is Tymora?", only="Neverwinter")[0]
    assert look.find("Who is Tymora?", only="Underdark") == []
    assert look.find("What is a bridge?", only="Neverwinter") == []


def test_what_the_wiki_tells_and_what_it_keeps_quiet(tmp_path):
    (tmp_path / "pages.md").write_text(DUMP, encoding="utf-8")
    wiki.prepare(tmp_path, None)
    look = lookup.Lookup(tmp_path / "wiki.db")
    assert look.find("who is tymora") == ["Tymora: Tymora was the goddess of good luck in the whole of the Faerûnian pantheon."]
    assert "sad and terrible" not in " ".join(look.find("Who is Aribeth de Tylmarande?"))  # ours, and it's a spoiler
    assert look.find("Have you been to New Town?") == []  # not built yet
    assert look.find("Let's rob that beggar") == []  # nobody knows that farmer
    assert look.find("Mind the bridge!") == [] and look.find("What is a bridge?")
    assert look.find("Who bridges that river?") == [] and look.find("Have you seen any bridges?")
    assert look.find("It was you, wasn't it?") == [] and look.find("Where is Wa?")
    assert lookup.Lookup().find("who is tymora") == []  # off


def test_a_bad_download_is_thrown_away(tmp_path):
    (tmp_path / "evil.bin").write_bytes(b"not the wiki")
    folder = tmp_path / "wiki"
    folder.mkdir()
    with pytest.raises(ValueError):
        wiki.download(folder, url=(tmp_path / "evil.bin").as_uri())
    assert not list(folder.iterdir())


def test_the_wiki_is_off_by_default():
    template = (tfn.ROOT / "config/roleweaver-template.env").read_text(encoding="utf-8")
    env = dict(line.split("=", 1) for line in template.splitlines() if "=" in line and not line.startswith("#"))
    assert not run.wants_wiki(env) and not run.wants_wiki({}) and run.wants_wiki({"ROLEWEAVER_WIKI": "y"})
