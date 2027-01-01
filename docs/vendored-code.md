# Code that came from somewhere else

A lot of `src/nss` was written by other people. This lists what, where it came from according to the file headers, whether it was changed here, and how to treat it.

"Vendored" doesn't mean untouched. Many of these files have been edited for this module, so don't overwrite one with a fresh copy from upstream without checking its history.

## What the tests treat as vendored

[tests/tfn.py](../tests/tfn.py) has a `VENDORED` pattern that matches script names starting `nw_`, `x0_`, `x1_`, `x2_`, `x3_`, `70_`, `nwnx_`, `rw_`, `j_`, `util_` or `gs_`. The script checks in `tests/test_scripts.py` and the quest scan in `tests/test_quests.py` skip those files.

| Prefix | Files | Edited here since import | Origin |
|---|---|---|---|
| `nw_` | 491 | 242 | BioWare, mostly the Community Patch versions |
| `x0_` | 265 | 45 | BioWare, Shadows of Undrentide |
| `x1_` | 5 | 1 | BioWare |
| `x2_` | 162 | 58 | BioWare, Hordes of the Underdark |
| `x3_` | 28 | 8 | BioWare, patch 1.69 |
| `70_` | 269 | 30 | Community Patch 1.70 to 1.72 |
| `nwnx` | 49 | 41 | NWNX:EE. Mostly version updates |
| `rw_` | 17 | 16 | Role Weaver, cut down to what we use |
| `j_` | 22 | 20 | Jasperre's AI |
| `util_` | 7 | 2 | Squatting Monk's utilities and others |
| `gs_` | 0 | | Gigaschatten. Renamed, see below |

"Edited" means a commit touched the file after the bulk import, and that includes mass edits.

Two gaps in the pattern:

- It needs an underscore, so it misses `nwnx.nss`.
- `gs_` matches nothing. The Gigaschatten code is `inc_ai*.nss`, which the tests treat as ours. That suits it, since it's edited all the time.

## Matched by the pattern

### BioWare scripts and the Community Patch

Nearly every file differs from the copy in `nwn-base-scripts/`, mostly because these are the Community Patch 1.72 versions (credited to Shadooow in [70_inc_main](../src/nss/70_inc_main.nss)). That makes git history the better way to spot local edits.

The most-edited ones: [nw_i0_spells](../src/nss/nw_i0_spells.nss), [nw_s0_knock](../src/nss/nw_s0_knock.nss), [nw_i0_generic](../src/nss/nw_i0_generic.nss), [x0_inc_henai](../src/nss/x0_inc_henai.nss), [x0_i0_spells](../src/nss/x0_i0_spells.nss), [x2_s1_beholdray](../src/nss/x2_s1_beholdray.nss), [x2_s0_darkfire](../src/nss/x2_s0_darkfire.nss), [x2_inc_spellhook](../src/nss/x2_inc_spellhook.nss), [70_inc_spells](../src/nss/70_inc_spells.nss), [70_ai_henchman](../src/nss/70_ai_henchman.nss), [70_ai_generic](../src/nss/70_ai_generic.nss), [70_spellhook](../src/nss/70_spellhook.nss).

Treat as: ours to edit when a spell or feat needs it, with small changes. The includes are pulled in by hundreds of scripts, so editing one changes all of them. See [spells and combat](systems/spells-and-combat.md).

### NWNX headers

`nwnx*.nss` are the script side of the NWNX:EE plugins.

Treat as: don't edit. Update them together with the server image, because the two have to match.

A header being here doesn't mean its plugin runs. `config/common.env` skips everything by default and turns plugins on one at a time. These have headers but are off, so calling them does nothing: Appearance, Data, Dialog, Encounter, ItemProperty, MaxLevel, Race, Rename, Reveal, SkillRanks, SQL, Redis, Lua. Check the file before using a new one.

### Role Weaver

The `rw_*` scripts and everything in `roleweaver` are [Role Weaver](https://github.com/RoleWeaverInfo/roleweaver-server), commit `97718a5`, under the [MIT license](../roleweaver/LICENSE). They let [NPCs talk with AI](systems/roleweaver.md), which is off by default.

Only 16 of its 92 game scripts are here, plus `rw_story_ctx`, where Role Weaver leaves a gap for each module to fill in its own quests. Shops, trading, moving items, quests, encounters, translation, DM spawning and its own party system were left out. Familiars only talk, follow and stay. That took the scripts from about 8,000 lines to about 1,900. The rest was changed for our henchmen, our older NWNX headers and our treasure chests.

The Python service is nearly untouched. We changed `llm_settings.py` and `provider.py` (local models, keys from the environment, when to use a gesture), `actions.py` (what each gesture is for), `redis_wire.py` and `web.py` (addresses in Docker), and took out the splash picture. `run.py`, `npcs.json`, `lookup.py`, `wiki.py`, `facts.json` and `places.json` are ours. `recollection.py` no longer remembers what an NPC made up. Parts of it do nothing here because the game never sends them anything. `module_reader` comes from the same authors' RWSoloSuite, also MIT.

Treat as: ours to edit. A fresh copy from upstream won't drop in.

### Jasperre's AI

`j_*` is Jasperre's AI 1.3, used by henchmen and hired followers. It was added unchanged in July 2023, then got the "BePower update" and local fixes. The heartbeat, conversation and death scripts say in their comments that they don't use Jasperre's version.

[j_inc_henchman](../src/nss/j_inc_henchman.nss) is mostly a copy of `x0_inc_henai`.

Treat as: keep it. The owner wants this AI. Change settings in [j_ai_onspawn](../src/nss/j_ai_onspawn.nss) and leave [j_inc_generic_ai](../src/nss/j_inc_generic_ai.nss) alone. See [creature AI](systems/creature-ai.md).

### Utilities

| Files | Origin |
|---|---|
| `util_i_color`, `util_i_debug`, `util_i_varlists` and others | Squatting Monk, [nwn-core-framework](https://github.com/squattingmonk/nwn-core-framework) |
| [util_i_csvlists](../src/nss/util_i_csvlists.nss) | Squatting Monk and tinygiant98. Edited here |
| [util_i_itemprop](../src/nss/util_i_itemprop.nss) | [Finaldeath's nwscript_utility_scripts](https://github.com/Finaldeath/nwscript_utility_scripts). Edited here |

Treat as: use them, and avoid editing.

## Not matched, but still from elsewhere

The tests check these like our own scripts. That's fine, since they get edited here.

| Files | Origin per header | Treat as |
|---|---|---|
| [inc_ai](../src/nss/inc_ai.nss), [inc_ai_combat](../src/nss/inc_ai_combat.nss) (and 2, 3), [inc_ai_event](../src/nss/inc_ai_event.nss), [inc_ai_time](../src/nss/inc_ai_time.nss), [inc_ai_waypoint](../src/nss/inc_ai_waypoint.nss) | Gigaschatten | Ours now, but behaviour stays the same. `inc_ai_time` warns that it can set off engine bugs |
| [inc_sql](../src/nss/inc_sql.nss) | SQLocalsPlayer, functions by Daz, from Finaldeath's repo | Don't change the table or key format. Saved characters depend on it |
| [inc_webhook](../src/nss/inc_webhook.nss) | Adapted from Dark Sun by tinygiant98 | Ours |
| [inc_respawn](../src/nss/inc_respawn.nss), [door_regen](../src/nss/door_regen.nss) | Sir Elric. `inc_respawn` is Simple Creature Respawns SE 2.0 | Light edits only |
| [inc_commoner](../src/nss/inc_commoner.nss) | Ambient Commoners, copyright 2018 Rarosu | Light edits only, keep the notice |
| [inc_weather](../src/nss/inc_weather.nss) | Global Weather System 3.00 | Light edits only |
| [inc_array](../src/nss/inc_array.nss) | From the NWNX Data header | Leave alone |
| [0i_window](../src/nss/0i_window.nss), [0i_win_layouts](../src/nss/0i_win_layouts.nss), [0i_main](../src/nss/0i_main.nss), [0i_database](../src/nss/0i_database.nss), [0e_window](../src/nss/0e_window.nss), [0e_load_menu](../src/nss/0e_load_menu.nss) | Philos, NUI menus | Ours now |
| [tmog_inc_craft](../src/nss/tmog_inc_craft.nss), [tmog_inc_window](../src/nss/tmog_inc_window.nss), [tmog_inc_layout](../src/nss/tmog_inc_layout.nss), [tmog_nui_event](../src/nss/tmog_nui_event.nss) | Philos, crafting window | Ours now |
| [on_matchangea](../src/nss/on_matchangea.nss) | Daz, Equinox Framework | Leave alone |
| [ai_onconversec](../src/nss/ai_onconversec.nss) | Floodgate Entertainment, for BioWare | Ours now |

These BioWare scripts lack the usual prefixes:

- Module events, edited here and safe to treat as ours: [on_pc_death](../src/nss/on_pc_death.nss), [on_pc_dying](../src/nss/on_pc_dying.nss), [on_pc_level_up](../src/nss/on_pc_level_up.nss), [on_item_acq](../src/nss/on_item_acq.nss), `on_pc_item_*`.
- Leftovers from the official campaigns: `q2*`, `act_cav*`, `act_q2azesplot_1`, `con_cavtalk0`, `con_talkto0`, [hb_gel_cube](../src/nss/hb_gel_cube.nss), [sum_on_spawn](../src/nss/sum_on_spawn.nss).

`nwn-base-scripts/` is the base game's script source, kept for comparing and copying. Nothing in there is ours, so don't edit it.

## Checking one file

```
git log --oneline -- src/nss/<file>.nss
diff -w nwn-base-scripts/<file>.nss src/nss/<file>.nss
```

The bulk imports are `68ffa511` (July 2020) and `209ff134` (August 2020). Later mass edits that say little about one file: `f5c45efb`, `764c8e48` (Community Patch updates) and `61a1f383` (lowercased includes).

## Bringing in more

- Keep the original header and credit.
- Say in the commit where it came from and which version.
- Commit the untouched copy first and your edits second, so the diff stays readable.
- If the prefix is new and the tests should skip it, add it to `VENDORED` and to the table above.
