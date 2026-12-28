# Glossary

Words you'll meet in this repo, its issues and its docs. Game terms first, then this module's own.

## The game and its files

| Term | Meaning |
|---|---|
| NWN:EE | Neverwinter Nights: Enhanced Edition, by Beamdog. The game this module runs on |
| Persistent world, PW | A server that runs all the time and keeps characters between visits. This is one |
| Module, `.mod` | The packed game world: areas, creatures, scripts and so on. Built from `src/` by nasher |
| Toolset | The game's editor for modules. Windows only. `win_toolset.bat` opens it |
| nasher | The build tool. Turns `src/` JSON into game files and packs the module. See [building-and-deploying.md](building-and-deploying.md) |
| nwnsc | The script compiler. Turns `.nss` into `.ncs` |
| NWScript | The game's scripting language. C-like, in `.nss` files |
| `nwscript.nss` | The list of every built-in function and constant, with comments. In `nwn-base-scripts/` |
| GFF | The game's binary format for most files. This repo stores them as JSON. See [data-format.md](data-format.md) |
| Resref | A file's name without its extension, 16 characters at most. How code refers to a blueprint or script |
| Tag | A label on an object, used to find it in scripts. Not unique, and often different from the resref |
| Blueprint, template | A file that describes a kind of object: a `.utc` creature, a `.uti` item and so on |
| Placed copy, instance | A blueprint placed in an area. Stored inside the area's `.git` file. Editing the blueprint doesn't change copies already placed |
| `.are`, `.git`, `.gic` | The three files of an area: its settings, what's placed in it plus its variables, and toolset comments |
| `.utc`, `.uti`, `.utp`, `.utd`, `.ute`, `.utm`, `.utt`, `.utw` | Blueprints: creature, item, placeable, door, encounter, store, trigger, waypoint |
| `.dlg` | A conversation |
| `.jrl` | The journal: every quest and its stages |
| `.ifo` | Module settings: events, the area list, the start |
| 2DA | A rules table, as plain text with numbered rows. `baseitems.2da`, `spells.2da` and so on. Changes go in `override/` |
| TLK, `dialog.tlk` | The game's big table of text. A number pointing into it is a strref |
| Strref | A line number in `dialog.tlk`. A JSON text field with an `id` and no English text uses it |
| Custom token | A `<CUSTOM4950>` placeholder in dialogue, filled in by `SetCustomToken`. Numbers are in `inc_ctoken.nss`. One value for the whole server at a time |
| Override folder | Files the server uses in place of the game's. Players don't get them, so only server-side tables work there |
| Hak | A pack of extra content players download. This module uses none, on purpose |
| NWNX, NWNX:EE | A server plugin system that adds functions (`nwnx_*.nss`). Each plugin is switched on in `config/common.env` |
| `.bic`, server vault | A player's character file, kept on the server |
| CD key | A player's game licence. Some data is saved per CD key, not per character |
| DM | Dungeon Master: a staff account that can control the game |
| Developer | In this module, a DM whose name and CD key are listed in `env.2da` |

## Rules and play

| Term | Meaning |
|---|---|
| PC, NPC | Player character, non-player character |
| Henchman | An NPC that joins the party and levels up. See [henchmen-and-followers.md](systems/henchmen-and-followers.md) |
| Follower | A simpler NPC that tags along for a quest or for pay |
| Familiar, animal companion, summon | Creatures that come with a class or a spell |
| CR | Challenge rating of a creature. Areas have a `cr` variable too |
| ACR | Area challenge rating, used to pick loot |
| HD | Hit dice, a creature's level |
| DC | The number a roll must reach, such as a lock or a saving throw |
| AB, AC | Attack bonus, armour class |
| Feat | An ability a character picks, such as Power Attack |
| Item property | A bonus on an item, such as +1 attack. Stored as numbers that point into 2DA tables. `python tools/lookup.py item <resref>` decodes them |
| ILR | Item level restriction. Items need a minimum level |
| ELC | Enforce legal characters. The server rejects edited characters |
| Heartbeat | An event that runs every 6 seconds on an object |
| Round, turn | A round is 6 seconds, a turn is 10 rounds |
| Game hour | 6 real minutes here, so "1 hour per level" is 6 minutes per level |
| Community Patch, 1.72 | A community fix for the base game's scripts. Its files start with `70_` and replace many `nw_`, `x0_` and `x2_` scripts |
| Jasperre's AI | A combat AI used for henchmen. Its files start with `j_` |
| NUI | The game's system for custom windows |

## This module

| Term | Meaning |
|---|---|
| TFN | The Frozen North, this module |
| Quest slot | The `N` in `questN` variables on an NPC. One slot is one step of a quest. Not the stage number. See [quests.md](systems/quests.md) |
| Stage | A quest's progress, a number from the journal. Saved per character |
| Bounty | A repeatable quest, tag starting `b_`. Resets after 6 hours |
| Tier | Loot quality, 1 to 5. Set by an item's value. See [loot.md](systems/loot.md) |
| Staging chest | A hidden container holding every item of one type and tier. Loot is copied out of it |
| Seeding, seeded database | Data worked out once by a special server run and committed as SQL dumps in `seeded_database/` |
| Reseed | Running a seed again after changing loot items, trapped areas or treasure map areas. Needs Docker and can take hours |
| `area_init` | Runs once per area at start-up. Removes most placed creatures and turns them into respawn points |
| Refresh | An area resetting its creatures and treasure after a while. `area_refresh` does it |
| Spawn marker | A creature blueprint named `random1` to `random9` placed where random spawns go |
| Rare, semiboss, boss | Stronger creatures with better loot. Set by variables on the creature |
| Rested XP | A pool that doubles kill XP until it runs out. It fills while online in an inn or a house, and slowly while logged out |
| Personal loot | Each party member gets their own items from a kill or chest |
| Dev server | A local test server started with `win_run_server_dev.bat` |
| Data tests | `python -m pytest`. They read `src/` without running the game |
| Engine tests | `python tests/engine/run.py`. They run NWScript on a real server in Docker |
| Golden files | Snapshots of game data in `tests/golden`. A change to them is a change to the game |
| Baselines | Lists of problems that were there before the tests, in `tests/baselines` |
| Fake player | A creature that an engine test makes the server treat as a logged-in player |
| Vendored | Code that came from somewhere else, such as the base game or a patch. See [vendored-code.md](vendored-code.md) |
