# Saved data registry

Everything The Frozen North saves about players, where it lives, and who reads and writes it. Live players have years of data under these names. Renaming a key loses their data unless a migration copies the old value over.

"Not verified" below means it depends on engine or NWNX behaviour that nobody confirmed while writing this.

Related: [player lifecycle](systems/player-lifecycle.md), [housing](systems/housing.md).

## Where things are saved

| Layer | File | Scope | When it hits disk |
|---|---|---|---|
| Character file | `server/servervault/<account>/<name>.bic` | One character | `ExportAllCharacters` every module heartbeat, plus forced exports |
| `SQLocalsPlayer_*` | A SQLite database inside the `.bic` | One character | With the `.bic` |
| Item local variables | Inside the `.bic`, or in a stored container | One item | With the `.bic` or the container |
| Per CD key database | `server/database/<public CD key>.sqlite3` | All characters on that key | Right away, except `playerstats` |
| Cached account stats | In memory on the module, then the per CD key database | All characters on that key | One account per heartbeat, all of them on shutdown |
| Shared databases | `server/database/<name>.sqlite3` | Whole server | Right away |
| Seeded databases | Same folder, built from `seeded_database/*.txt` | World data | Rebuilt by every deploy |

`SqlPrepareQueryObject(GetModule(), ...)` is also used in places. That database is in memory and gone after a restart. Don't put player data there.

### What survives what

| Data | Relog | Server restart | New character, same key | Deploy |
|---|---|---|---|---|
| `.bic`, `SQLocalsPlayer_*`, item locals | yes | yes, back to the last export | no | yes |
| Per CD key database | yes | yes | yes | yes |
| Cached account stats | yes | yes after a clean shutdown. A crash loses whatever wasn't flushed | yes | yes, if the old server stops cleanly |
| `housing`, `house_placeables`, `key_info`, `lootowings`, `pcbloodstains`, `NUIDatabase` | yes | yes | yes | yes |
| `spawns`, `treasures`, `randspellbooks`, `areadistances`, `prettify`, `tmapsolutions` | yes | yes | n/a | no, wiped and reloaded |
| Module locals, `SetTemporaryInt` cooldowns, henchman hire state | yes | no | varies | no |

Local variables set on the player creature itself shouldn't be trusted across a relog. Whether the engine keeps them in the `.bic` is not verified. Use `SQLocalsPlayer_*` for anything that matters.

## Character keys (SQLocalsPlayer)

The wrapper is [inc_sql.nss](../src/nss/inc_sql.nss). Table: `sqlocalsplayer_table(type, varname, value, timestamp)`, primary key `(type, varname)`.

- The type is part of the key. An int and a string with the same name are two rows, so changing a key's type is a rename.
- A missing key reads as `0`, `0.0` or `""`. You can't tell "never set" from "set to 0" with the getters.
- Setters do nothing on non-PCs. A possessed familiar is redirected to its master.
- Object and Location values store object IDs, which mean nothing after a restart. Nothing in the module calls those setters. Store a tag plus floats like `LOC_*` does.
- `SQLocalsPlayer_IsSet`, `SQLocalsPlayer_Count` and `SQLocalsPlayer_Delete` with a type or pattern build invalid SQL (`WHERE AND ...`). They return 0 or delete nothing. See [broken helpers](#broken-helpers).

### Progress and state

| Key | Type | Meaning | Written by | Read by |
|---|---|---|---|---|
| `xp_remainder` | int | Fraction of an XP point carried to the next award, in hundredths | `GiveXPToPC` in [inc_xp](../src/nss/inc_xp.nss) | same |
| `highest_level` | int | Highest level reached. Stops the level up announcement repeating after a relevel | [on_pc_level_up](../src/nss/on_pc_level_up.nss) | same |
| `times_died` | int | Deaths since the last reset. Sets the revive penalty and the revive limit | +1 in [on_pc_death](../src/nss/on_pc_death.nss). Deleted by [pc_respawn](../src/nss/pc_respawn.nss), [nw_s0_raisdead](../src/nss/nw_s0_raisdead.nss), `DoRestoreEffect` in [nw_s0_grrestore](../src/nss/nw_s0_grrestore.nss) | `GetTimesRevived` in [inc_general](../src/nss/inc_general.nss). Henchmen use a local with the same name |
| `DEAD` | int | 1 while dead, so relogging doesn't dodge death | [on_pc_death](../src/nss/on_pc_death.nss). Deleted by [pc_respawn](../src/nss/pc_respawn.nss) and [on_mod_heartb](../src/nss/on_mod_heartb.nss) | [on_client_ent](../src/nss/on_client_ent.nss), [on_pc_death](../src/nss/on_pc_death.nss) |
| `PETRIFIED` | int | 1 while permanently petrified | `DoPetrification` in [x0_i0_spells](../src/nss/x0_i0_spells.nss). Deleted by `DoRevive` in [on_mod_heartb](../src/nss/on_mod_heartb.nss), [pc_respawn](../src/nss/pc_respawn.nss), [nw_s0_grrestore](../src/nss/nw_s0_grrestore.nss), [x0_s0_stoflesh](../src/nss/x0_s0_stoflesh.nss) | [on_client_ent](../src/nss/on_client_ent.nss), [on_pc_death](../src/nss/on_pc_death.nss) |
| `respawn` | string | Chosen temple: `NEVERWINTER`, `HIGHCLIFF`, `PORT_LLAST`, `LITH` or `LUSKAN`. Pairs with a waypoint `RESPAWN_<value>` | [dlg_set_respawn](../src/nss/dlg_set_respawn.nss) | [dlg_chk_respawn](../src/nss/dlg_chk_respawn.nss), [pc_respawn](../src/nss/pc_respawn.nss), `GetRespawnLocationName` in [inc_general](../src/nss/inc_general.nss), [on_client_ent](../src/nss/on_client_ent.nss) |
| `CURRENT_HP` | int | Hit points at the last save | `SavePCInfo` in [inc_persist](../src/nss/inc_persist.nss) | [on_client_ent](../src/nss/on_client_ent.nss) |
| `LOC_X`, `LOC_Y`, `LOC_Z`, `LOC_O` | float | Position and facing at the last save | `SavePCInfo` | [on_validatea](../src/nss/on_validatea.nss) |
| `LOC_A` | string | Tag of the area at the last save | `SavePCInfo` | [on_validatea](../src/nss/on_validatea.nss) |
| `map_<area resref>` | string | Explored minimap tiles for one area | `ExportMinimap` in [inc_persist](../src/nss/inc_persist.nss) | `ImportMinimap` |
| `LogoutAreaCleanedTime` | int | The current area's `cleaned_time` when the character entered it | [area_enter](../src/nss/area_enter.nss) | [on_validatea](../src/nss/on_validatea.nss) |
| `RefreshBootArea` | string | Tag of the last area entered that has a boot waypoint | [area_enter](../src/nss/area_enter.nss) | [on_validatea](../src/nss/on_validatea.nss) |
| `migrated` | int | 1 once the old NWNX_Object data was copied to SQL | [on_validatea](../src/nss/on_validatea.nss) | same |
| `item_revision` | int | The `treasures` `fingerprint_time` this character's items were last updated to | `ProcessItemUpdateQueue` in [inc_itemupdate](../src/nss/inc_itemupdate.nss) | `DoesPCsItemsNeedAnUpdateCheck` |

`LOC_A` uses the area's tag and `map_` uses its resref. Changing either on a live area drops the saved position or the explored map for it.

### Rested XP

All in [inc_restxp](../src/nss/inc_restxp.nss).

| Key | Type | Meaning |
|---|---|---|
| `PCRestXP` | float | Rested XP in the bank |
| `RESTXP_LAST_SAVE` | int | Unix time of the last logout, used for offline gain. Written by [on_client_exit](../src/nss/on_client_exit.nss) and `AddRestedXPOnLogin` |
| `RestXP_LastHouseRest` | int | Unix time of the last rest at home that paid out. 6 hour cooldown |

### Travel, NPC and one-off flags

| Key | Type | Meaning | Written by | Read by |
|---|---|---|---|---|
| `highcliff`, `port_llast`, `thundertree` | int | 1 after visiting. Unlocks ship destinations | [area_highcliff](../src/nss/area_highcliff.nss), [area_port_llast](../src/nss/area_port_llast.nss), [area_thundertree](../src/nss/area_thundertree.nss) | [dlg_ship_chkk1](../src/nss/dlg_ship_chkk1.nss), [dlg_ship_chkk2](../src/nss/dlg_ship_chkk2.nss). The key name comes from `ship1_known` / `ship2_known` locals on objects in the dock, port and ship areas |
| `andriel_lastbuy` | int | Unix time of the last purchase from Andriel. Restocks after 82800 s | [dlg_andriel_act](../src/nss/dlg_andriel_act.nss) | [dlg_andriel_cond](../src/nss/dlg_andriel_cond.nss) |
| `elaith` | int | Elaith dialog flag | [dlg_set_elaith](../src/nss/dlg_set_elaith.nss) | [dlg_chk_elaith](../src/nss/dlg_chk_elaith.nss) |
| `maker_password` | int | Learned the Maker's password | [dlg_set_pcdb_int](../src/nss/dlg_set_pcdb_int.nss), called from `maker3_ghost.dlg` | [dlg_chk_pcdb_int](../src/nss/dlg_chk_pcdb_int.nss) from `maker4_keeper.dlg`, [enter_maker3](../src/nss/enter_maker3.nss) |
| `emporium` | int | Daenlin dialog flag | [dlg_set_int](../src/nss/dlg_set_int.nss), called from `daenlin.dlg` | [dlg_chk_int](../src/nss/dlg_chk_int.nss), [dlg_chk_not_int](../src/nss/dlg_chk_not_int.nss) |
| `pc_menu_disabled` | int | Leftover. The live setting moved to the CD key database in 2023 | nothing any more | `PopUpPlayerInfoGUIPanel` in [0i_win_layouts](../src/nss/0i_win_layouts.nss) |

`dlg_set_int` and `dlg_set_pcdb_int` take the key name as a dialog parameter. A key can exist only in a `.dlg.json` file, so grep `src/dlg` as well as `src/nss` before you reuse or rename one.

### Dynamic keys

| Pattern | Type | Meaning | Code |
|---|---|---|---|
| `<quest tag>` | int | Quest stage. `SetQuestEntry` only ever raises it | [inc_quest](../src/nss/inc_quest.nss) |
| `<bounty tag>_reset` | int | Unix time a finished bounty opens again, 6 hours later. `RefreshCompletedBounty` deletes this and the stage | [inc_quest](../src/nss/inc_quest.nss) |
| `haskeytag_<key tag>` | int | 1 if the key is in the key bag | `AddKeyToPlayer`, `RemoveKeyFromPlayer`, `GetHasKey` in [inc_key](../src/nss/inc_key.nss). Listed by [keybag](../src/nss/keybag.nss) |
| `lootowing_<henchman tag>` | int | Gold value of loot owed between this character and a henchman | `AdjustOwedGoldValue`, `GetOwedGoldValue` in [inc_lootowing](../src/nss/inc_lootowing.nss) |
| `looted_<creature resref>` | int | 1 after the first credited kill of a boss or semiboss, which has guaranteed loot | [party_credit](../src/nss/party_credit.nss) |
| `stat_<name>` | int | Statistics, see [below](#statistics) | [inc_general](../src/nss/inc_general.nss) |
| `stat_most_powerful_killed` | string | Name of the toughest creature killed | [ai_ondeath](../src/nss/ai_ondeath.nss) |

These names come from toolset data. Changing a quest tag, key tag, henchman tag or boss resref is a save data change even if no script is touched.

- Renaming a key item's tag locks out everyone who already stashed it. They have to find the key again.
- Quest tags are also journal category tags in [module.jrl.json](../src/jrl/module.jrl.json). Content refers to them as `NN_<tag>` in `questN` locals.
- Stage numbers are saved too. Inserting a stage in the middle of a quest shifts every player who is past it. Add stages at the end or leave gaps.
- The module builds its quest and bounty lists at load by scanning areas ([area_init](../src/nss/area_init.nss)) plus six hard-coded tags in [on_mod_load](../src/nss/on_mod_load.nss).

Quest tags in the journal right now:

- Bounties: `b_closing_portal`, `b_gem`, `b_goblin`, `b_hhlich`, `b_hobgoblin`, `b_mummy`, `b_sirine`, `b_troll`, `b_ud_formian`, `b_wererat`
- Quests: `q_animal_rescue`, `q_art_theft1`, `q_art_theft2`, `q_art_theft3`, `q_artifacts_blacklake`, `q_artifacts_docks`, `q_artifacts_graveyard`, `q_artifacts_stolen`, `q_auril`, `q_beholder_prot`, `q_beholders`, `q_brother`, `q_bugbear_bandits`, `q_captain_baram`, `q_captain_kurth`, `q_captain_rethnor`, `q_captain_suljack`, `q_captain_taerl`, `q_charwood`, `q_charwood_belial`, `q_charwood_karlat`, `q_charwood_quint`, `q_cockatrice`, `q_cockatrice_fbasilisk`, `q_cockatrice_fgorgon`, `q_convict_delilah`, `q_convict_reward`, `q_convict_stirge`, `q_convict_wyvern`, `q_convict_yesgar`, `q_convict_zor`, `q_daelan`, `q_druid_bree`, `q_druid_orlane`, `q_druid_terari`, `q_dryad`, `q_gerrols_wife`, `q_golems`, `q_hotenow_pass`, `q_intellect`, `q_kidnapped`, `q_linu`, `q_lurks`, `q_luskan`, `q_luskan_ghoul`, `q_masterson`, `q_maze`, `q_mindflayers`, `q_mirror`, `q_mother`, `q_olgerds_gift`, `q_ophala_gift`, `q_prison_riot`, `q_pureblood`, `q_rescue`, `q_serpent_reward`, `q_serpent_setara`, `q_serpent_wanev`, `q_serpent_zamithra`, `q_sharwyn`, `q_star_sapphire`, `q_supplies_highcliff`, `q_supplies_port_llast`, `q_supplies_thundertree`, `q_sword_coast_boys`, `q_tome_death`, `q_tome_fire`, `q_tome_ice`, `q_tome_life`, `q_tome_resonance`, `q_tomes`, `q_tomi`, `q_undead_infestation`, `q_underdark`, `q_wailing`, `q_werewolf`, `q_werewolf_bran`, `q_werewolf_geth`, `q_werewolf_urth`, `q_wolf_mother`

Placed content also uses `b_ogre` and `q_baram`, which have no journal category.

### Other tables in the character database

| Table | Columns | Meaning |
|---|---|---|
| `pc_mappin` | `id`, `area_tag`, `pos_x`, `pos_y`, `note` | Player map pins, [inc_mappin](../src/nss/inc_mappin.nss). `MapPin_SavePCMapPins` drops and rewrites it on every save |

`MapPin_SavePCMapPins` also deletes the pin locals once it has saved them. `SavePCInfo` runs again 6 seconds later, finds no pins, and leaves the table empty. From the code, custom pins are lost shortly after login. Not checked in game.

[0i_database](../src/nss/0i_database.nss) has helpers for a `CharacterTable` too, but nothing calls them.

## Per CD key database

One file per public CD key. It holds BioWare campaign variables (`SetCampaignInt` and friends) next to plain `(var, value)` tables from [inc_cdkeyvars](../src/nss/inc_cdkeyvars.nss).

### Campaign variables

| Variable | Type | Meaning | Written by | Read by |
|---|---|---|---|---|
| `player_name` | string | Account name at last login | [on_client_ent](../src/nss/on_client_ent.nss) | `GetHousePlayerName` in [inc_housing](../src/nss/inc_housing.nss) |
| `gold` | int | House bank balance | [dlg_store_gold](../src/nss/dlg_store_gold.nss), [dlg_store_goldal](../src/nss/dlg_store_goldal.nss), [dlg_withd_gold](../src/nss/dlg_withd_gold.nss), [dlg_withd_goldal](../src/nss/dlg_withd_goldal.nss) | same, plus [dlg_chk_goldstor](../src/nss/dlg_chk_goldstor.nss), [storage_gold_use](../src/nss/storage_gold_use.nss), [dlg_store_goldit](../src/nss/dlg_store_goldit.nss) |
| `house_cost` | int | Price paid for the current or last house. Not cleared on sale | [dlg_house_buy](../src/nss/dlg_house_buy.nss) | `GetHouseSellPrice`, `GiveHouseRestingXP` |
| `house_item_revision` | int | Same idea as `item_revision`, for house storage | [inc_itemupdate](../src/nss/inc_itemupdate.nss). Deleted by [dlg_house_sell](../src/nss/dlg_house_sell.nss) | `DoesPCsHouseItemsNeedAnUpdateCheck` |
| `<CD key>_<storage resref>` | object | A whole house container with its items, `storage1` to `storage6` | [pc_storage_distu](../src/nss/pc_storage_distu.nss), [on_pc_lorea](../src/nss/on_pc_lorea.nss) | [enter_house](../src/nss/enter_house.nss) |
| `pet1_*`, `pet2_*`, `pet3_*` | mixed | House pets: `_name`, `_resref`, `_portrait_resref` (string), `_tail_model`, `_appearance_type` (int). `_location` is only ever deleted | `AdoptPet`, `AbandonPet` in [inc_housing](../src/nss/inc_housing.nss), [name_pet_nui](../src/nss/name_pet_nui.nss) | `SpawnPet` |
| `pc_menu_disabled` | int | Player turned the menu bar off | [_pc_menu_toggler](../src/nss/_pc_menu_toggler.nss) | [0e_load_menu](../src/nss/0e_load_menu.nss), [0i_win_layouts](../src/nss/0i_win_layouts.nss) |
| `hide_discord` | int | Leave this player out of Discord messages | [0e_window](../src/nss/0e_window.nss) | [inc_webhook](../src/nss/inc_webhook.nss), [0i_win_layouts](../src/nss/0i_win_layouts.nss) |
| `option_restxp_ui` | int | Rested XP window: 0 off, 1 always, 2 resting areas only | [0e_window](../src/nss/0e_window.nss) | [inc_restxp](../src/nss/inc_restxp.nss) |
| `option_pc_xpbar` | int | XP bar on or off | [0e_window](../src/nss/0e_window.nss) | [inc_xp](../src/nss/inc_xp.nss) |
| `option_rw_off` | int | Player turned AI talk with NPCs off. Deleted when they turn it back on | [0e_window](../src/nss/0e_window.nss), [hen_ai_ask_evt](../src/nss/hen_ai_ask_evt.nss) | `RWPlayerAIOff` in [rw_talk_inc](../src/nss/rw_talk_inc.nss), [0i_win_layouts](../src/nss/0i_win_layouts.nss) |
| `option_rw_asked` | int | Player was shown the first-henchman offer to turn AI talk on. Never cleared | [hen_ai_ask](../src/nss/hen_ai_ask.nss) | [hen_ai_ask](../src/nss/hen_ai_ask.nss) |

BioWare variable names are cut at 32 characters. [tools/cdkeydbmigration.py](../tools/cdkeydbmigration.py) has a list of `stat_` names that got cut before stats moved to their own table. Keep new names short.

### Tables

| Table | Keys | Meaning | Write path |
|---|---|---|---|
| `nuiconfig` | `nui_geom_<window>` | Saved window position and size | Immediate, [inc_nui_config](../src/nss/inc_nui_config.nss) |
| `nuiconfig` | `nuicfg<window>_<setting>` | Window colours, opacity, text and bar settings | Immediate, [inc_nui_config](../src/nss/inc_nui_config.nss), [nui_config_evt](../src/nss/nui_config_evt.nss) |
| `playerstats` | `stat_<name>` | Account-wide totals | Cached |

Window IDs and setting names are part of those keys. Renaming a NUI window resets everyone's layout for it.

### The cache

Stats change constantly, so `IncrementPlayerStatistic` uses `SetCachedCdkeyInt`. Values go into a `cdkeycache_<CD key>` table on the module object first.

- `UpdateOldestCachedCdkeyDB` runs at the end of [on_mod_heartb](../src/nss/on_mod_heartb.nss) and writes the account that has waited longest. With 20 active accounts each one is saved about every 2 minutes.
- `UpdateAllCachedCdkeyDBs` runs from [on_mod_shutdown](../src/nss/on_mod_shutdown.nss) and writes everything. A crash or hard kill skips it.
- The cache's primary key is the variable name alone. The same name in two cached tables would collide. Only `playerstats` is cached today.
- `GetCdkey*` reads disk and can be stale for a cached value. Use the `GetCached*` version for stats.
- Table names have to be letters and digits only.
- `SetCampaignDBTableInt` also inserts a junk row `('a', 'b')`. Nobody calls it right now. Fix it before you do.
- The Location helpers here store object IDs, so they break after a restart.

## Statistics

`IncrementPlayerStatistic` in [inc_general](../src/nss/inc_general.nss) adds to both the character's `stat_<name>` and the account's `playerstats` row. `SetPlayerStatistic` writes the character only unless told otherwise, and no caller does. `most_powerful_cr`, `most_powerful_killed` and `most_gold_carried` therefore have no account total. The window is [nui_playerstats](../src/nss/nui_playerstats.nss).

`kill_xp_value` and `total_xp_from_partys_kills` are stored times 100.

| Area | Names (all prefixed `stat_`) |
|---|---|
| Kills | `enemies_killed`, `enemies_killed_with_credit`, `bosses_killed`, `rares_killed`, `innocents_killed`, `players_killed`, `allies_killed`, `most_powerful_cr`, `most_powerful_killed`, `kill_xp_value`, `total_xp_from_partys_kills` |
| Death | `deaths`, `deaths_from_traps`, `deaths_from_players`, `deaths_from_allies`, `revived`, `respawned` |
| Attacks | `attacks_hit`, `attacks_missed`, `attacks_hit_by`, `attacks_missed_by`, `sneak_attacks_hit`, `sneak_attacks_missed`, `sneak_attacks_hit_by`, `sneak_attacks_missed_by`, `attacks_of_opportunity_hit`, `attacks_of_opportunity_missed`, `attacks_of_opportunity_hit_by`, `attacks_of_opportunity_missed_by`, `critical_hits_landed`, `critical_hits_taken`, `natural_one_attack_rolls` |
| Damage | `damage_dealt`, `damage_taken`, and `<type>_damage_dealt` / `<type>_damage_taken` for `physical`, `acid`, `cold`, `divine`, `electrical`, `fire`, `negative`, `positive`, `magic`, `sonic` |
| Spells and items | `spells_cast`, `spells_cast_from_scroll`, `spells_cast_from_item`, `potions_drunk`, `creatures_summoned`, `incoming_spells_resisted`, `outgoing_spells_resisted`, `own_spells_interrupted`, `other_spells_interrupted` |
| Skills | `locks_unlocked`, `locks_bashed`, `key_doors_opened`, `traps_triggered`, `traps_disarmed`, `pickpockets_succeeded`, and `_succeeded` / `_failed` for `persuade`, `bluff`, `intimidate` |
| Gold and loot | `gold_looted`, `treasures_looted`, `treasure_maps_completed`, `gold_earned_from_selling`, `items_sold`, `gold_spent_from_buying`, `items_bought`, `item_gold_value_assigned`, `henchman_item_gold_value_assigned`, `most_gold_carried` |
| Travel | `ferries_used`, `gold_spent_on_ferries`, `long_travel_used`, `gold_spent_on_long_travel`, `times_mounted` |
| Party | `henchman_recruited`, `henchman_died`, `followers_recruited`, `followers_died` |
| Rest and time | `time_played`, `rests_completed`, `rest_ambushes`, `time_spent_in_house`, `times_rested_in_house` |
| Quests | `quests_completed`, `bounties_completed`, `assassination_attempts_thwarted` |

## Shared databases that hold player data

| Database | Keys | Meaning | Code |
|---|---|---|---|
| `housing` | `<house tag>` (string) | CD key of the owner. No row means vacant | [inc_housing](../src/nss/inc_housing.nss) |
| `housing` | `begg`, `core`, `dock`, `blak` (string) | List of house tags in that district. Rewritten at every boot | `InitializeHouses` |
| `house_placeables` | table `placeables`, one row per `uuid` | Placed furniture | [inc_housing](../src/nss/inc_housing.nss), [placeable](../src/nss/placeable.nss) |
| `key_info` | `<key tag>_name`, `<key tag>_desc` (string) | Text for the key bag, saved when anyone picks the key up | [inc_key](../src/nss/inc_key.nss) |
| `lootowings` | `<CD key>-<CD key>`, `hench_<tag>-<tag>` (int) | Loot debt between two players or two henchmen | [inc_lootowing](../src/nss/inc_lootowing.nss) |
| `pcbloodstains` | `NextIndex` (int), `Pos<n>` (location) | Ring buffer of the last 2000 death spots | [on_pc_death](../src/nss/on_pc_death.nss), `SpawnPCBloodstains` at load |
| `NUIDatabase` | table `PlayerTable` | Old window position store. Rows are still created, the reads are commented out | [0i_database](../src/nss/0i_database.nss), [0e_load_menu](../src/nss/0e_load_menu.nss) |

House tags are built from the area tag, the door tag and the door's X and Y position. Moving or retagging a house door in the toolset orphans the owner's house. The [housing doc](systems/housing.md#house-tags) has the details.

Losing `key_info` leaves blank names in key bags until someone picks each key up again. The keys keep working.

Stock BioWare and Community Patch code also mentions `CPP`, `Deekin` and `dbHenchmen`. No module script that calls their writers turned up, but the stock code wasn't traced to the end.

## Seeded databases

These are world data. A deploy deletes them and reloads them from `seeded_database/*.txt`, so nothing about a player can live in them.

| Database | Contents | Link to player data |
|---|---|---|
| `spawns` | `finished`, `<area resref>_traps`, `<area resref>_spawn<n>` | none |
| `treasures` | `finished`, `fingerprint_time`, stored treasure containers by tag | `fingerprint_time` triggers the item update for every character and house |
| `randspellbooks` | `<resref>_numsbs_<class>`, `<resref>_rsb_<class>_<n>` | none |
| `areadistances` | tables `areadists`, `areadistshash` | none |
| `prettify` | tables `placeables`, `areatilehashes` | none |
| `tmapsolutions` | table `treasuremaps` | Treasure maps in inventories hold a `puzzleid` from here. New IDs point old maps somewhere else |

[on_mod_load](../src/nss/on_mod_load.nss) locks the server and shuts it down after a minute if `spawns` or `treasures` isn't marked `finished`.

## What else is in the .bic

XP, gold, inventory, feats and the object UUID come from the engine. [on_client_ent](../src/nss/on_client_ent.nss) calls `GetObjectUUID` so every character has one. It's used to match henchmen to their master.

Item locals travel with the item, so they are save data too:

| Local | On | Meaning |
|---|---|---|
| `uuid`, `appearance_type`, `name`, `description` | Furniture items | Link to the `house_placeables` row and what to build. `type` is read but never set |
| `puzzleid`, `acr`, `difficulty`, `treasuremap_notes` | Treasure maps | Which solution, how hard, player notes |
| `initialized`, `infinite`, `enchanted_weight_applied` | Most items | Setup in [inc_treasure](../src/nss/inc_treasure.nss) already ran |
| `stolen` | Items | Left out of the gold loss on respawn |
| `prevent_stack`, `buy_uuid`, `new_uuid` | Ammo and bought or generated items | Random value that stops stacks merging |
| `unique`, `non_unique`, `identified`, `identified_in_storage`, `loreb_wasunidentified`, `pickpocket_xp` | Items | Loot and identify bookkeeping, mostly short lived |
| `is_key`, `nokeybag` | Items | Force an item into or out of the key bag |
| `horse` | Horse items | Horse type, [mer_katla](../src/nss/mer_katla.nss) |
| `itm_evt_*`, `itm_event_*` | Items | Item event scripts, [inc_itemevent](../src/nss/inc_itemevent.nss) |
| `SelfCastEffectID<n>` | Items | Effects the item applied to its user |

`properties_hash` is read by `GetItemPropertiesHash` but nothing ever stores it, so the hash is computed again each time.

Item tags and resrefs in inventories are save data as well. Deleting a blueprint doesn't remove copies people carry.

## Broken helpers

| Helper | What it does now | Callers |
|---|---|---|
| `SQLocalsPlayer_IsSet` | Always 0 | none |
| `SQLocalsPlayer_Count` with a type or pattern | Always 0 | `GetNumKeysOwned` |
| `SQLocalsPlayer_Delete` with a type or pattern | Deletes nothing | none |
| `GetNumKeysOwned` in [inc_key](../src/nss/inc_key.nss) | Always 0. It also matches on `*` where SQL `LIKE` needs `%` | none |

Nothing in the game breaks today because nobody calls these. The key bag window runs its own query. Fix the helpers before using them. If you fix the `WHERE`, remember that `_` is a wildcard in `LIKE`.

## Adding a key

1. Pick the layer. Character progress goes in `SQLocalsPlayer_*`. Account settings and account-wide things go in the CD key database. World data that several players share gets its own campaign database.
2. Pick a name nobody uses. Grep `src/nss`, `src/dlg` and the quest list above. Quest stages sit in the same namespace with no prefix, so a plain word is risky. Use a prefix.
3. Choose the type once. It is part of the key.
4. Make `0` or `""` mean "never set", because that's what every existing character will read.
5. Store tags, resrefs or UUIDs for objects. Never store an object ID.
6. Use a Unix timestamp from `SQLite_GetTimeStamp` for cooldowns that should outlast a restart. `SetTemporaryInt` cooldowns don't.
7. If gold or items move between the `.bic` and a campaign database, call `ExportSingleCharacter` right after.
8. Add it to this page.

A new database file has to stay out of the delete list in [linux_run_server.sh](../linux_run_server.sh) and out of `STAGES` in the control panel's [core.py](../tools/control_panel/core.py).

## Migrating a key

Characters only change when they log in, and some come back after years. A migration has to stay in the code for good.

1. Read the new key. If it is unset, read the old one, convert it and write the new one.
2. Run it at login before anything reads the new key. [on_validatea](../src/nss/on_validatea.nss) is the earliest hook and already does this for the NWNX_Object data.
3. Guard it with its own flag. Don't reuse `migrated`, it is already 1 on every active character.
4. Make it safe to run twice.
5. Leave the old value in place for a few releases so you can roll back.
6. For quests, only raise the stage. `MigrateInt` in [on_validatea](../src/nss/on_validatea.nss) does this.
7. For CD key databases and shared databases you can run an offline script with the server stopped. [cdkeydbmigration.py](../tools/cdkeydbmigration.py) is an example.
8. Test on a copy of a real old character.

`on_validatea` returns early for characters with 0 XP, so brand new ones skip it.

## Backups

The repo ignores `server/`, and no backup script was found in it. Back up:

- `server/servervault/`
- every `server/database/*.sqlite3` except the six seeded ones: the per CD key files, `housing`, `house_placeables`, `key_info`, `lootowings`, `pcbloodstains`, `NUIDatabase`

Take the vault and the databases at the same moment, with the server stopped if you can. Gold and items move between them, so restoring one without the other dupes or deletes things. With the server running, use sqlite3's `.backup` command instead of copying the files.

Run a backup before every deploy. The deploy scripts keep the player databases, but they do delete files in the same folder.
