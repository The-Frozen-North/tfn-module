"""Role Weaver, the NPC AI: the switch, the IDs, and Role Weaver's service with a pretend game and AI."""
import json
import re
import sys
import time

import pytest

import tfn

sys.path.insert(0, str(tfn.ROOT))
from roleweaver import actions, conversation, inventory, provider, run, story  # noqa: E402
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
