# Player lifecycle

What runs, in order, from the moment a player connects until they leave. Saved keys mentioned here are described in [persistence.md](../persistence.md).

## Event scripts

Module events are set in [module.ifo.json](../../src/ifo/module.ifo.json). NWNX events are subscribed in [on_mod_load](../../src/nss/on_mod_load.nss).

| Event | Script |
|---|---|
| NWNX client connect, before and after | [on_pc_connectb](../../src/nss/on_pc_connectb.nss), [on_pc_connect](../../src/nss/on_pc_connect.nss) |
| NWNX character validation, after | [on_validatea](../../src/nss/on_validatea.nss) |
| NWNX character validation failure | [on_pc_elc](../../src/nss/on_pc_elc.nss) |
| Client enter | [on_client_ent](../../src/nss/on_client_ent.nss) |
| Area enter, exit | [area_enter](../../src/nss/area_enter.nss), [area_exit](../../src/nss/area_exit.nss) |
| Module heartbeat | [mod_check_init](../../src/nss/mod_check_init.nss), which swaps itself for [on_mod_heartb](../../src/nss/on_mod_heartb.nss) once the server is ready |
| Dying, death, respawn | [on_pc_dying](../../src/nss/on_pc_dying.nss), [on_pc_death](../../src/nss/on_pc_death.nss), [on_pc_respawn](../../src/nss/on_pc_respawn.nss) |
| Rest | [on_pc_rest](../../src/nss/on_pc_rest.nss) |
| Level up | [on_pc_level_up](../../src/nss/on_pc_level_up.nss) |
| Item acquired | [on_item_acq](../../src/nss/on_item_acq.nss) |
| NWNX character save, before | [on_pc_save](../../src/nss/on_pc_save.nss) |
| Client leave, NWNX disconnect after | [on_client_exit](../../src/nss/on_client_exit.nss), [on_pc_dconnect](../../src/nss/on_pc_dconnect.nss) |

Areas get their enter and exit scripts from [area_init](../../src/nss/area_init.nss) at load. An area's own script goes in the `enter_script` local.

## Login

### Before the character is in the world

[on_validatea](../../src/nss/on_validatea.nss) skips characters with 0 XP. For the rest:

1. If `migrated` isn't 1, copy the old NWNX_Object data to SQL. See [migration](#migration).
2. Build the logout location from `LOC_A`, `LOC_X`, `LOC_Y`, `LOC_Z`, `LOC_O`.
3. If that area has `bootonrefresh` and its `cleaned_time` differs from the saved `LogoutAreaCleanedTime`, use the boot waypoint of `RefreshBootArea` instead. An area can name its own with `bootonrefresh_wp_override`.
4. Create a waypoint tagged with the CD key and `.bic` name and pass it to `NWNX_Player_SetPersistentLocation`.

The waypoint is made once per server session. Later logins in the same session reuse it unless the player is being booted.

### Client enter

[on_client_ent](../../src/nss/on_client_ent.nss), in order:

1. Record the base race.
2. Save `player_name`, set the Home map pin, run `AddRestedXPOnLogin` (it retries until the area is valid), load map pins.
3. Log it, post to Discord, make sure the character has a UUID.
4. Set the creature event scripts on the PC, delete three retired items, run `70_featfix`, apply horse effects, fire equip events.
5. If XP is above 0:
   - rebuild the journal from saved quest stages and reopen expired bounties
   - rehire henchmen, who are let go at logout
   - reapply the death penalty effect
   - kill the character if `DEAD` is 1, petrify it if `PETRIFIED` is 1, otherwise set hit points to `CURRENT_HP`
   - set plot items to zero weight
6. If XP is 0, run [new_character](../../src/nss/new_character.nss) after 0.01 seconds.
7. Start `q_wailing` at stage 1. `SetQuestEntry` only raises stages, so this does nothing for older characters.
8. Give the menu item, show the welcome text and the chosen temple, show the XP bar, update outdated items (`UpdatePCOwnedItemProperties`).

### First login

[new_character](../../src/nss/new_character.nss) decides by XP alone. It:

1. Gives 1 XP, so this never runs twice.
2. Destroys everything the character carries and takes all gold.
3. Gives 3 healing potions, a healing kit, a torch and 200 gold adjusted by Charisma.
4. Gives class gear, plus a weapon matching any Weapon Focus feat.
5. Tops up with 100 to 300 more gold a second later, depending on gear value.
6. Starts a conversation with Sedos after 3 seconds.

New characters start in `acad_lobby`. Things tied to the CD key are there right away: house, bank, pets, account stats and window settings.

### Entering an area

[area_enter](../../src/nss/area_enter.nss) runs on login and on every transition. It warns if the character can't be saved, loads the menu bar and window positions, imports the explored map, starts the area's refresh timer, and saves `LogoutAreaCleanedTime` and `RefreshBootArea`. Then it runs the area's `enter_script`. Underdark areas turn the minimap off.

## Migration

Old characters kept their data in NWNX_Object storage. `on_validatea` copies it once: quest stages, bounties and their `_reset` times, `map_*`, `highcliff`, `DEAD` and `CURRENT_HP`. Quest values are only copied when they are higher than what SQL already has. Saved location isn't copied, that part is commented out.

`migrated` is then set to 1 on every login. For new migrations, follow [the steps in persistence.md](../persistence.md#migrating-a-key).

## Saving

Two separate things have to happen:

1. `SavePCInfo` in [inc_persist](../../src/nss/inc_persist.nss) writes position, explored map, map pins and hit points into the character's database in memory.
2. An export writes the `.bic` to disk.

| When | `SavePCInfo` | Export |
|---|---|---|
| Module heartbeat, 6 s | yes | yes, before `SavePCInfo` |
| Rest finished or cancelled | yes | yes |
| Respawn | yes, after 1.0 s | yes, after 1.1 s |
| Death, petrification | yes | next heartbeat |
| Logout | yes | by the engine, order not verified |
| House storage or bank used | no | yes |
| Entering an area while flagged as bartering | no | yes |
| Level up | no | next heartbeat |

The heartbeat exports first, so position and hit points in the file are one beat old.

[on_pc_save](../../src/nss/on_pc_save.nss) cancels any save while `CanSavePCInfo` is false, which means polymorphed or bartering.

## Death

1. [on_pc_dying](../../src/nss/on_pc_dying.nss) kills at 0 hit points. There is no bleeding out.
2. [on_pc_death](../../src/nss/on_pc_death.nss) checks `PETRIFIED` first. A petrified character that dies respawns straight away.
3. If `DEAD` was 0, it adds 1 to `times_died`, counts the stats and leaves a bloodstain that survives restarts.
4. It sets `DEAD` to 1 and calls `SavePCInfo`.
5. The death window opens after 4.5 seconds with the respawn cost.

Logging out while dead doesn't help. `on_client_ent` kills the character again, and `DEAD` is already 1 so `times_died` doesn't go up.

### Revive

`DoRevive` in [on_mod_heartb](../../src/nss/on_mod_heartb.nss) checks each dead PC and henchman every heartbeat. It brings them back when:

- they aren't in combat
- a living, non-animal creature that is friendly or neutral and out of combat is within 30 metres
- no enemy is in that range, and none is seen near the helper
- `times_died` is 3 or less

So a character gets three revives, and the fourth death needs a respawn or a spell. Each revive applies a penalty of `times_died` times a quarter of base Constitution (`DetermineDeathEffectPenalty` in [inc_general](../../src/nss/inc_general.nss)).

A petrified character with charges on a Salve of Stone to Flesh is freed under the same conditions.

### Respawn

[on_pc_respawn](../../src/nss/on_pc_respawn.nss) ignores players who are neither dead nor petrified, then runs [pc_respawn](../../src/nss/pc_respawn.nss):

1. Deletes `DEAD`, `PETRIFIED` and `times_died`, and removes the penalty.
2. Resurrects, heals, dismounts and strips effects.
3. Jumps to `RESPAWN_<respawn>`, or `RESPAWN_NEVERWINTER` if that waypoint doesn't exist.
4. Resets faction standing and runs [pc_dth_penalty](../../src/nss/pc_dth_penalty.nss).
5. Saves and exports.
6. In the Hall of Justice, low level characters on the main quest are offered a militia helper.

The cost comes from [inc_penalty](../../src/nss/inc_penalty.nss). Nothing is lost below 3000 XP.

| | Cost |
|---|---|
| XP | 30 per level, never enough to lose a level |
| Gold | 10 plus 1/30 of net worth, capped at 75 per level. Items count for a third of their value, 3000 at most each |

Dead henchmen are let go. Living ones are rested.

### Spells

| Spell | Script | Brings back the dead | Resets `times_died` | Clears `PETRIFIED` |
|---|---|---|---|---|
| Raise Dead | [nw_s0_raisdead](../../src/nss/nw_s0_raisdead.nss) | yes | yes for players | no |
| Resurrection | [nw_s0_resserec](../../src/nss/nw_s0_resserec.nss) | yes, full health | no | no |
| Greater Restoration | [nw_s0_grrestore](../../src/nss/nw_s0_grrestore.nss) | no | yes | yes |
| Stone to Flesh | [x0_s0_stoflesh](../../src/nss/x0_s0_stoflesh.nss) | no | no | yes |

None of these delete `DEAD`. The next heartbeat does that for anyone alive and not petrified.

## Rest

[on_pc_rest](../../src/nss/on_pc_rest.nss) rolls for an ambush when rest starts. Rangers and Harper Scouts nearby lower the chance, and a `_safe_rest` object or no enemies around removes it.

On finish it clears temporary item properties, counts the stat, shows remaining revives, pays out house rested XP and tells the player if they're in a rested XP area. It then falls into the cancelled branch, which saves and exports. Cancelling a rest also saves.

Resting doesn't reset `times_died`.

## Rested XP

In [inc_restxp](../../src/nss/inc_restxp.nss). The bonus doubles kill XP until the bank (`PCRestXP`) runs out. Quest XP gets no bonus.

| Source | Rate |
|---|---|
| Online in an area with the `restxp` local, or in your own house | Fills the cap in 24 hours, added each heartbeat |
| Logged out in one of those places | 7.5% of the online rate, added at login from `RESTXP_LAST_SAVE` |
| Resting at home | 4%, 8% or 12% of the cap by house type, every 6 hours |

The cap is 700 plus 130 per level. Spending happens in `GetRestModifiedExperience`, called when XP is given.

## Level up

[on_pc_level_up](../../src/nss/on_pc_level_up.nss) refuses the level while polymorphed, or if an epic spell or feat was taken without enough class levels. `CancelLevelUp` does that by dropping XP and giving it back 0.3 seconds later. Otherwise it runs `70_featfix`. If the level beats `highest_level`, it posts to Discord and celebrates.

Paying for a relevel ([dlg_relevel_do](../../src/nss/dlg_relevel_do.nss), [dlg_relevel_pers](../../src/nss/dlg_relevel_pers.nss)) sets XP to 1 and back again. `highest_level` keeps the announcements from repeating.

## Keys

Picking up a key runs `AddKeyToPlayer` in [inc_key](../../src/nss/inc_key.nss) from [on_item_acq](../../src/nss/on_item_acq.nss). It saves `haskeytag_<tag>`, stores the name and description in `key_info`, creates the key bag if needed and destroys the item. This covers key base items without `nokeybag`, and anything with `is_key`.

Locked doors run [door_failopen](../../src/nss/door_failopen.nss), which compares the lock's key tag with the bag. A few places check in their own scripts, such as [door_layenne](../../src/nss/door_layenne.nss), [door_meld](../../src/nss/door_meld.nss), [layenne_ped_act](../../src/nss/layenne_ped_act.nss) and [ud_obl_firstgate](../../src/nss/ud_obl_firstgate.nss). The pedestals and the obelisk gate use the key up. [party_credit](../../src/nss/party_credit.nss) checks the bag when it hands out key drops.

`GetNumKeysOwned` always returns 0. Nothing calls it.

## Logout

[on_client_exit](../../src/nss/on_client_exit.nss) runs `SavePCInfo`, stamps `RESTXP_LAST_SAVE`, lets henchmen and followers go so they don't turn hostile, and logs it. Hired henchmen come back at login through `RehireHenchman` if the server hasn't restarted. The hire is a module local with the player's UUID.

## Known problems

Found by reading the code. None were reproduced in game.

- Resurrection keeps `times_died`, although it is the stronger spell. The next death still counts from the old number.
- Raise Dead on a henchman doesn't reset their count. It deletes the player key, and henchmen use a local.
- Dismissing at logout. The loops in `on_client_exit` go up by index while the list gets shorter, so with two or more henchmen or followers every second one is probably skipped. It depends on the engine updating the party at once, not verified.
- Map pins are probably lost about two heartbeats after login, see [persistence.md](../persistence.md#other-tables-in-the-character-database).
- Characters that still have the old `pc_menu_disabled` key set to 1 can't open the Information window, and nothing clears it.
- Swapped event scripts. `on_client_ent` puts [on_pc_spellcast](../../src/nss/on_pc_spellcast.nss) on melee attacked and [on_pc_attacked](../../src/nss/on_pc_attacked.nss) on spell cast at. Each one asks for the wrong attacker, so the silent "I was attacked" call to the party can be missed.
