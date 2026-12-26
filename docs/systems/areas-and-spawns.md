# Areas and spawns

An area is three JSON files: `src/are`, `src/git` and `src/gic`. Its settings are local variables on the area, stored in the `.git` file. Set those and the shared scripts do the rest.

| Kind | How it's recognised | Count | Behaviour |
|---|---|---|---|
| Live | Anything else | 223 | Initialised, refreshed and cleaned |
| Prefab | Name starts with `_PREFAB_` | 271 | Never initialised. Many carry old third-party scripts that don't exist here |
| System | Resref starts with `_` | 10 | Storage and templates (`_base`, `_treasure`, house templates). Never initialised |

Seven `.git`/`.gic` pairs have no `.are` file: `hr_south12`, `hr_south22`, `nw_eastroad2`, `nw_northroad2`, `nw_river2`, `nw_southeastroa2` and `nw_southroad2`.

## Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialised: area_init at boot
    Initialised --> Clean: area_cleanup
    Clean --> Populated: a PC enters, area_refresh
    Populated --> Counting: heartbeats pass
    Counting --> Clean: counter reaches 600 and nobody is near
    Counting --> Counting: players inside, count held near 500
```

| Script | What it does |
|---|---|
| [area_init](../../src/nss/area_init.nss) | Tags the area with its resref, sets skybox and wind, reads spawn tables, records creatures, treasures and doors, then replaces the area's event scripts with the three below |
| [area_enter](../../src/nss/area_enter.nss) | PCs only. Runs `area_refresh` if the area is clean, loads the minimap, rested XP and texture overrides, then runs `enter_script` |
| [area_exit](../../src/nss/area_exit.nss) | Saves the minimap, then runs `exit_script` for anything that leaves, NPCs included |
| [area_hb](../../src/nss/area_hb.nss) | Runs `heartbeat_script`, destroys loose items after 100 heartbeats, and runs the refresh counter |
| [area_cleanup](../../src/nss/area_cleanup.nss) | Destroys what the last refresh made, closes and relocks doors, places traps, runs `clean_script` |
| [area_refresh](../../src/nss/area_refresh.nss) | Places treasure, picks an event, respawns creatures, runs `refresh_script` |

The counter adds `refresh_speed` every 6 seconds and the area cleans at 600, so about an hour. Areas with Neverwinter or Luskan in the name default to double speed, about 30 minutes ("Neverwinter Wood" stays at normal speed). An area won't clean while a player is in it, in a `linkN` area, or mid-transition, or while a visited linked area is still counting.

`area_init` overwrites enter, exit and heartbeat scripts set in the toolset. Use the `*_script` variables.

## Area variables

### General

| Variable | Type | Meaning |
|---|---|---|
| `cr` | int | Area CR. Drives loot, locks, traps, treasure maps and adventurer level |
| `climate` | string | Overrides the climate guessed from name and tileset. One of `moderate`, `highland`, `polar`, `desert` or `jungle`. Live areas that are outdoors and above ground need one, or they never get weather; `tests/test_areas.py` checks this |
| `explored` | int | 1 reveals the whole minimap |
| `underdark` | int | 1 disables the minimap. Set by [init_ud](../../src/nss/init_ud.nss) |
| `horse` | int | 1 allows riding. Placeable loot drops to 30% |
| `restxp` | int | 1 gives rested XP. Also marks Neverwinter taverns for adventurer dialog |
| `notreasuremaps` / `treasuremaps` | int | Block, or force on for non-natural areas |
| `treasuremap_multiplier` | float | Treasure map drop rate |
| `treasuremaptext` | string | Location text for maps |
| `adventurer_hd` | int | Adventurer level. Under 3 is ignored and `cr` is used |
| `destination`, `travel_time` | string, int | Ships, see [ship_hb](../../src/nss/ship_hb.nss) |
| `respawn` | string | Set on the Mere areas. I didn't trace the reader on the area side |

### Refresh and links

| Variable | Type | Meaning |
|---|---|---|
| `linkN` | string | Area resref that has to be empty before this one cleans. The reverse link is added at boot |
| `connectionN` | string | Extra one-way connection for the distance graph, for travel done by script |
| `refresh_speed` | int | Counter step per heartbeat |
| `bootonrefresh` | int | 1 moves a player who logs back in after a clean to the `bootonrefresh_wp` waypoint |
| `bootonrefresh_wp_override` | string | Tag of a different waypoint for that |

### Script hooks

| Variable | Runs |
|---|---|
| `init_script` | At the end of `area_init`, and during spawn seeding |
| `enter_script`, `exit_script` | On enter (PCs) and exit (anything) |
| `heartbeat_script` | Every area heartbeat |
| `refresh_script`, `clean_script` | At the end of a refresh or cleanup |
| `prettify_script` | On the seed server only |
| `texoverride_script` | On enter and exit, with params `pc` and `action` |
| `creature_spawn_script`, `creature_heartbeat_script` | On each creature in the area |

### Spawns, events, traps and locks

| Variable | Type | Meaning |
|---|---|---|
| `randomN` | string | UTE resref used as a spawn table, N = 1 to 9 |
| `randomN_spawns` | int | How many to spawn, plus up to a quarter more, capped at 100 |
| `randomN_spawn_script` | string | Runs on each creature from that group |
| `randomN_ambush_size` | int | Rest ambush size, default 2 |
| `ambush` | int | 1 turns on rest ambushes |
| `eventN` | string | Event scripts, N = 1 to 9. Reading stops at the first gap |
| `event_chance` | int | Percent per refresh, default 50 |
| `trapped` | int | 1 allows ground and door traps |
| `less_traps` | int | Meant to cut traps to a third. Works for doors only, see pitfalls |
| `unlocked` | int | 1 stops generated locks |
| `increased_door_dc` | int | Replaces the +3 DC on doors that aren't transitions |

`area_init` and the refresh code also write their own state to the area, such as `initialized`, `refresh`, `cleaned_time`, `creature_*`, `treasure_*`, `doorN`, `trap_spawns` and `randomN_spawn_pointK`. Don't set those by hand.

Nothing reads `creature_density_mod` (14 areas) or `instance`. `CITY`, `NOPVP` and `OCCUPIED` on prefabs are also dead.

## Placed objects

`area_init` treats placed objects by blueprint.

| Object | Treatment |
|---|---|
| Creature `random1` to `random9` | Spawn marker for that group. Location stored, creature destroyed |
| Creature `hen_*`, immortal, or with `skip` = 1 | Left in place |
| Any other creature | Resref, position and facing stored, then recreated on each refresh |
| Placeable `treas_*` | Recorded as loot. `treasure` is `low`, `medium` or `high`; `keep` = 1 always spawns it |
| Placeable `plx_*` | Recreated on each refresh |
| Placeable tagged `book` | Turned into a readable book |
| Placeable with an inventory, a trap, or a missing OnUsed script | Made static |
| Waypoint `_wp_event` | Event position |
| Door | Made plot and given the shared open, fail and bash scripts |

Only the resref and position survive for recreated creatures and treasures. Names or variables changed on one placed copy are lost, so make a new blueprint.

## Doors, locks and traps

Doors locked in the toolset stay locked after each clean. [GenerateLockOnObject](../../src/nss/inc_lock.nss) sets the DC to 22 + `cr`, plus 3 for doors that aren't transitions. Treasure placeables need local `locked` = 1 and then have a 30% chance of a lock. Key doors are only relocked. Bashing ([bash_lock](../../src/nss/bash_lock.nss)) is d20 + strength against the DC, melee only, and keeps each attacker's best roll.

[DetermineTrap](../../src/nss/inc_trap.nss) picks trap type and tier from `cr`. Ground trap positions come from the seeded `spawns` DB, so a new `trapped` area has none until you [reseed](module-startup.md#seeding). NPCs without a PC master don't set traps off.

Transitions use the normal toolset link. `area_init` reads them to build the distance graph. For travel by script, set `connectionN`, or put `warden_tele_wp` on the object that does it.

## Spawn tables

A spawn table is a `.ute` blueprint in `src/ute`. Encounters are never placed for this; the file is only a list.

- Creatures without Single Spawn are the normal list. Repeat an entry to make it more common.
- Creatures with Single Spawn are the unique list. Difficulty sets the chance of using it: 5, 10, 15, 20 or 25% from very easy to impossible.
- A local string `rare` on the UTE names a rare creature. Each refresh has a 15% chance that one group gets its rare.

`CreateRandomSpawns` in `area_refresh` spreads about 60% of the group evenly over the markers and puts the rest at random ones. A group needs all three of: `randomN`, `randomN_spawns`, and at least one marker. A table with no markers can still be used for rest ambushes.

`randomN_spawnK` is an older mechanism, read only by `SpawnRef` in [inc_respawn](../../src/nss/inc_respawn.nss). Four areas still set it with no `random1`: `acad_lobby`, `acad_train`, `begg_serpinn` and `core_moon1`. Don't use it for new work.

Creatures don't respawn one by one. The `StartRespawn()` call in [ai_ondeath](../../src/nss/ai_ondeath.nss) is commented out, so they return with the next refresh.

## Bosses, semibosses and rares

Set one of these ints on the creature blueprint.

| Flag | XP | Gold | Treasure map chance |
|---|---|---|---|
| `boss` | 3x | 5x | x25 |
| `semiboss` | 2x | 3x | x10 |
| `rare` | 2x | 3x | Normal |

All three always drop treasure. Bosses and semibosses also start in stealth. `defeated_webhook` = 1 announces the kill.

Other useful creature variables: `spawn_script`, `death_script`, `heartbeat_script`, `attack_script`, `damage_script`, `no_wander`, `patrol`, `no_stealth`, `no_credit`, `no_xp`, `half_loot`, `quest_item`. [ai_onspawn](../../src/nss/ai_onspawn.nss), [ai_onheartb](../../src/nss/ai_onheartb.nss) and [party_credit](../../src/nss/party_credit.nss) read most of them.

## Dynamic events

On refresh, an area with events and at least one `_wp_event` waypoint rolls `event_chance`, then picks a random event and a random waypoint. The script runs with the waypoint as `OBJECT_SELF`. Create things with `CreateEventCreature` or `CreateEventStore` from [inc_event](../../src/nss/inc_event.nss) so cleanup removes them.

| Script | Result |
|---|---|
| `eve_wilderness` | Picks another event. Militia and patrols only where the resref starts with `nw` |
| `eve_adventure`, `eve_advparty`, `eve_adventurevet` | Adventurers, see [treasure maps and adventurers](treasure-maps-and-adventurers.md#random-adventurers) |
| `eve_travelmer`, `eve_travelmer_nw` | Travelling merchant with bodyguards |
| `eve_bears`, `eve_wolves`, `eve_ghoul`, `eve_brawlers`, `eve_ranger` | Creatures |
| `eve_militia`, `eve_neverwinter`, `eve_paladin`, `eve_paladinvet` | Patrols, some hireable |

## Rest ambushes

[on_pc_rest](../../src/nss/on_pc_rest.nss) rolls an ambush when the area has PvP on, `ambush` = 1 and at least one of `random1` to `random7`. The chance is about 30%. Resting is safe within 50 m of a `_safe_rest` object, or when no living enemy is left in the area. [create_ambush](../../src/nss/create_ambush.nss) spawns the group after 5 to 10 seconds. Those creatures drop no treasure, give a third of the XP and vanish after 5 minutes.

## How to add an area

1. Build it in the toolset. Resref 16 characters or fewer, no leading `_`, no `_PREFAB_` in the name.
2. Set `cr`. Add `explored`, `horse`, `restxp`, `trapped` or `ambush` as needed.
3. Link transitions both ways. Set `linkN` for areas that should refresh together, such as floors of one dungeon.
4. Place `treas_*` placeables, spawn markers and `_wp_event` waypoints.
5. In a dungeon where logging out could leave someone stranded, set `bootonrefresh` and place `bootonrefresh_wp`.
6. Unpack with nasher and check that `.are`, `.git` and `.gic` are all in the diff.
7. Run a seed. Without it the area has no ground traps, no treasure map locations and no known distance to other areas.

## How to add a spawn

1. Create a UTE in `src/ute`, or reuse one.
2. Set `randomN` (string) and `randomN_spawns` (int) on the area, using the next free N.
3. Place creature blueprint `randomN` at each spawn position.
4. Start a dev server, walk in and check the numbers. No reseed is needed.

## How to add a boss

1. Make a creature blueprint with the `ai_*` event scripts. Copying an existing boss is easiest.
2. Set `boss` = 1, plus `defeated_webhook` = 1 if you want the announcement.
3. For quest credit, add `questN` variables as described in [quests](quests.md).
4. Place it in the area. It comes back on each refresh.
5. To make it a random rare, put its resref in the UTE's `rare` string and set `rare` or `semiboss` on the creature.

DM-spawned bosses are destroyed by [dm_spawna](../../src/nss/dm_spawna.nss), so test with a real placement.

## Pitfalls in the code

- `area_cleanup` declares a second `nTrapChance` in an inner block. Ground traps therefore ignore `less_traps` and the cap of 30.
- `DetermineTrap` leaves one weight out of its total, so tangle traps never roll.
- `CreateRandomSpawns` picks the rare's slot out of the number of spawns but compares it with marker indexes. With more spawns than markers, the rare often doesn't appear.
- `on_pc_rest` works out a lower ambush chance for rangers and harpers and never uses it.
- `on_pc_rest` picks an ambush group by counting set groups, so keep `randomN` numbers without gaps.
- `eve_bears` is missing a `break`, so one case spawns an extra brown bear.
- Local variable types matter. A number stored as a string reads as 0.

## Known data problems

| Area | Problem |
|---|---|
| `deepfolk` | Variable is named `random3_`, so 8 markers go unused |
| `hr_north2` | `random4_spawns` is a string, so the group never spawns. `random2` has no markers |
| `hr_north1` (`random4`), `mere_lizard2` (`random9`) | Table and markers, no spawn count |
| `luskan_south` | `random1` is missing and `random1_spawns` holds the table name |
| `mere_central`, `mere_lizard0`, `mere_lizard1` | `random9` markers with no table |
| `mere_east`, `mere_northwest`, `mere_southwest`, `mere_west` | Tables without markers, events without waypoints |
| `luskan_eastroad` | Events without a waypoint |
| `mere_manor1` | `ambush` is a string, so there are no rest ambushes |
| `core`, `dock` | `heartbeatr_script`, so the commoner script never runs. Could be deliberate |
| `nw_se_mine1`, `pl_eastplains_t2` | Treasure placed with no `cr` |

The files in [tests/baselines](../../tests/baselines) list more of these.
