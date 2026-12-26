# Known bugs

Nothing here has been fixed yet. Before fixing one, write a check that fails because of it (see [testing.md](testing.md)). Some of these have been live for a long time, so fixing them changes what players are used to. Those need a decision first.

This repo is public, so don't list anything a player could abuse. Tell the maintainer directly.

Data problems such as missing scripts and mistyped variables are listed in full in `tests/baselines`.

## Confirmed on a test server

| Bug | Where | Effect |
|---|---|---|
| Weapons use the wrong rarity odds, and so do misc consumables | `GetStandardLootRarityWeights` in [inc_lootselect](../src/nss/inc_lootselect.nss) | The two sets of odds are swapped for those types, because `>` is worked out before `&` |
| Some loot rolls give nothing | Empty staging chests | Between 23 and 41 of 600 random rolls. Tier 1 apparel has no items at all, and tier 1 and 2 armor are each missing a rarity |
| Boss XP cap is never used | [inc_xp](../src/nss/inc_xp.nss) | Bosses stop at `XP_MAX`, and `XP_MAX_BOSS` does nothing |
| Area quest credit always uses slot 1 | `AdvanceQuestSphere` in [inc_quest](../src/nss/inc_quest.nss) | No effect today, since every caller passes 1 |
| Counting, deleting and checking saved values by type builds broken SQL | `SQLocalsPlayer_Count`, `_Delete` and `_IsSet` in [inc_sql](../src/nss/inc_sql.nss) | They always return 0 or do nothing. Nothing calls them today, so don't start |

## Checked in the code

Read twice, by two sessions. Not reproduced in game.

### Players lose something

| Bug | Where | Effect |
|---|---|---|
| Loot can be assigned to nobody | `DeterminePartyMemberThatGetsItem` in [inc_lootowing](../src/nss/inc_lootowing.nss) | Happens on the top roll only, about 1 in 1,000 when solo |
| Equipped stolen items count towards gold lost on respawn | `GetGoldLossOnRespawn` in [inc_penalty](../src/nss/inc_penalty.nss) | The loop checks `oItem` where it should check `oSlotItem` |

### Loot and shops

| Bug | Where | Effect |
|---|---|---|
| Shop asks for a chest that doesn't exist | [mer_rizolvir](../src/nss/mer_rizolvir.nss) | `_RangeRareTTNonUnique` should be `T3`, so rare tier 3 ranged weapons are never in stock |

### Everything else

| Bug | Where | Effect |
|---|---|---|
| Ground traps ignore `less_traps` and the cap of 30 | [area_cleanup](../src/nss/area_cleanup.nss) | A second `nTrapChance` hides the first |
| Negative trap weight is left out of the total | `DetermineTrap` in [inc_trap](../src/nss/inc_trap.nss) | The last type on the list, tangle, is short-changed |
| Melee and spell event scripts are swapped | [on_client_ent](../src/nss/on_client_ent.nss) | `on_pc_spellcast` runs when a player is hit, and `on_pc_attacked` when a spell is cast at them |
| Resurrection doesn't clear the death count | `nw_s0_resserec` | Raise Dead does clear it for players |
| Henchmen may not set up spells after levelling | [hen_scale](../src/nss/hen_scale.nss) | It scales twice and checks the second result, which is false when the first one already caught up |
| Commoners get scripts that don't exist | `SpawnCommoner` in [inc_commoner](../src/nss/inc_commoner.nss) | `ai_on_conversec` should be `ai_onconversec`, and there's no `ai_commoner` |
| Two events point at missing scripts | [on_mod_load](../src/nss/on_mod_load.nss) | `on_request_buya` and `on_request_sella` |
| Level check in the Seer's dialogue never applies its upper limit | `seer.dlg` | It passes `maxlevel`, and `dlg_chk_lvl` reads `maxlvl` |
| Any party member can give the leader's greeting | `adventureparty1.dlg` | It passes `isleader`, which `dlg_adventp1c` describes and never reads |
| Kendrack never mentions his weapon | `merc_kendrack.dlg` | It names `fol_chk_ranged` and `fol_chk_meleed`. The scripts are `fol_chk_range` and `fol_chk_melee` |
| Golem quest steps pay no XP | `aghaazfacdummy` and `ferronfacdummy`, two slots each | They set `questN_xp_tier` and `questN_xp_level`. The code reads `questN_reward_xp_tier` and `questN_reward_xp_level` |
| Commoner scripts never run on core and dock | `core` and `dock` areas | The variable is spelled `heartbeatr_script`. Decided: fix it |
| Shadowdancer and Pale Master shadows skip their own AI | `sum_sd_shadow`, `sum_pm_shadow` | The variable name has a space at the end |
| Three Underdark areas are flagged as outdoors and above ground | `ud_behold1`, `ud_behold2`, `ud_maker1` | They get the grass sky from `area_init`, and creature AI, henchman banter and treasure maps treat them as surface areas. Every other Underdark area is flagged underground. Fixing the flags changes AI torch use, so it needs a decision |
| Old Valen journal script names quests that don't exist | [q2_valjournal10](../src/nss/q2_valjournal10.nss), run by `cavallas.dlg` and `q2acavallas.dlg` | It adds `q2_maker` and `q2_mirror` from the original campaign, which TFN's journal doesn't have, so nothing happens |
| Bug reports go to the log channel | `SendDiscordMessage` in [inc_webhook](../src/nss/inc_webhook.nss) | It replaces the key it was given |

### Build scripts

| Bug | Where | Effect |
|---|---|---|
| The spellbook database gets the treasure data | [macos_run_server.sh](../macos_run_server.sh) | It copies `treasures.sqlite3` over `randspellbooks.sqlite3` |
| The module description comes out as `!content!` | `win_run_server.bat`, `win_run_latest_server.bat` | `endlocal` runs before the text is used |

## Reported once, still to check

From a single read of the code. Treat these as leads.

- Map pins may be wiped by the save after the one that stored them (`MapPin_SavePCMapPins` in [inc_mappin](../src/nss/inc_mappin.nss)).
- Kills never drop the creature's own equipped gear, because `party_credit` passes no inventory to `SelectLootItemCustom`.
- Logging out with several henchmen or followers may skip every second one (`on_client_exit`).
- The rare in a random spawn group may not appear when there are more spawns than markers (`area_refresh`).
- Ranger and Harper ambush reduction is worked out and not used (`on_pc_rest`).
- Random adventurer paths are weighted one off (`SelectAdventurerPath` in `inc_adventurer`).
- A `break` is missing in `eve_bears`, and `eve_ranger` puts the dialogue on the waypoint.
- An enemy who fails to resist Prayer can remove the caster's own (`nw_s0_prayer`).
- The obelisk in `ud_obelisk` has rewards for slot 2 and no slot 2, so that stage pays no XP.
- About 550 placed creatures, such as `grackguard`, have no blueprint, so they may not come back after `area_init` deletes them.
- `linux_stop_server_dev*.sh` run Compose from the repo root while the start scripts run it from `.build`, so the server may stay up.

Each system doc has the details, plus smaller quirks.
