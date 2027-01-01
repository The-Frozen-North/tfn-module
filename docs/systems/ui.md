# UI, chat and staff tools

NUI windows, the player menu, chat commands, DM and developer tools, and the Discord webhooks.

## How NUI events are routed

All window events go to [on_nuievent](../../src/nss/on_nuievent.nss), set as the module's NUI script in [on_mod_load](../../src/nss/on_mod_load.nss). It picks a handler in this order:

1. The script named in `event_script` in the window's user data.
2. [0e_window](../../src/nss/0e_window.nss), for `pcdescwin`.
3. A script called `<window id>_evt`.

Two areas get an extra call. In `blak_divine` it also runs [tmog_nui_event](../../src/nss/tmog_nui_event.nss), and in the player's own house it also runs [name_pet_nui](../../src/nss/name_pet_nui.nss).

A window can skip all of this by passing an event script to `NuiCreate`. The furniture editor does that.

## Windows

| Window id | What it is | Built in | Events |
|---|---|---|---|
| `pcplayerwin` | Player menu | [0i_win_layouts](../../src/nss/0i_win_layouts.nss) | `0e_window` |
| `pcinfowin` | Wiki and Discord links | `0i_win_layouts` | `0e_window` |
| `pcoptionswin` | Player options | `0i_win_layouts` | `0e_window` |
| `pcbugwin` | Bug report | `0i_win_layouts` | `0e_window` |
| `pcdicewin` | Dice roller | `0i_win_layouts` | `0e_window` |
| `pcdescwin` | Edit description | `0i_win_layouts` | `0e_window` |
| `pcactionswin` | Edit description, unstuck, respawn | `0i_win_layouts` | `0e_window` |
| `pcrespawnconfirmwin` | Respawn confirmation | `0i_win_layouts` | `0e_window` |
| `nui_config` | Move and customise windows | [inc_nui_config](../../src/nss/inc_nui_config.nss) | [nui_config_evt](../../src/nss/nui_config_evt.nss) |
| `playerstats` | Gameplay statistics | [nui_playerstats](../../src/nss/nui_playerstats.nss) | [playerstats_evt](../../src/nss/playerstats_evt.nss) |
| `pc_xpbar` | XP bar | [inc_xp](../../src/nss/inc_xp.nss) | [pc_xpbar_evt](../../src/nss/pc_xpbar_evt.nss) |
| `restxp_nui` | Rested XP | [inc_restxp](../../src/nss/inc_restxp.nss) | [restxp_nui_evt](../../src/nss/restxp_nui_evt.nss) |
| `itemchanges`, `itemchanges_child` | Shows how an update changed your items | [inc_itemupdate](../../src/nss/inc_itemupdate.nss) | [itemchanges_evt](../../src/nss/itemchanges_evt.nss) |
| `treasuremap` | Treasure map | [inc_treasuremap](../../src/nss/inc_treasuremap.nss) | [treasuremap_evt](../../src/nss/treasuremap_evt.nss) |
| `rename_bag` | Rename a container | [rename_bag](../../src/nss/rename_bag.nss) | [rename_bag_evt](../../src/nss/rename_bag_evt.nss) |
| `keybag` | List of keys | [keybag](../../src/nss/keybag.nss) | none needed |
| `maker2cntrl` | Maker dungeon control panel | [maker2_cntrl](../../src/nss/maker2_cntrl.nss) | [maker2cntrl_evt](../../src/nss/maker2cntrl_evt.nss) |
| `plcraftwin` | Item appearance editor | [tmog_inc_layout](../../src/nss/tmog_inc_layout.nss) | `tmog_nui_event` |
| `namepet` | Name a house pet | [dlg_name_pet_win](../../src/nss/dlg_name_pet_win.nss) | `name_pet_nui` |
| `hen_ai_ask` | Offers to turn AI talk on after a first henchman is hired | [hen_ai_ask](../../src/nss/hen_ai_ask.nss) | [hen_ai_ask_evt](../../src/nss/hen_ai_ask_evt.nss) |
| `moveplaceablewin` | Furniture editor | [placeable_edit](../../src/nss/placeable_edit.nss) | [placeable_nui](../../src/nss/placeable_nui.nss) |

The appearance editor closes when a player changes area ([area_enter](../../src/nss/area_enter.nss)).

## Adding a window

The steps for a window players can move and customise are in the comment at the top of `inc_nui_config`. In short:

1. Get the geometry from `GetPersistentWindowGeometryBind`.
2. Build it with `EditableNuiWindow`, then `NuiCreate`.
3. Call `SetIsInterfaceConfigurable` if it should be movable in edit mode.
4. Call `LoadNuiConfigBinds`, even with no options.
5. Name the event script `<window id>_evt` and call `HandleEditModeEvents()` first.

Script names max out at 16 characters, so keep the window id to 12 or fewer if you use the `_evt` rule.

A throwaway window can skip all that. [rename_bag](../../src/nss/rename_bag.nss) and [rename_bag_evt](../../src/nss/rename_bag_evt.nss) are the smallest complete example.

Check everything in the event script. The client can send events for a window after the item, target or area has changed. `rename_bag_evt` checks the item still exists and still belongs to the player, which is the pattern to copy.

## Player menu and options

[0e_load_menu](../../src/nss/0e_load_menu.nss) opens the menu. The Player Menu Toggler item ([_pc_menu_toggler](../../src/nss/_pc_menu_toggler.nss)) turns it on and off, and every player is given one on login.

Options are campaign ints in a database named after the player's public CD key, so they apply to all their characters.

| Setting | Key |
|---|---|
| Menu hidden | `pc_menu_disabled` |
| Rested XP window (0 off, 1 always, 2 rest areas) | `option_restxp_ui` |
| XP bar | `option_pc_xpbar` |
| Hide Discord messages | `hide_discord` |
| NPCs Talk With AI off, only shown while [Role Weaver](roleweaver.md) is on | `option_rw_off` |

Window positions and window options are stored separately by `inc_nui_config`.

## Chat

[on_pc_chat](../../src/nss/on_pc_chat.nss) handles player chat and logs all of it. [on_nwnx_chat](../../src/nss/on_nwnx_chat.nss) adds the DM channel echo and a note when no DM is online. With [Role Weaver](roleweaver.md) on, it also passes player Talk and party chat to `rw_chat`.

| Typed | Result |
|---|---|
| `/roll <name>` | d20 plus the modifier for an ability, save or skill. Unknown names, and Intelligence, give a plain d20 |
| `lol` and similar | The character laughs |
| `TALK TO ME` (exact case) | Debug aid for stuck NPCs within 10 m |

Dead characters can't talk or whisper, and [on_pc_voiceb](../../src/nss/on_pc_voiceb.nss) blocks voice commands when dead or incapacitated.

## Examine

[on_pc_examineb](../../src/nss/on_pc_examineb.nss) shows active effects on party members only, adds the required level to item descriptions, and fills in text for custom item properties.

## DM limits

Set up in `on_mod_load`. A developer is someone whose player name and CD key both match a pair in `env.2da` (`GetIsDeveloper` in [inc_debug](../../src/nss/inc_debug.nss)). Being a DM doesn't make you one.

| Action | Rule | Script |
|---|---|---|
| Difficulty, factions, reputation, time, date | Nobody | [dm_never](../../src/nss/dm_never.nss) |
| Set stat, give item, set variable, give level, run debug script | Developers, logged to Discord | [dm_chk_dev](../../src/nss/dm_chk_dev.nss) |
| Give gold, XP or alignment | DMs from 0 to 500 at a time, developers any amount | [dm_chk_limit](../../src/nss/dm_chk_limit.nss) |
| Jump to areas starting with `_` | Developers | [dm_chk_area_dev](../../src/nss/dm_chk_area_dev.nss), [dm_chk_goto_dev](../../src/nss/dm_chk_goto_dev.nss) |
| Spawn objects | Creatures and placeables only | [dm_spawnb](../../src/nss/dm_spawnb.nss) |
| Spawn a boss, a henchman or a `_` object | Destroyed again straight away | [dm_spawna](../../src/nss/dm_spawna.nss) |
| Barter | Logged | [dm_barter_endb](../../src/nss/dm_barter_endb.nss) |

## Developer tools

Developers are given the `_dev_tool` book on login, and it's taken away from everyone else. It opens a conversation with XP, gold, buffs, quest states, treasure tools, teleports, coordinates, the debug log and advancing time. Each `dlg_*` script behind it checks `GetIsDeveloper` again, so do the same if you add one.

These are run by name from the debug console, which only developers can use.

| Script | Does | Needs the dev server |
|---|---|---|
| [dev_refresh](../../src/nss/dev_refresh.nss) | Cleans up and refreshes the area | no |
| [dev_revealmap](../../src/nss/dev_revealmap.nss) | Explores the map | yes |
| [dev_lootvortex](../../src/nss/dev_lootvortex.nss) | Kills everything and gathers the loot | yes |
| [dev_arealootval](../../src/nss/dev_arealootval.nss), [dev_allarealoot](../../src/nss/dev_allarealoot.nss) | Loot value for one area or all of them | yes |
| [dev_xpvalues](../../src/nss/dev_xpvalues.nss) | Logs XP per area by level | yes |
| [dev_listloot](../../src/nss/dev_listloot.nss) | Loot listing | yes |
| [dev_khadala](../../src/nss/dev_khadala.nss) | Gambling merchant numbers | yes |

The dev server is one with "DEV" in its name (`GetIsDevServer`). It also turns on `debug_verbose`, which sends `SendDebugMessage` output to the first player online.

## Discord webhooks

All in [inc_webhook](../../src/nss/inc_webhook.nss), sent through NWNX_WebHook. The addresses are secrets kept in `env.2da`, which the run scripts copy from `server/env` into the server's override folder. It isn't in git. Never paste its contents into code, docs or logs.

| Function | Sent when | Can be hidden |
|---|---|---|
| `LogWebhook` | Login and logout | no |
| `LevelUpWebhook` | Level up | yes |
| `DeathWebhook` | Death or petrification | yes |
| `BossDefeatedWebhook` | A `defeated_webhook` creature dies to a lower-level player | yes |
| `ValuableItemWebhook` | An item worth 14000+ is bought or identified | yes |
| `HouseBuyWebhook` | House bought | yes |
| `QuestCompleteWebhook` | Quest done, minus a list of minor quests | yes |
| `ServerWebhook` | Starting, ready, shutting down | no |
| `BugReportWebhook` | Bug report window | no |
| `SendDiscordLogMessage` (in `inc_debug`) | DM and developer actions, connects, failed character checks | no |

Most of these also message everyone in game. With no webhook set they return early, so on a dev server the in-game message is missing too. When one is set, the dev server still sends to Discord, so use a test channel or leave it blank.

## Known quirks

| Where | What happens |
|---|---|
| "Hide non-login Discord Activities" option | Does nothing. The checkbox uses the bind `hide_discord_value2`, the watch is on `hide_discord_value`, and `0e_window` waits for `hide_discord_label`. `HideDiscord` also looks up `GetPCSpeaker()` when it should use the player it was given |
| `inc_webhook` `SendDiscordMessage` | Ignores the address passed in and always uses the log one, so bug reports probably go to the log channel |
| Dice window, "choose target" | Turns on targeting mode, but no script handles the pick, so the roll is always for the player |
| `on_pc_chat` | Throws away the result of a `StringReplace`, so `lol.` doesn't laugh |
| `name_pet_nui`, `tmog_nui_event` | Run for every window event in those places. They have to check the window id |
