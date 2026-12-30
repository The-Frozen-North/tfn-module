# Module start-up, heartbeat and shutdown

Module events are set in [module.ifo.json](../../src/ifo/module.ifo.json), and [on_mod_load.nss](../../src/nss/on_mod_load.nss) adds more at runtime. The entry area is `acad_lobby`. One game hour is 6 real minutes.

## Event scripts

| Event | Script | Notes |
|---|---|---|
| OnModLoad | [on_mod_load](../../src/nss/on_mod_load.nss) | All of the set-up below |
| OnHeartbeat | [mod_check_init](../../src/nss/mod_check_init.nss) | Swapped for [on_mod_heartb](../../src/nss/on_mod_heartb.nss) once the server is ready |
| OnClientEnter / OnClientLeave | [on_client_ent](../../src/nss/on_client_ent.nss) / [on_client_exit](../../src/nss/on_client_exit.nss) | |
| OnPlayerDeath / Dying / Respawn | [on_pc_death](../../src/nss/on_pc_death.nss) / [on_pc_dying](../../src/nss/on_pc_dying.nss) / [on_pc_respawn](../../src/nss/on_pc_respawn.nss) | |
| OnPlayerRest | [on_pc_rest](../../src/nss/on_pc_rest.nss) | Also starts rest ambushes, see [areas and spawns](areas-and-spawns.md#rest-ambushes) |
| OnPlayerLevelUp | [on_pc_level_up](../../src/nss/on_pc_level_up.nss) | |
| OnPlayerChat | [on_pc_chat](../../src/nss/on_pc_chat.nss) | NWNX chat goes to `on_nwnx_chat` |
| Equip / Unequip | [on_pc_item_equ](../../src/nss/on_pc_item_equ.nss) / [on_pc_item_une](../../src/nss/on_pc_item_une.nss) | |
| Acquire / Unacquire / Activate | [on_item_acq](../../src/nss/on_item_acq.nss) / [on_pc_item_una](../../src/nss/on_pc_item_una.nss) / [on_item_act](../../src/nss/on_item_act.nss) | Tag-based item scripts use the prefix `is_` |
| GUI / NUI events | [on_guiselect](../../src/nss/on_guiselect.nss) / [on_nuievent](../../src/nss/on_nuievent.nss) | Set by `on_mod_load`; blank in the ifo |
| Damage / attack | [on_damage](../../src/nss/on_damage.nss) / [on_attack](../../src/nss/on_attack.nss) | NWNX damage plugin |
| Server shutdown | [on_mod_shutdown](../../src/nss/on_mod_shutdown.nss) | Run by NWNX through `NWNX_CORE_SHUTDOWN_SCRIPT` in [common.env](../../config/common.env) |

`on_mod_load` also makes about 60 `NWNX_Events_SubscribeEvent` calls: traps, locks, skills, stores, examine, client connect, character save, DM actions, polymorph and so on. Search for the event name there before you add a handler, because the event may already have one.

## Server name switches

The server name decides how the module boots. The dev compose files set it: [docker-compose-dev.yml](../../docker-compose-dev.yml) uses "The Frozen North DEV" and [docker-compose-dev-seed.yml](../../docker-compose-dev-seed.yml) uses "The Frozen North DEV SEED".

| Name contains | Effect |
|---|---|
| `DEV` | Module ints `dev` and `debug_verbose` are 1. Read `dev` with `GetIsDevServer()` in [inc_debug.nss](../../src/nss/inc_debug.nss). Running without NWNX SQL (timestamp 0) does the same. |
| `SEED` | Runs the seeding stages, then shuts the server down. No normal boot happens. |

The match is a plain substring test, so don't put either word in a live server's name.

## Normal boot order

```mermaid
flowchart TD
    A[on_mod_load starts] --> B{Name contains SEED?}
    B -- yes --> S[SeedMonitor, then shutdown]
    B -- no --> C{spawns and treasures DBs have finished = 1?}
    C -- no --> X[Random password, Discord log, shutdown after 60 s]
    C -- yes --> D[Clock, play options, random player password]
    D --> E[NWNX events and module switches]
    E --> F[Load treasures, set treasure_ready = 1]
    F --> G[Prettify placeables]
    G --> H[InitialiseAreas: area_init per area]
    H --> I[Quest list, weather, merchants, bloodstains]
    I --> J[Item events, house templates]
    J --> K[InitializeAllHouses after 5 s]
    H --> L{TFN_FAST_READY=1?}
    L -- yes --> M[mod_check_init runs now]
    L -- no --> N[first heartbeat runs mod_check_init]
    M --> O[Restore passwords, swap heartbeat, set init_complete]
    N --> O
```

1. The instruction limit goes up to 52428888, since load does far more work than a script normally may.
2. `finished` must be 1 in both the `spawns` and `treasures` campaign databases. If it's missing, the server locks itself and shuts down after a minute.
3. The calendar gets a random month, day and even hour. ILR, max hit points, spell validation and PVP are set.
4. `PlayerPassword` and `DMPassword` are saved as module strings. The player password becomes a random UUID so nobody can join early. The DM password is left alone, so DMs can.
5. Creature weapon feats, NWNX subscriptions and module switches are set up.
6. Treasure containers load from the `treasures` DB into the `_TREASURE` and `_TREASUREBASEITM` areas. Then `treasure_ready` is set, and `CalculatePlaceableLootValues()` works out the gold values that area refreshes use.
7. `LoadAllPrettifyPlaceables()` creates the decorative placeables stored in the `prettify` DB. Setting `TFN_SKIP_PRETTIFY=1` skips this; the dev compose files and the engine tests set it. That saves creating about 23,000 placeables and then walking them in `area_init`.
8. `InitialiseAreas()` runs [area_init](../../src/nss/area_init.nss) on every area except `_*` resrefs and `_PREFAB_*` names. `EnsureAreaBilateralLinkages()` then adds any missing reverse `linkN`.
9. Quests started only by scripts are added to the `quests` list. The rest are collected from `questN` variables on creatures during `area_init`. See [quests](quests.md).
10. Stores `merchant1` to `merchant24` are created at `_BASE`, and the script named by each store's tag is run.
11. House templates are built, and `InitializeAllHouses()` follows 5 seconds later.
12. With `TFN_FAST_READY=1`, `on_mod_load` calls `mod_check_init` directly, so the server opens as soon as loading finishes; the dev compose files and the engine tests set it. Without it, the first heartbeat does this, and because the heartbeat cannot run while the 5-second-delayed `InitializeAllHouses()` is working, the server opens after that has finished. Either way it logs "Module startup complete." when it is ready.

`treasure_ready` is a local int on the module. There is no script with that name. If start-up returns early or fails partway through, `mod_check_init` still runs on the heartbeat and shouts "Initializing..." until `treasure_ready` is set.

## Seeding

Seeding bakes slow, random or path-dependent results into campaign databases. `SeedMonitor()` in `on_mod_load.nss` moves through the stages one at a time, checking `seed_complete` each second.

| Stage | Script | Database | Re-run when |
|---|---|---|---|
| Spawns | [seed_area_spawns](../../src/nss/seed_area_spawns.nss) | `spawns` | An area with `trapped` = 1 is added or its layout changes |
| Treasures | [seed_treasure](../../src/nss/seed_treasure.nss) | `treasures` | Treasure items or containers change |
| Spellbooks | [seed_rand_spells](../../src/nss/seed_rand_spells.nss) | `randspellbooks` | Off by default (`SEED_SPELLBOOKS` = 0) |
| Prettify | the area's `prettify_script` | `prettify` | Tiles change (hash checked) |
| Treasure maps | [seed_treasuremap](../../src/nss/seed_treasuremap.nss) | `tmapsolutions` | Tiles, area CR or eligibility change |
| Area distances | `PrepareAreaTransitionDB()` in [inc_areadist](../../src/nss/inc_areadist.nss) | `areadistances` | An area or transition is added or removed |

The `spawns` database holds ground trap positions and the `finished` flag. Creature spawns are not in it, despite the name.

Costs quoted in the code comments, which I haven't timed: about 40 minutes for a full prettify, about 4 hours for a full treasure map run, and about 7 minutes for changed area connections (1 minute if nothing changed).

To reseed, use Seeding in the [control panel](../building-and-deploying.md#control-panel-windows-and-macos) or run [linux_run_server_dev_seed.sh](../../linux_run_server_dev_seed.sh). Either one:

1. Loads the dumps in [seeded_database](../../seeded_database) into SQLite. `spawns` is rebuilt from nothing.
2. Runs the seed server until it shuts down.
3. Dumps the databases back to `seeded_database/*.txt`. The control panel only writes the ones you ticked.
4. Runs [replace_database_migration_numbers.py](../../tools/replace_database_migration_numbers.py) to normalise the timestamps so diffs stay small.

Commit the changed dumps with the area change that needed them.

## Heartbeat

[on_mod_heartb.nss](../../src/nss/on_mod_heartb.nss) runs every 6 seconds.

- It exports all characters.
- For each PC it handles bleeding and reviving (`DoRevive`), mounts, bounties, play time, rested XP and stealth XP, then saves with `SavePCInfo`. It also warns about low tick rates.
- It calls `DoRevive` on the 12 named henchmen, by tag.
- It advances the weather and refreshes the oldest cached CD key database.
- It spawns Yesgar at one of `YESGAR_SPAWN1` to `4` when none exists and more than 200 heartbeats have passed. The counter starts at 190, so the first one shows up about a minute after boot.

`DoRevive` needs the target out of combat, no enemy within 30 m and a friend nearby. After three revives the creature needs raise dead.

## Shutdown

[on_mod_shutdown.nss](../../src/nss/on_mod_shutdown.nss) posts a webhook and flushes cached CD key databases with `UpdateAllCachedCdkeyDBs()`. Module variables are lost, including who employed which henchman.

## Pitfalls

- Anything added to `on_mod_load` after the seed check doesn't run on a seed server. If a seed stage needs it, call it from `SeedMonitor`.
- An error between the password change and `treasure_ready` leaves the server up but locked to players.
- The `gen_treasure` branch sits behind `if (FALSE && ...)` and the script doesn't exist. Use the seed run.
- `on_request_buya` and `on_request_sella` are subscribed to `NWNX_ON_EFFECT_APPLIED_AFTER`, and neither script exists in `src/nss`.
- `on_client_exit` removes henchmen and followers while looping by index. With two or more, some look likely to be skipped. I haven't tested this in game.
