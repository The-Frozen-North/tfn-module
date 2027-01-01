# Repo map

What's in each folder, and what each include does. For the file formats see [data-format.md](data-format.md), for prefixes see [conventions.md](conventions.md).

## Where to look

| You want to change | Go to |
|---|---|
| A creature, item or store | `src/utc`, `src/uti`, `src/utm`, or `src/git` for stores and creatures edited in place |
| What spawns in an area | The area's `src/git` variables and `src/ute` |
| A conversation | `src/dlg`, with its `dlg_*` scripts in `src/nss` |
| A quest | `src/jrl/module.jrl.json` plus variables on the NPC, see [quests.md](systems/quests.md) |
| Creature behaviour | `ai_on*` and `inc_ai*`, see [creature-ai.md](systems/creature-ai.md) |
| Loot odds | `inc_loot`, `inc_lootselect`, `inc_treasure`, see [loot.md](systems/loot.md) |
| XP | `inc_xp`, `inc_restxp`, `inc_party`, see [xp-and-gold.md](systems/xp-and-gold.md) |
| A spell or feat | `nw_s0_*`, `x0_s0_*`, `x2_s0_*`, `70_*`, see [spells-and-combat.md](systems/spells-and-combat.md) |
| Start-up and server options | `on_mod_load`, `config/common.env`, see [module-startup.md](systems/module-startup.md) |
| Rules tables | `override/*.2da` |
| Something saved for players | [persistence.md](persistence.md) first |

## Folders

| Folder | What's in it |
|---|---|
| [.github/](../.github) | The [build workflow](../.github/workflows/build.yml) |
| [config/](../config) | `common.env` for all servers, and templates for the analytics passwords |
| [dev/](../dev) | Cheats for the dev server and tests that play the real game. Never in the module, see [its README](../dev/README.md) |
| [docs/](.) | These docs |
| [grafana-provisioning/](../grafana-provisioning) | Grafana dashboards and a data source template, for the optional analytics setup |
| [movies/](../movies) | `prelude.wbm`, the start movie. The Windows and Linux install scripts copy it to `.build` |
| [nwn-base-scripts/](../nwn-base-scripts) | 4144 base game scripts for the compiler. Don't edit them, put your version in `src/nss` |
| [override/](../override) | 2DA files and binary blueprints for the server's override folder |
| [presets/](../presets) | Toolset presets that fill in creature event scripts: one for normal creatures (`ai_on*`), one for henchmen (`j_ai_on*`) |
| [seeded_database/](../seeded_database) | SQL dumps of data worked out in advance, about 80 MB. See [Seeded databases](building-and-deploying.md#seeded-databases) |
| [server/](../server) | Two compose templates. On a live host it also holds the running server, which git ignores |
| [src/](../src) | The module |
| [templates/](../templates) | Blank `env.2da` and `env_dm.2da` for a live server |
| [tests/](../tests) | See [testing.md](testing.md) |
| [tools/](../tools) | nasher, nwnsc, neverwinter tools and sqlite3 for `win`, `linux` and `macos_arm64`, plus helper scripts |

Created locally and ignored by git: `.build/` (built module and dev server), `.nasher/` (build cache), `.tools/` (Moonglow Toolset, downloaded by the `*_moonglow` scripts).

### Inside src

| Folder | Files | Contents |
|---|---|---|
| `are`, `git`, `gic` | 504, 511, 511 | Areas |
| `bak` | 21 | Old binary dialogues. Not built |
| `dlg` | 416 | Conversations |
| `fac` | 1 | Factions |
| `ifo` | 1 | Module settings |
| `itp` | 9 | Toolset palettes |
| `jrl` | 1 | Journal |
| `nss` | 2264 | Scripts |
| `utc`, `uti`, `utp` | 505, 1358, 122 | Creatures, items, placeables |
| `utd`, `ute`, `utm`, `utt`, `utw` | 10, 128, 27, 21, 12 | Doors, encounters, stores, triggers, waypoints |

### Helper scripts

Run these from inside `tools/`, since their paths are relative to it, except `dev_module.py`, which works from anywhere.

| Script | What it does |
|---|---|
| [dev_module.py](../tools/dev_module.py) | Builds `.build/modules/TFN.mod` with only the selected areas. See [faster dev starts](building-and-deploying.md#faster-dev-starts) |
| [control_panel/](../tools/control_panel) | The window for building, running and setting up servers on Windows and macOS. See [Control panel](building-and-deploying.md#control-panel-windows-and-macos) |
| [install_moonglow.ps1](../tools/install_moonglow.ps1) | Downloads the latest Windows release of Moonglow Toolset for `win_moonglow.bat` and the control panel |
| [replace_database_migration_numbers.py](../tools/replace_database_migration_numbers.py) | Resets timestamps in the seeded dumps. The Linux seed script runs it from `.build`, the control panel on a copy |
| [areavaluestocsv.py](../tools/areavaluestocsv.py) | Turns the log output of `dev_allarealoot` and `dev_arealootval` into `areavalues.csv` |
| [areatreasuredensity.py](../tools/areatreasuredensity.py) | Pulls treasure values that `area_init` logs into `treasuredensity.csv` |
| [treasuremaploot.py](../tools/treasuremaploot.py) | Simulates treasure map rewards. The odds are typed in |
| [hotudlgformatter.py](../tools/hotudlgformatter.py) | Reformats Hordes of the Underdark dialogue to this module's style, into a new `_e` file |
| [cdkeydbmigration.py](../tools/cdkeydbmigration.py) | One-off move of player stats and window settings to their own tables. Changes the databases in place, so back up first |

## Files in the root

| File | What it does |
|---|---|
| [nasher.cfg](../nasher.cfg) | Build config |
| `docker-compose-dev.yml`, `docker-compose-dev-seed.yml` | Dev and seed servers. The Linux install script and the control panel copy them to `.build` |
| `docker-compose-roleweaver.yml`, `roleweaver/` | Turn on [Role Weaver](systems/roleweaver.md) on the dev server, and the service it uses |
| `win_control_panel.bat`, `macos_control_panel.command` | Open the [control panel](building-and-deploying.md#control-panel-windows-and-macos) |
| `linux_nasher_install.sh` | Builds the module |
| `win_moonglow.bat`, `linux_moonglow.sh`, `macos_moonglow.sh` | Download (first run) and open the [Moonglow Toolset](https://github.com/jadzziaa/moonglow-toolset) on the nasher project |
| `linux_run_server_dev.sh`, `linux_stop_server_dev.sh` | Dev server |
| `linux_run_server_dev_seed.sh`, `linux_stop_server_dev_seed.sh` | Seed server |
| `linux_run_server.sh`, `linux_stop_server.sh` | Live server |
| `mod_desc.txt` | Description shown in the server browser |
| `pytest.ini`, `.env.sample` | Test settings |
| `.gitignore`, `.gitattributes` | Git settings |
| `README.md`, `LICENSE.md` | Intro and the AGPL v3 licence |

## Includes

### Core

| File | Purpose |
|---|---|
| [inc_debug](../src/nss/inc_debug.nss) | Debug messages, dev server and developer checks, Discord log messages |
| [inc_general](../src/nss/inc_general.nss) | Mixed helpers: player statistics, death effects and gibs, morale, revive penalties, coloured messages |
| [inc_persist](../src/nss/inc_persist.nss) | Saves a player's location and hit points, temporary ints, minimaps |
| [inc_sql](../src/nss/inc_sql.nss) | `SQLocalsPlayer_*`, variables saved in the character file |
| [inc_cdkeyvars](../src/nss/inc_cdkeyvars.nss) | Variables saved per CD key, with a cache, and in custom campaign tables |
| [inc_sqlite_time](../src/nss/inc_sqlite_time.nss) | Real time from SQLite: timestamps and formatted dates |
| [inc_array](../src/nss/inc_array.nss) | Arrays simulated with SQLite |
| [inc_webhook](../src/nss/inc_webhook.nss) | Discord messages for logins, deaths, level ups, bosses, quests and bug reports |
| [inc_ctoken](../src/nss/inc_ctoken.nss) | List of custom dialogue token numbers |
| [inc_nui_config](../src/nss/inc_nui_config.nss) | Movable windows: saved position, options and edit mode |

### Areas and spawns

| File | Purpose |
|---|---|
| [inc_area](../src/nss/inc_area.nss) | List of things to destroy when an area is cleaned up |
| [inc_areadist](../src/nss/inc_areadist.nss) | Travel distance between areas, and the database behind it |
| [inc_commoner](../src/nss/inc_commoner.nss) | Commoners that walk around towns |
| [inc_event](../src/nss/inc_event.nss) | Creates creatures and stores for dynamic events, and adds them to cleanup |
| [inc_lock](../src/nss/inc_lock.nss) | Random locks |
| [inc_trap](../src/nss/inc_trap.nss) | Random traps and their effects |
| [inc_prettify](../src/nss/inc_prettify.nss) | Scatters decoration such as rocks and flowers, saved in the `prettify` database |
| [inc_respawn](../src/nss/inc_respawn.nss) | Simple creature respawns, by variable |
| [inc_weather](../src/nss/inc_weather.nss) | Seasons, storms and wind |
| [inc_ship](../src/nss/inc_ship.nss) | Ship travel: price and moving the party |
| [inc_mappin](../src/nss/inc_mappin.nss) | Saves and restores players' map pins |

### Creatures and AI

| File | Purpose |
|---|---|
| [inc_ai](../src/nss/inc_ai.nss) | What creatures do when idle: walk, rest, use objects |
| [inc_ai_combat](../src/nss/inc_ai_combat.nss) | Combat: picking targets, talents and spells |
| [inc_ai_combat2](../src/nss/inc_ai_combat2.nss) | Analysis for combat: damage taken, ailments, dispellable spells |
| [inc_ai_combat3](../src/nss/inc_ai_combat3.nss) | Checks whether a feat or spell is worth using on a target |
| [inc_ai_event](../src/nss/inc_ai_event.nss) | Event number constants |
| [inc_ai_time](../src/nss/inc_ai_time.nss) | Game time helpers |
| [inc_ai_waypoint](../src/nss/inc_ai_waypoint.nss) | Walking waypoints |
| [inc_adventurer](../src/nss/inc_adventurer.nss) | Builds adventurer NPCs and their parties: classes, levels, gear |
| [inc_adv_assassin](../src/nss/inc_adv_assassin.nss) | Adventurers hired to kill a player, and the note they carry |
| [inc_rand_appear](../src/nss/inc_rand_appear.nss) | Random race, gender, looks, portrait and voice |
| [inc_rand_equip](../src/nss/inc_rand_equip.nss) | Random gear that suits a creature |
| [inc_rand_feat](../src/nss/inc_rand_feat.nss) | Random feats |
| [inc_rand_spell](../src/nss/inc_rand_spell.nss) | Random spellbooks, saved in the `randspellbooks` database |

### Party

| File | Purpose |
|---|---|
| [inc_party](../src/nss/inc_party.nss) | Works out who in the party counts for a kill |
| [rw_core](../src/nss/rw_core.nss) | [Role Weaver](systems/roleweaver.md), NPCs that talk with AI. Off by default. The other `rw_*` files go with it |
| [inc_henchman](../src/nss/inc_henchman.nss) | Hiring, levelling and respawning henchmen |
| [inc_follower](../src/nss/inc_follower.nss) | Followers |
| [inc_horse](../src/nss/inc_horse.nss) | Mounting and its effects |

### Items, loot and money

| File | Purpose |
|---|---|
| [inc_treasure](../src/nss/inc_treasure.nss) | Item tiers and values, preparing new items, staging chests |
| [inc_lootselect](../src/nss/inc_lootselect.nss) | Picks a random item by type, tier and rarity |
| [inc_loot](../src/nss/inc_loot.nss) | Personal loot, gold amounts, animal loot, placeable values |
| [inc_lootowing](../src/nss/inc_lootowing.nss) | Evens out loot between party members over time |
| [inc_itemevent](../src/nss/inc_itemevent.nss) | Runs an item's `is_<tag>` script for equip, attack, damage and other events |
| [inc_itemupdate](../src/nss/inc_itemupdate.nss) | Updates items players already own to the current version |
| [inc_merchant](../src/nss/inc_merchant.nss) | Opening and restocking stores |
| [inc_gold](../src/nss/inc_gold.nss) | Charisma and persuade changes to prices and rewards |
| [inc_key](../src/nss/inc_key.nss) | Key bag |
| [inc_treasuremap](../src/nss/inc_treasuremap.nss) | Treasure maps: drawing, locations, digging |

### Players

| File | Purpose |
|---|---|
| [inc_quest](../src/nss/inc_quest.nss) | Quest stages, rewards, bounties, NPC highlights |
| [inc_xp](../src/nss/inc_xp.nss) | XP for kills, quests and skills, and the XP bar |
| [inc_restxp](../src/nss/inc_restxp.nss) | Rested XP |
| [inc_penalty](../src/nss/inc_penalty.nss) | Gold and XP lost on respawn |
| [inc_housing](../src/nss/inc_housing.nss) | Buying houses, furniture and pets |
| [inc_spells](../src/nss/inc_spells.nss) | Removes spell effects that shouldn't stack |

### Includes with other names

| File | Purpose |
|---|---|
| `nwnx_*` | NWNX plugin functions, one per plugin. Turn the plugin on in `common.env` first |
| [util_i_csvlists](../src/nss/util_i_csvlists.nss), [util_i_varlists](../src/nss/util_i_varlists.nss) | Lists as comma-separated text, or as local variables |
| [util_i_color](../src/nss/util_i_color.nss), [util_i_strings](../src/nss/util_i_strings.nss), [util_i_math](../src/nss/util_i_math.nss) | Coloured text, strings, maths |
| [util_i_debug](../src/nss/util_i_debug.nss) | Debug messages. Most code here uses `inc_debug` |
| [util_i_itemprop](../src/nss/util_i_itemprop.nss) | Item property helpers |
| [nui_playerstats](../src/nss/nui_playerstats.nss) | The statistics window. `inc_general` includes it |
| [0i_window](../src/nss/0i_window.nss), [0i_win_layouts](../src/nss/0i_win_layouts.nss), [0i_main](../src/nss/0i_main.nss), [0i_database](../src/nss/0i_database.nss) | Window building, the player menu layouts, basics and window data |
| [tmog_inc_craft](../src/nss/tmog_inc_craft.nss), [tmog_inc_window](../src/nss/tmog_inc_window.nss), [tmog_inc_layout](../src/nss/tmog_inc_layout.nss) | Item appearance window |
| `j_inc_*` | Henchman AI |
| [70_inc_spells](../src/nss/70_inc_spells.nss), [x0_i0_spells](../src/nss/x0_i0_spells.nss), [x2_inc_spellhook](../src/nss/x2_inc_spellhook.nss) | Used by nearly every spell |
| [dme_area_list](../src/nss/dme_area_list.nss) | List of DM event areas. Only has placeholder names |
| [q2_inc_battle](../src/nss/q2_inc_battle.nss) | Base game battle for Lith My'athar |
