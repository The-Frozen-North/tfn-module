# Creature AI

How creatures think in this module, which local variables tune them, and how to change one creature without breaking the rest.

AI behaviour is meant to stay as it is. The tests deliberately don't cover it, so nothing will warn you if a "cleanup" makes monsters act differently. Don't refactor these files in passing. If you have to touch one, try it in game on the dev server.

## Which AI a creature uses

| Creatures | Scripts | Notes |
|---|---|---|
| Nearly everything (444 of 505 blueprints) | `ai_on*` plus `inc_ai*` | Based on Gigaschatten's AI, heavily edited here |
| The 13 `hen_*` henchmen | `j_ai_*` plus `j_inc_*` | Jasperre's AI 1.3. The owner wants it kept |
| Hired followers | swapped at runtime | [inc_follower](../../src/nss/inc_follower.nss) `AssignHenchmanScripts` puts them on `j_ai_*`, `AssignNormalScripts` puts them back |
| 32 `sum_*` summons | `nw_ch_ac*` | BioWare associate AI |
| `llast_mercenary` | `nw_c2_default*` | BioWare default |
| `random1` to `random9`, validators, `_unstucker` and similar | blank | Markers and helpers that don't need AI |

There are no `gs_*` files any more. The Gigaschatten library now lives in `inc_ai*.nss`, but its functions and variables still start with `gs` or `GS_`.

## Edit the blueprint, since placed creatures get replaced

[area_init](../../src/nss/area_init.nss) walks each area, records the resref and position of every placed creature, destroys it, and respawns it from the blueprint. Edits made to a placed instance (variables, scripts, gear) are lost. Change the `.utc` in `src/utc`, or make a new blueprint.

Exceptions that stay as placed: immortal creatures, `hen_*`, and anything with the local int `skip` = 1. Creatures with a `random*` resref become random spawn points.

## Event scripts

| Event | Script | What it does |
|---|---|---|
| Spawn | [ai_onspawn](../../src/nss/ai_onspawn.nss) | HP, loot extras, listen patterns, weapon memory, then the spawn scripts |
| Heartbeat | [ai_onheartb](../../src/nss/ai_onheartb.nss) | Detect and stealth modes, torch, ambush, patrol, walking home, then the heartbeat scripts |
| Notice | [ai_onpercep](../../src/nss/ai_onpercep.nss) | Reacts to seeing or hearing someone |
| Attacked | [ai_onattacked](../../src/nss/ai_onattacked.nss) | Starts combat, runs `attack_script` |
| Damaged | [ai_ondamaged](../../src/nss/ai_ondamaged.nss) | Starts combat, runs `attack_script` and `damage_script` |
| Spell cast at | [ai_onspellcast](../../src/nss/ai_onspellcast.nss) | Starts combat on harmful spells, runs `attack_script` |
| End of combat round | [ai_oncombrnd](../../src/nss/ai_oncombrnd.nss) | Picks the next action, runs `combatround_script` |
| Conversation | [ai_onconverse](../../src/nss/ai_onconverse.nss) | Talking, and the shouts creatures use to call each other |
| Disturbed | [ai_ondisturb](../../src/nss/ai_ondisturb.nss) | Inventory changes |
| Blocked | [ai_onblocked](../../src/nss/ai_onblocked.nss) | Doors and obstacles |
| Rested | [ai_onrest](../../src/nss/ai_onrest.nss) | Clears once-per-rest state |
| Death | [ai_ondeath](../../src/nss/ai_ondeath.nss) | Murder check, credit, morale, `death_script` |
| User defined | [ai_onuserdef](../../src/nss/ai_onuserdef.nss) | Runs [ai_run](../../src/nss/ai_run.nss) on the heartbeat event |

### User-defined events

Every handler signals an event to its own creature. The constants are in [inc_ai_event](../../src/nss/inc_ai_event.nss).

| Number | Event | Number | Event |
|---|---|---|---|
| 10000 | blocked | 10006 | heartbeat |
| 10001 | combat round end | 10007 | perception |
| 10002 | conversation | 10008 | physically attacked |
| 10003 | damaged | 10009 | rested |
| 10004 | death | 10010 | spawn |
| 10005 | disturbed | 10011 | spell cast at |

`ai_onuserdef` only acts on 10006. If you give a creature its own user-defined script, call `ai_run` on 10006 or it stops wandering, resting and healing.

## What happens in each phase

### Spawn

- `DetermineMaxHitPoints` in [inc_general](../../src/nss/inc_general.nss) re-rolls HP. Immortal, boss, semiboss and rare creatures get the maximum.
- The immortal flag is turned into the locals `immortal` and `no_credit`. These creatures can be knocked down and get up again 120 to 240 seconds later.
- Playable-race creatures have a 1 in 4 chance of a potion and 1 in 8 of pickpocket loot, plus some gold. Gold is x3 for a boss and x2 for semiboss, rare or immortal.
- One in six creatures never uses stealth. Bosses and semibosses are left out of that roll.
- Runs `spawn_script`, then the area's `creature_spawn_script`.

### Idle

[ai_run](../../src/nss/ai_run.nss) goes in order: follow, check for combat, cure and heal, rest, then a 25% chance per beat to wander, chat or sit. Creatures with INT below 6 only walk.

The allowed actions are a bit mask in [inc_ai](../../src/nss/inc_ai.nss) (walk 1, creature 2, door 4, item 8, placeable 16, rest 32, follow 64, heal 128). Defaults come from INT and race in `gsAIGetDefaultActionMatrix`.

A creature returns to its spawn point if it strays more than 5 m. Merchants get half that, and herbivores and creatures hostile to defenders get ten times as much. After 25 beats in the wrong area it jumps home.

Patrols (`patrol` = 1) use BioWare's `WalkWayPoints`, with waypoint tags like `WP_<tag>_01` and `POST_<tag>`. The older Gigaschatten tags (`GS_AI_ANCHOR_`, `GS_AI_IA_`, `GS_WP_`) do nothing, because the calls in `ai_run` are commented out.

### Combat

`gsCBDetermineCombatRound` in [inc_ai_combat](../../src/nss/inc_ai_combat.nss) does this each round:

1. Herbivores flee.
2. Picks a target and marks it as a temporary enemy, for itself and for same-faction creatures within 30 m that can see it.
3. Shouts, and calls for reinforcements when its side looks weaker.
4. Runs `X2_SPECIAL_COMBAT_AI_SCRIPT` if set.
5. Ranged creatures back away from close targets.
6. Picks one of its classes (weighted by level), which sets how likely it is to attack or cast. Distance, arcane spell failure and remaining spells adjust that.

`FastBuff` lets casters buff instantly on first sight, once until they rest.

### Morale

In `inc_general`. Creatures near a death, a gibbing or a badly wounded friend make a Will-style check and may flee. Base DCs are 12 for a gib, 8 for a death and 6 for damage at a third of HP or less, within 30 m. Bosses, semibosses and henchmen have it easier. Undead, constructs and oozes don't check, and herbivores and commoners always panic.

### Death and murder

[ai_ondeath](../../src/nss/ai_ondeath.nss) decides whether a kill was a murder. It applies to victims in the Commoner and Defender factions killed by a PC, or by most of that PC's associates. The PC shifts 5 points towards evil, `innocents_killed` goes up, and non-evil followers and henchmen leave. It is skipped when a non-PC enemy of the victim is within 30 m, or when the victim had surrendered.

Otherwise [party_credit](../../src/nss/party_credit.nss) hands out XP and loot, if a PC or associate made the kill or `player_tagged` is set.

## Tuning variables

Set these on the blueprint. All are ints (1 = on) unless the table says otherwise. Watch the type: `GetLocalInt` reads a string variable as 0.

### What kind of creature it is

| Variable | Effect |
|---|---|
| `boss`, `semiboss`, `rare` | Max HP, more gold, better loot and XP, morale bonus |
| `merchant` (string) | The store it runs. If set, the creature returns to its spawn point after 2.5 m |
| `ambient` | Never walks back to its spawn point |
| `herbivore` | Flees and always panics |
| `familiar`, `companion` | Familiar or animal companion type to give it |
| `follower` | Treated as a hireable follower |

### Behaviour

| Variable | Effect |
|---|---|
| `range` | Prefers its ranged weapon. Set automatically if it spawns holding one |
| `no_wander` | Stays at its spawn point |
| `patrol` | Walks its waypoints |
| `no_stealth`, `no_rest`, `no_pet`, `no_potion` | Turns that behaviour off |
| `no_elem_death` | No elemental death effect |
| `gibbed` | Setting it up front stops the creature being gibbed |

### Rewards and announcements

| Variable | Effect |
|---|---|
| `no_credit` | No XP or loot |
| `half_loot` | Halves the chance of treasure |
| `defeated_webhook` | Announces the kill in game and on Discord, if the killer is lower level than the creature |

### Script hooks

All strings, holding a script name.

| Variable | Runs |
|---|---|
| `spawn_script` | End of spawn |
| `heartbeat_script` | Each heartbeat, except beats where it is walking home |
| `perception_script` | On notice |
| `attack_script` | When attacked, damaged, or hit by a harmful spell |
| `damage_script` | When damaged |
| `combatround_script` | End of combat round |
| `battlecry_script` | When it would shout |
| `death_script` | On death |
| `conversation_override` | Dialogue to open in place of its own |
| `X2_SPECIAL_COMBAT_AI_SCRIPT` | Before the default combat choice |

Areas have two of their own: `creature_spawn_script` and `creature_heartbeat_script`. They run for every creature in the area.

[create_ambush](../../src/nss/create_ambush.nss) sets `ambush`, `ambush_target` and `ambush_location` on creatures it spawns.

### Don't set these

The AI writes these itself: `combat`, `player_tagged`, `spawn`, `cr`, `area_cr`, `melee_weapon`, `range_weapon`, `offhand`, `melee_attacked`, `fast_buffed`, `gsanc`, `healers_kit_cd`, `fear`, `fear_cd`, `check_bash`, `battlecry_cd`, `sitting`, `pet`, `times_died`, `selected`, `aoe_to_cleanup`, `Generic_Surrender`, anything starting `morale_`, and anything starting `GS_CB_`, `GS_AI_` or `GS_C2_`.

I found no script that reads `ranged` (on `bandit_outlaw`, probably meant to be `range`) or `omnivore`. `CREATURE_VAR_USE_SPAWN_STEALTH` on the cobras is only read by a BioWare script they don't use.

## Changing one creature

Work down this list and stop at the first thing that does the job.

1. Set a tuning variable on its blueprint.
2. Hang a script on one of the hooks. Working examples: [damage_surrender](../../src/nss/damage_surrender.nss) (gives up at 10% HP or 20 HP, whichever is higher), [attack_gohostile](../../src/nss/attack_gohostile.nss), [hb_ghost](../../src/nss/hb_ghost.nss), [hb_friendify](../../src/nss/hb_friendify.nss).
3. Write a special combat script. The target is the local object `X2_NW_I0_GENERIC_INTRUDER` on the creature. Call `SetCreatureOverrideAIScriptFinished` when you've handled the round, or the default AI acts as well. [x2_ai_shadow](../../src/nss/x2_ai_shadow.nss) and [x2_ai_behold](../../src/nss/x2_ai_behold.nss) are examples.
4. Replace one event script on the blueprint, and call the original `ai_on*` script from yours.

Editing `ai_on*` or `inc_ai*` changes nearly every creature in the game.

## Henchmen and Jasperre's AI

[j_ai_onspawn](../../src/nss/j_ai_onspawn.nss) sets the options. [j_ai_detercombat](../../src/nss/j_ai_detercombat.nss) calls `AI_DetermineCombatRound` in [j_inc_generic_ai](../../src/nss/j_inc_generic_ai.nss), which is about 16,000 lines long. Treat that file as something to configure from outside.

The heartbeat, conversation and death scripts are this module's own. [j_ai_onheartbeat](../../src/nss/j_ai_onheartbeat.nss) keeps Jasperre's version commented out and handles following, reviving a dead master, banter, stealth and re-equipping. It calls `j_ai_detercombat` twice per beat in combat. It also reads `heartbeat_script` and `battlecry_script`.

A henchman can have a custom combat script through `SetCustomAIFileName`.

## Known quirks

Found by reading the code. Listed so nobody "fixes" one by accident and shifts the balance. Ask first.

| Where | What happens |
|---|---|
| [inc_commoner](../../src/nss/inc_commoner.nss) `SpawnCommoner` | Sets the conversation script to `ai_on_conversec`, but the file is [ai_onconversec](../../src/nss/ai_onconversec.nss). It also sets a heartbeat script `ai_commoner`, which doesn't exist |
| `j_ai_onspawn` | `GetLevelByClass(CLASS_TYPE_CLERIC > 0)` has a misplaced bracket and checks bard, so cleric henchmen aren't flagged as healers |
| `sum_pm_shadow`, `sum_sd_shadow` blueprints | The variable name has a trailing space, so `x2_ai_shadow` never runs for them |
| `stirge` blueprint | `boss` is stored as a string, so it isn't treated as a boss |
| `ai_onattacked` | The line that clears `melee_attacked` sits after a `return`, so an archer that switched to melee doesn't switch back |
| `ai_ondamaged` | Returns early when it has a target, so the 25% chance to switch targets never happens |
| `ai_run` | `nSitting++` stores the old value, so the sitting limit is never reached |
| `ai_run` | Operator order means healing ignores the action mask |
| `inc_ai_combat` `FastBuff` | Using the death domain power spends the trickery domain power |
| `inc_ai_combat` `gsCBTalentCounterMeasure` | The invisibility purge branch casts See Invisibility at the enemy |
| `inc_ai_combat` `gsCBGetCreatureAtLocation` | Race ids are used as a bit mask, so dwarves, elves, gnomes and halflings look to be skipped when placing area spells |
| `inc_ai_combat` `gsC2AdjustSpellEffectiveness` | Nothing outside the library calls it, so creatures don't learn which spells work |
