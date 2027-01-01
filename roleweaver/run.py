"""Starts Role Weaver for this module, set up from environment variables.

Run it from the folder above this one: python -m roleweaver.run

The settings are in config/roleweaver-template.env and the whole thing is explained
in docs/systems/roleweaver.md.
"""
import json
import os
import secrets
import sys
from pathlib import Path
from urllib.parse import urlsplit

from roleweaver import actions, dashboard_auth, inventory, web, wiki
from roleweaver.llm_settings import ENDPOINTS, endpoint
from roleweaver.service import Service

HERE = Path(__file__).resolve().parent

# These two have to match src/nss/rw_settings.nss.
WORLD = "tfn"
PREFIX = "roleweaver:tfn"
NOTHING_ELSE = (
    "You can talk, and do the actions listed as available right now. Never claim to give items, gold, quests or "
    "rewards, to have been hired or dismissed, or to have done anything the game hasn't confirmed. "
    "Don't invent people, places, jobs, rumours or events, and least of all about the plague or the war."
)


def provider(url):
    """Which of Role Weaver's providers an address belongs to. Empty means any other hosted one."""
    for name, known in ENDPOINTS.items():
        if name != "lmstudio" and urlsplit(url).hostname == urlsplit(known).hostname:
            return name
    try:
        endpoint("lmstudio", url)
        return "lmstudio"  # anything on your own network
    except ValueError:
        return ""


def wants_wiki(env):
    return env.get("ROLEWEAVER_WIKI", "").strip().lower() in ("y", "yes", "1", "true")


def settings(env):
    url, model = env.get("ROLEWEAVER_URL", "").rstrip("/"), env.get("ROLEWEAVER_MODEL", "")
    config = dict(
        world_id=WORLD,
        world_name="The Frozen North",
        redis_prefix=PREFIX,
        redis_port=int(env.get("REDIS_PORT", 6379)),
        placement_owner="world",
        # Familiars only talk to their owner. The game scripts for the rest were left out.
        companion_public_conversations=False,
        companion_listening_enabled=False,
        companion_visits=dict(enabled=False),
        web_port=int(env.get("ROLEWEAVER_WEB_PORT", 8743)),
        provider="offline",
        base_url="",
        model="",
    )
    if url and model:
        kind = provider(url)
        config.update(
            provider="openai-compatible",
            base_url=ENDPOINTS[kind] if kind and kind != "lmstudio" else url,
            model=model,
            llm_service=kind,
            api_key_env="ROLEWEAVER_API_KEY",
            max_output_tokens=1024,
            request_timeout=45,
            token_limit_parameter="max_completion_tokens" if kind == "openai" else "max_tokens",
            # Small models at home talk nonsense at their usual settings. Some hosted ones refuse these.
            sampling=dict(temperature=0.7, top_p=0.8) if kind == "lmstudio" else {},
        )
    return config


def load():
    return json.loads((HERE / "npcs.json").read_text(encoding="utf-8"))


def opens_up():
    """What each NPC only tells whoever hired them. Kept out of the profile so strangers can't get it."""
    return {key: npc["opens_up"] for key, npc in load()["npcs"].items() if npc.get("opens_up")}


def examples():
    """Lines that show how an NPC sounds. Kept out of the profile because they only make sense as pairs."""
    return {key: npc["examples"] for key, npc in load()["npcs"].items() if npc.get("examples")}


def knows():
    """NPCs who only know about one part of the world, and where that is."""
    return {key: npc["knows"] for key, npc in load()["npcs"].items() if npc.get("knows")}


def profiles():
    """World lore for everyone, and one profile per NPC with its group's text mixed in."""
    data = load()
    rows = []
    for key, npc in data["npcs"].items():
        text = {k: v for k, v in npc.items() if k not in ("group", "opens_up", "examples", "length", "knows")}
        group = data["groups"][npc["group"]] if "group" in npc else {}
        for part in ("lore", "guidance"):
            pieces = [text.get(part), group.get(part)]
            if part == "guidance":
                pieces += [npc.get("length", data["length"]), data["guidance"]]
            text[part] = " ".join(p for p in pieces if p)
        rows.append(dict(text, id=key, mode="auto", boundaries=NOTHING_ELSE))
    return data["world"], rows


def seed(app):
    """Load npcs.json. Anyone who was changed in the dashboard keeps those changes."""
    lore, rows = profiles()
    before = app.setting("tfn_seed", {})
    stored = {p["id"]: p for p in app.store.list_npcs()}
    if not before and "mira" in stored:
        app.store.delete("mira")  # Role Weaver's own example character
    if app.store.world_lore() in ("", before.get("lore")) and lore != before.get("lore"):
        app.store.save_world_lore(lore)
    for row in rows:
        key, old = row["id"], before.get(row["id"], {})
        now = stored.get(key)
        if now is None or (row != old and all(now[k] == v for k, v in old.items() if k != "mode")):
            app.store.save(dict(now or {}, **dict(row, mode=now["mode"] if now else "auto")))
        points, saved = app.action_config["destinations"], app.action_config["npcs"]
        first = actions.policy(
            dict(actions.DEFAULT_POLICY, inventory=dict(inventory.DEFAULT, self_care="orders")), points
        )
        # Anyone still on the settings from before there were gestures gets them too.
        if saved.get(key, first) == first:
            saved[key] = actions.policy(dict(first, enabled=True, gestures=list(actions.GESTURES)), points)
    app.persist_actions()
    app.opens_up = opens_up()
    app.set_setting("tfn_opens_up", app.opens_up)
    app.examples = examples()
    app.set_setting("tfn_examples", app.examples)
    app.knows = knows()
    app.set_setting("tfn_knows", app.knows)
    app.set_setting("tfn_seed", dict({row["id"]: row for row in rows}, lore=lore))


def main():
    folder = Path(os.environ.get("ROLEWEAVER_DATA", HERE / "data"))
    folder.mkdir(parents=True, exist_ok=True)
    config = settings(os.environ)
    if config["provider"] == "offline":
        print("ROLEWEAVER_URL and ROLEWEAVER_MODEL aren't set, so the NPCs only give a test answer.", flush=True)
    if wants_wiki(os.environ):
        config["wiki_db"] = str(folder / "wiki" / "wiki.db")
    path = folder / "config.json"
    path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    # Role Weaver starts with a password everybody knows. Without one of our own, nobody gets in.
    if not dashboard_auth.credential_path(path).exists() or os.environ.get("ROLEWEAVER_PASSWORD"):
        dashboard_auth.set_password(path, os.environ.get("ROLEWEAVER_PASSWORD") or secrets.token_hex(24))
    app = Service(folder / "data", config)
    try:
        seed(app)
    finally:
        app.close()
    if config.get("wiki_db"):
        wiki.start(folder / "wiki")
    sys.argv = ["roleweaver", "--config", str(path)]
    web.main()


if __name__ == "__main__":
    main()
