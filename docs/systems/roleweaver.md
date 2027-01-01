# Role Weaver, NPCs that talk with AI

Players can talk to some NPCs in normal chat and get an AI answer. The 12 henchmen have it for now, and so do players' familiars. [Any NPC can be added](#adding-an-npc). Whoever hired a henchman can also ask for simple things out loud, like opening a chest. It's off by default, and one server setting turns it on.

It runs on [Role Weaver](https://github.com/RoleWeaverInfo/roleweaver-server), an MIT licensed add-on. We brought its code into the module and cut it down. [vendored-code.md](../vendored-code.md) says what was left out.

With it off, nothing changes. With it on, hiring, dismissing, levelling, quests and the henchmen's own conversation menus still work the same.

## Turning it on and off

Set `TFN_ROLEWEAVER=y` in the server's environment and restart. Anything else means off. It also needs NWNX_Redis (`NWNX_REDIS_SKIP=n`), a Redis server and the service in `roleweaver`.

If the setting is on but NWNX_Redis isn't loaded, the server says so in the log and leaves the AI off.

If Redis goes away while the server is running, the AI turns itself off and logs one line. The NWNX version we use can't reconnect, so restart the game server to get it back. The AI service can be restarted any time.

### On the dev server

1. Copy [config/roleweaver-template.env](../../config/roleweaver-template.env) to `config/roleweaver.env`. Fill in the address, model and key of any AI that speaks the OpenAI chat format, local or hosted. Git ignores that file.
2. Install the module as usual.
3. Start it with the extra compose file, which adds Redis and the service and flips the setting:

```
cd .build
docker-compose -f docker-compose-dev.yml -f ../docker-compose-roleweaver.yml up -d
```

On another server, copy the same three pieces from [docker-compose-roleweaver.yml](../../docker-compose-roleweaver.yml) into its compose file and fix the paths. Don't publish the Redis port.

If your AI is on your home network and the service can't reach it, run `docker network inspect` on the network it uses. Docker sometimes picks a 192.168 range that covers your own. Set a `subnet` in the compose file, such as `10.89.34.0/24`.

## In game

- In Talk, stand within 20 metres, where they can see you, and say their name: "Tomi, who are you?" or "Hello Tomi".
- For the next three minutes you can leave the name out, still within 20 metres, unless another player is standing within 10 metres of you.
- In party chat, say the name of a henchman in your party, or of your familiar. Distance and line of sight don't matter, and henchmen can be in another area. Your familiar still has to be in your area. You can leave the name out afterwards while you're the only player in the party.
- They answer in the channel you used. A party chat answer goes to everyone in your party, wherever they are.
- The first time someone hires a henchman while Role Weaver is on, a window asks if they want AI talk on. "Turn it on" and "Leave it off" set the same option, and the window tells them where to change it later. It only ever appears once per account. [testing.md](../testing.md#testing-the-first-henchman-ai-offer) has the in-game check.
- Each player can turn it off for themselves with "NPCs Talk With AI" in Player Options. It's per account, like the other options. While it's off nothing they say goes to the AI, henchmen and their familiar don't answer them, and nobody can give their henchman spoken orders. The box only shows while the server has Role Weaver on.
- "Goodbye" ends it.
- If an answer takes a while they say "*They pause to think.*" first.
- You get up to six answers a minute. Talking over an answer that's still coming does nothing.
- Lines starting with `/`, `(`, `[` or `!` are never sent. Neither are whispers, shouts or tells.
- They can wave, bow or salute while they talk, when it fits or when you ask. No more than once every 20 seconds.
- NPCs don't chat in combat, when dead, or when a DM possesses them.

### Asking them to do things

Only the player who hired the henchman can do this. The party leader can't, and neither can anyone else. NPCs who can't be hired only talk.

| Say something like | What happens |
|---|---|
| "Tomi, open the chest", "unlock that door" | They walk over and use their real Open Lock skill. On our treasure chests they deal with the lock and you open it |
| "Tomi, disarm the trap on the chest" | They use their real Disable Trap skill, if the trap was found |
| "Linu, heal me", "cast Bless on me" | They cast a spell they have ready, or use a healing kit. This works in a fight too |
| "Tomi, drink a potion" | They use something from their own pack on themselves |

They have to be within 15 metres. Doors to other areas, plot objects and locks that need a key are refused. They only do it when asked, never on their own, so combat AI is the same as before.

They can't pick up, hand over or trade items, and they won't list what's in a chest. A test checks that the scripts have no way to do it.

### Asking about quests

Ask a henchman you hired, or your familiar, what to do next and they'll go by your journal. They get the name and current entry of each unfinished quest and bounty you have, so they can't spoil later stages. With a very full journal, the last ones are sent by name only.

They also hear whether you play a man or a woman, so Tomi can say m'lord or m'lady.

They open up more to whoever hired them. Daelan, Linu, Sharwyn and Tomi go by their personal quests: once you've heard the tale they'll talk about it freely, and once you've brought back what they lost they'll tell you the rest of their past. The other henchmen tell theirs to anyone who hired them. If your journal is so full that entries go by name only, the last part stays shut until there's room.

They only read it. Taking a quest, handing it in and getting the reward still happen in the normal conversations. A henchman nobody hired, or one hired by someone else, doesn't see your journal.

### Familiars

Say your familiar's name the same way, like "Quoth, what do you see?". Each kind has its own personality, so a raven is dry and an imp likes to bargain. It remembers what you've told it, even after you dismiss it or log out.

- "Follow me" and "stay here" do the same as the radial menu.
- Only you can talk to it. It ignores everyone else.
- It stays quiet in a fight and while you possess it.

Druid and ranger animal companions don't talk. Role Weaver can also have familiars carry and trade items, run errands and chat with other players. We left those out, because moving items is an easy way to end up with copies.

## How it works

```mermaid
sequenceDiagram
    Player->>on_nwnx_chat: "Tomi, open the chest"
    on_nwnx_chat->>Redis: what was said, what's around, what Tomi could do
    Redis->>Service: event
    Service->>Service: look up what was mentioned
    Service->>AI: personality, memories, those facts, the choices
    AI->>Service: answer and a choice
    Service->>Redis: command
    Redis->>rw_tick: command, checked once a second
    rw_tick->>Player: Tomi says it, then rw_orders does it
```

The game makes the list of things that can be done and checks it again before doing one. The AI only picks from the list. Simple orders are matched by the service, so they don't depend on the AI.

| File | Job |
|---|---|
| [rw_init](../../src/nss/rw_init.nss) | Checks the setting when the module loads |
| [hen_ai_ask](../../src/nss/hen_ai_ask.nss), [hen_ai_ask_evt](../../src/nss/hen_ai_ask_evt.nss) | The one-time first-henchman offer to turn AI talk on |
| [rw_settings](../../src/nss/rw_settings.nss) | Which NPCs can talk, distances and Redis names |
| [rw_core](../../src/nss/rw_core.nss) | Shared parts: hooking up NPCs, what they can see, sending events |
| [rw_tick](../../src/nss/rw_tick.nss) | The one second timer. Reads commands, plays gestures and picks up NPCs that respawned |
| [rw_chat](../../src/nss/rw_chat.nss), [rw_chat_inc](../../src/nss/rw_chat_inc.nss), [rw_address](../../src/nss/rw_address.nss), [rw_talk_inc](../../src/nss/rw_talk_inc.nss) | Who a line is for, and who is talking to who |
| [rw_companion](../../src/nss/rw_companion.nss), [rw_cp_order](../../src/nss/rw_cp_order.nss) | Familiars: talking, follow and stay |
| [rw_story_ctx](../../src/nss/rw_story_ctx.nss) | Reads the player's journal. The one script here that's ours. Role Weaver leaves it to each module |
| [rw_orders](../../src/nss/rw_orders.nss), [rw_locks](../../src/nss/rw_locks.nss), [rw_cast](../../src/nss/rw_cast.nss) | Spoken orders |
| [rw_item_ai](../../src/nss/rw_item_ai.nss), [rw_supplies](../../src/nss/rw_supplies.nss) | Using their own potions and kits |
| [rw_health](../../src/nss/rw_health.nss) | Tells the dashboard which NWNX plugins are loaded |
| [lookup.py](../../roleweaver/lookup.py), [wiki.py](../../roleweaver/wiki.py) | [Looking facts up](#what-they-know-and-how-they-look-it-up), and the optional wiki. Ours |
| [run.py](../../roleweaver/run.py) | Reads the settings, loads the personalities, starts the service |
| [npcs.json](../../roleweaver/npcs.json) | The personalities. `world` and `guidance` are for everyone, and a group like `henchmen` for whoever is in it. `opens_up` is what someone only tells whoever hired them, and `examples` shows how they sound |
| `roleweaver/` | Role Weaver's service. Plain Python, nothing to install |

The service runs outside the game because NWScript would freeze the server while it waited for an AI.

## What they know, and how they look it up

An AI that isn't told something makes it up. So before it's asked, the service looks for what the player just mentioned and puts up to four facts in the prompt. That's a word search that takes about a millisecond. It isn't a tool call, and there's still one AI request per answer. If nothing is found, the NPC is told to say they've never heard of it.

| From | What | On |
|---|---|---|
| [facts.json](../../roleweaver/facts.json) | This module's people and places, written by hand. Always wins | Always |
| `roleweaver/areas` | More of the same, one file for each area, made by [dev/area_facts.py](../../dev/area_facts.py) | Always |
| [places.json](../../roleweaver/places.json) | Which outdoor areas border each other. Made by [dev/facts.py](../../dev/facts.py) | Always |
| The Forgotten Realms Wiki | Gods, far-off cities, peoples, history | `ROLEWEAVER_WIKI=y` |

It understands small typos ("Kendrik"), missing apostrophes ("helms hold"), "what's around here?" and "and who runs it?" after a question. It compares words, not meaning, so an unusual way of asking can miss.

Everyone knows all of it, apart from Valen and Nathyrra. `"knows": "Underdark"` in `npcs.json` keeps them to areas whose name starts with that.

NPCs also remember only what players told them, and their own promises. They used to remember everything they had said themselves, so something made up once became true.

### Adding a fact

Add a line to `facts` in `facts.json`, then restart the service:

```json
{"names": ["Berna"], "where": "Neverwinter - Beggar's Nest - Academy - Main Level", "fact": "Berna is the Academy's quartermaster. She sells basic gear."}
```

- `names` is everything players might call it. `where` is the area's full name.
- Every NPC tells this to everyone, so write what people say in the street. Leave out where missing or wanted people are, who did it, and how it ends. `test_facts_give_nothing_away` catches some of that.
- Use the words people ask with, such as "sells armour". Keep it under 260 letters.
- If an area would give something away, add it to `hidden_places`. If the wiki would, add the name to `not_from_wiki`.

- `secret` has names that no fact may mention, because they'd give a quest away.

After you add, rename or reconnect an area, run `python dev/facts.py`. The tests fail until you do.

### Facts about every area

`python dev/area_facts.py run` has Haiku go through the areas one by one and write what's missing, from our own conversations, shops and signs. What the wiki says about the same place can be added if it fits. A script checks every fact, and it only stops when nothing is left. `python dev/area_facts.py status` shows how far it is. See the [plan](../plans/area-facts-plan.md), and [dev/area_facts.md](../../dev/area_facts.md) for what Haiku is told.

### The wiki

Set `ROLEWEAVER_WIKI=y` in `config/roleweaver.env` and restart the service. The first time, it downloads a copy (28 MB) from [forgotten-realms-wiki-parser](https://github.com/geospatial-grimoire/forgotten-realms-wiki-parser) and makes a small database of it, in the background. Both stay in `wiki` in the service's data folder, `.build/roleweaver/wiki` on the dev server, so it never downloads again. The log says when it's ready. If the download fails, NPCs carry on without it and it tries again at the next start.

- **No internet on the server, or a newer wiki:** put a `.zip` or `.md` from that parser in the folder yourself. The newest one there is used, and nothing is downloaded.
- **To get it fresh:** delete the `wiki` folder.

The game is set in 1372, and the wiki goes on for more than a century. Sentences about later years are left out, and so are articles about spells, books and games, and anything short enough to be obscure. Nothing in `facts.json`, `areas` or `places.json` is ever looked up in the wiki, because it has the whole plot. A later event with no year in its first paragraph can still slip through.

The text belongs to the wiki's authors, under [CC BY-SA](https://www.fandom.com/Licensing). Don't commit it to this repo. If you turn it on for players, credit the Forgotten Realms Wiki somewhere they can see.

### Hearing if it helps

```
python dev/talk.py hen_tomi --made-up --save before.txt
```

This asks about places, people and battles that don't exist, and a few that do. What a good answer does is next to each question in [talk.py](../../dev/talk.py). Save one before a change and one after, and read them side by side. `--prompt` shows which facts were found.

## Dashboard

Role Weaver has a web page for reading conversations, editing personalities, adding memories and pausing an NPC. On the dev server it's `http://localhost:8743`, once you've set `ROLEWEAVER_PASSWORD`. It only opens on the computer the service runs on, and it should stay that way.

Changes you make to an NPC there win over `npcs.json`. A lot of the page is for features we left out, so those parts do nothing.

The distances on the page's hearing tab are saved too, and saved ones win over the defaults. A service that was set up before the Talk defaults went to 20 metres keeps the old 10 until you press "Fill defaults" and save there.

## Saved data

The service keeps profiles, conversations and memories in its data folder, `.build/roleweaver` on the dev server. Back it up with the other databases. The game only keeps the player's AI Talk option and whether they have seen the first-henchman offer, with their other account options.

An NPC's resref, such as `hen_tomi`, is their ID in there. There is no variable on the blueprint. Renaming a resref loses what that NPC remembers, and so does renaming a player's character.

A familiar's ID comes from the player's CD key, the character's name and the kind of familiar, scrambled. Picking another kind starts a new one. The dashboard lists familiars with their owner's character name.

## Privacy

What a player says to an NPC goes to whichever AI you set up, with the names of nearby NPCs and objects. Talking to a henchman you hired or to your familiar also sends your unfinished journal entries and whether your character is a man or a woman. CD keys are never sent. A character's name is sent if they type it, or when whoever hired the henchman gives an order that could be aimed at them, like "heal me". Conversations are saved under a scrambled player ID, but the text itself is readable, so treat the data folder like the player databases. Tell your players before you turn this on.

## Adding an NPC

1. Check that their tag and resref are the same, and that there's only one of them in the world.
2. Add the resref to `RW_NPCS` in `rw_settings`.
3. Add a personality to `npcs.json`. Leave out `group` for anyone who isn't for hire.

### Writing a good one

- `lore` is what they know and who they are. Give them people, places and opinions, since that's what players ask about. An answer can only be as good as what's in here, and the AI makes things up to fill the gaps.
- `voice` and `examples` decide whether they sound like themselves. Read all their lines in the game first and write down what they do: favourite words, how a joke works, what they never say. "Cheeky street talk" gives you any rogue. All the henchmen have examples you can copy from, and [giving an NPC their own voice](../roleweaver-voices.md) goes through it step by step.
- `examples` is a list of what someone said and what the NPC said back. Twenty or so works well. An entry with only `says` is a real line from the game, word for word. The AI gets them last, and they do more than any description. Mix short and long ones, and cover grief, insults, danger and things they won't do. If a word or a prop keeps coming back in the answers, it's in there too often.
- `length` replaces the shared reply length for one NPC.
- `opens_up` is a list of stories for whoever hired them. An entry with only `lore` is always open. One with `quest` needs that quest in the player's journal, by its journal name, and `journal` is a piece of text the entry has to contain. The AI isn't given a story that's still shut, so nobody can trick it out of them. They have no effect for NPCs nobody can hire.
- `world` is common knowledge, and familiars get it too. Keep it to what people say in the street. Players are at different points in the story, so don't write what happens later or who is behind the plague.
- Lore, guidance and the others are cut at 6,000 characters each once the group's text is added. The tests fail if that happens.
- Use your own words everywhere else.

Hear the result without starting the game:

```
python dev/talk.py hen_tomi "Hello Tomi" "Got a story?"
python dev/talk.py hen_tomi --all --save before.txt
```

`--all` runs a set of conversations that try to trip them up. Save one before your change and one after, and read them side by side. It talks to the AI in `config/roleweaver.env`, so a paid one costs a little.

`tests/test_roleweaver.py` fails if someone is in one place and not the other. Every NPC on the list sends a small update once a second, so try it on the dev server before adding dozens.
