# Quests

Quest state is one integer per quest per character, saved in the .bic. Quest content is mostly local variables on creatures, placeables, items, triggers and areas. The code is in [inc_quest.nss](../../src/nss/inc_quest.nss). Conversation hooks are covered in [dialogue.md](dialogue.md).

## Data model

| Piece | Where | Notes |
|---|---|---|
| Quest text | [module.jrl.json](../../src/jrl/module.jrl.json) | One category per quest. `Tag` is the quest tag, `EntryList[].ID` the stage, `End` = 1 marks a completed stage. |
| Stage reference | local string | `NN_tag`: two digits, underscore, journal tag. `02_q_mirror` is stage 2 of `q_mirror`. |
| Player state | `SQLocalsPlayer` int named after the tag | 0 or missing means not started. |
| Bounty timer | `SQLocalsPlayer` int `<tag>_reset` | Unix time when the bounty reopens. |
| Restore lists | module local strings `quests` and `bounties` | CSV of tags, built at module load. |
| Quest NPC list | area local string `quest_npcs` | CSV of object IDs, used for yellow names. |

`q_` tags are quests and `b_` tags are repeatable bounties. The prefix decides which restore list a tag goes in, whether it resets, and which statistic goes up on completion. Any other prefix is never collected for restore.

Parsing is `GetSubString(s, 0, 2)` for the stage and `GetSubString(s, 3, 27)` for the tag. So stages run 1 to 99, tags are at most 27 characters, and `2_q_x` parses wrong. Stage 0 or lower is never eligible.

Stages only go up. `SetQuestEntry` returns early if the saved value is already equal or higher.

## Local variables

`N` is a slot. Loops run while `i < HIGHEST_QUEST_COUNT` (20), so slots are 1 to 19. The highest slot in the data is 16. A slot is one stage transition, so a giver that starts a quest and also takes the turn-in uses two slots.

Slots have nothing to do with stage numbers: `quest2` can hold `03_q_maze`.

### Slot variables

Unless noted, these are read by [inc_quest.nss](../../src/nss/inc_quest.nss) from the object passed in as `oQuestObject`. An unset int reads as 0, an unset string as empty.

| Variable | Type | If unset | Read by | Meaning |
|---|---|---|---|---|
| `questN` | string `NN_tag` | slot is ignored | `GetIsQuestStageEligible`, `GetIsAtQuestStage`, `GetIsCurrentlyAtQuestStage`, `AdvanceQuest`; also [area_init](../../src/nss/area_init.nss), and slot 1 only in [area_refresh](../../src/nss/area_refresh.nss) and [party_credit](../../src/nss/party_credit.nss) | Stage this slot grants or checks |
| `questN_prereqM` | string `NN_tag` | no requirement | `GetIsQuestStageEligible` | M is 1 to 19. Player must be at or past that stage. All must pass. |
| `questN_jumpstage` | int | 0 | `GetIsQuestStageEligible` | Non-zero allows any lower current stage. Without it the player must be exactly one stage behind. |
| `questN_reward_xp_tier` | int 1 to 4 | no XP | `AdvanceQuest` | Base 50, 100, 200, 400 |
| `questN_reward_xp_level` | int | no XP | `AdvanceQuest` | Expected character level. Tier and level must both be above 0. |
| `questN_reward_gold` | int | 0 | `AdvanceQuest` | Adjusted by charisma, then rounded, in `CharismaModifiedGold` ([inc_gold](../../src/nss/inc_gold.nss)) |
| `questN_reward_item` | string, item resref | none | `AdvanceQuest` | Created on the player, initialized and identified |
| `questN_pc_script` | string, script | none | `AdvanceQuest` | Runs on the player, before rewards |
| `questN_self_script` | string, script | none | `AdvanceQuest` | Runs on the caller's `OBJECT_SELF`. No current data uses it. |
| `questN_nohighlight` | int | 0 | `UpdateQuestgiverHighlights`, `IsPCEligibleForQuestFromNPC` | Hides this slot from yellow names and "talk to me" barks |
| `questN_bluff_dc` | int | 0 | [dlg_q_chk_advb](../../src/nss/dlg_q_chk_advb.nss) and `dlg_q_chk_advb1` to `9` | DC for bluffing the stage |

XP comes from `GiveQuestXPToPC` in [inc_xp.nss](../../src/nss/inc_xp.nss). It first adds 10% of the base per expected level. Then it adds 10% for each level the player is under the expected level and takes off 20% for each level over, clamped between 20% and 150%. Bluffed stages pay half XP.

### Other quest variables

| Variable | On | Type | If unset | Read by | Meaning |
|---|---|---|---|---|---|
| `quest_kill` | creature | int, slot number | 0, nothing advances | `party_credit` | Slot to advance for every credited player when it dies |
| `quest_item` | creature or treasure placeable | string, item resref | no drop | `party_credit` | Item put in personal loot for players eligible for `quest1` |
| `talktome_sound` | NPC | string | plays the voice chat | [hb_q_talktome](../../src/nss/hb_q_talktome.nss) | Sound for the bark |
| `talktome_text` | NPC | string | silent | `hb_q_talktome` | Spoken line for the bark |
| `heartbeat_script` | NPC | string | none | creature AI | Set to `hb_q_talktome` to call out to eligible players within 15 m |
| `quest_npcs` | area | string, CSV | none | `UpdateQuestgiverHighlights`, `ClearAllQuestgiverHighlightsInAreaForPC` | Set by code, don't set it by hand |

Names that look right but do nothing include `questN_xp_tier`, `questN_xp_level` and `quest1_item`. [checks.py](../../tests/checks.py) has the allowed suffixes in `QUEST_SUFFIX`.

## Functions

| Function | What it does |
|---|---|
| `GetQuestEntry(oPC, tag)` | Returns the stage. Also writes the journal entry if the journal is behind, so it isn't a pure read. |
| `SetQuestEntry(oPC, tag, stage)` | Saves a higher stage and updates the journal. No rewards, no prerequisites, no bounty timer, no statistics, no webhook, no highlight refresh. |
| `GetIsQuestStageEligible(obj, oPC, slot, bBluff)` | Player is one stage behind (or lower, with jumpstage) and passes every prerequisite |
| `GetIsAtQuestStage(obj, oPC, slot)` | At or past the slot's stage |
| `GetIsCurrentlyAtQuestStage(obj, oPC, slot)` | Exactly at the slot's stage |
| `AdvanceQuest(obj, oPC, slot, bBluff)` | Checks eligibility, then does everything in the next section |
| `AdvanceQuestSphere(obj, slot, radius)` | `AdvanceQuest` for each PC within 30 m by default. It passes a literal `1` and ignores the slot argument. |
| `RefreshCompletedBounties(oPC, time, list)` | Clears bounties whose timer is up |
| `GetQuestEntries(oPC)` | Rebuilds the journal from the module lists at login |

With `bBluff` the "one stage behind" check is skipped completely. The comment in the source says it skips one stage, but the code allows any number. Prerequisites still apply.

### What AdvanceQuest does, in order

1. Returns if the player isn't eligible.
2. Saves the stage and updates the journal.
3. Runs `questN_pc_script`, then `questN_self_script`.
4. Gives XP, item and gold.
5. For a completed `b_` quest, sets `<tag>_reset` to now plus 6 hours if it isn't set.
6. If the quest object is an item, shows the "stash away" message.
7. If the stage is completed, sends the webhook (`q_` only, with a list of skipped names in `QuestCompleteWebhook`, [inc_webhook](../../src/nss/inc_webhook.nss)) and adds to `quests_completed` or `bounties_completed`.
8. Refreshes yellow names in the quest object's area.

## Who calls it

| Trigger | Script | How |
|---|---|---|
| Conversation | `dlg_q_adv*`, `dlg_q_chk_*` | `OBJECT_SELF` is the speaker. See [dialogue.md](dialogue.md). |
| Kill | [party_credit](../../src/nss/party_credit.nss) | `AdvanceQuest(OBJECT_SELF, oPC, quest_kill)` |
| Picking up an item tagged `quest` | [on_item_acq](../../src/nss/on_item_acq.nss) | Slot 1 of the item, then the item is destroyed whether or not the quest moved |
| Entering an area | [enter_charwood](../../src/nss/enter_charwood.nss), [enter_lith](../../src/nss/enter_lith.nss) | Slot 1 of the area |
| Leaving after a rescue | [flee_q_adv1](../../src/nss/flee_q_adv1.nss), [flee_q_janis](../../src/nss/flee_q_janis.nss) | Sphere, slot 1 |
| Curing werewolves | [q_silver_charm](../../src/nss/q_silver_charm.nss) | Sphere, slot 1 of the target |
| Golem leaders dying | [maker3_d_aghaaz](../../src/nss/maker3_d_aghaaz.nss), [maker3_d_ferron](../../src/nss/maker3_d_ferron.nss) | Picks a slot from the player's `q_golems` stage |
| Login | [on_client_ent](../../src/nss/on_client_ent.nss) | Restore, bounty refresh, and `SetQuestEntry(oPC, "q_wailing", 1)` for everyone |
| Module heartbeat | [on_mod_heartb](../../src/nss/on_mod_heartb.nss) | Bounty refresh for every player |

These set stages by number with `SetQuestEntry`, so changing stage numbers in the journal means changing them too:

- `ferd_conv_act`, `ferd_ondeath`, `is_q_cock_fcap`: `q_cockatrice` and its two sub-quests. They call `GiveQuestXPToPC` themselves.
- [dlg_maker3_psrc](../../src/nss/dlg_maker3_psrc.nss): `q_golems` 21 and 27.
- `ud_obl_q_trigger`, `x2_s1_beantimag`, `x2_s1_beholdray`: `q_beholder_prot` 2 and 4. The last two are edited copies of BioWare spell scripts.
- `dlg_qst_restob`, `dlg_qst_restor`, `dlg_qst_temple`: developer menu.

Plenty of scripts only read stages, for example the `enter_*` scripts that hide NPCs per player, [area_enter](../../src/nss/area_enter.nss), [pc_respawn](../../src/nss/pc_respawn.nss) and [inc_adv_assassin](../../src/nss/inc_adv_assassin.nss). Search for the tag before you renumber anything.

`q_golems` branches and uses stages like 10, 16, 20, 26, 50 and 51. The meaning of each is in the comment at the top of [refresh_maker3](../../src/nss/refresh_maker3.nss).

## Kills and quest items

[ai_ondeath](../../src/nss/ai_ondeath.nss) runs `party_credit` when the killer is a player, a player's associate, or the creature is marked `player_tagged`. Treasure placeables run it when opened or destroyed.

Credit goes to every PC within 40 m of the corpse (`PARTY_DST_MAX` in [inc_party](../../src/nss/inc_party.nss)). They don't have to be grouped. For each one:

1. XP, then `AdvanceQuest` with the `quest_kill` slot. Creatures only.
2. If `quest_item` and `quest1` are set and the player is eligible for `quest1`, the item is created in their personal loot with the tag `quest`.
3. Picking it up fires `on_item_acq`, which advances slot 1 of the item.

What follows from that:

- The creature or container's `quest1` and the item's own `quest1` must name the same stage. The first decides who gets the drop, the second does the advancing. Rewards for the stage go on the item.
- `quest_item` always uses slot 1. `quest_kill` can point at any slot.
- Don't put `quest_kill` and `quest_item` on the same creature for the same stage. The kill advances first, so nobody is eligible for the item.
- A dead creature's loot bag only copies `quest1` and `quest_item`.
- Setting `quest1` or `quest_item` forces a loot bag every time.
- `no_credit` = 1 stops everything. [ai_onspawn](../../src/nss/ai_onspawn.nss) sets it on immortal creatures, so `quest_kill` won't work on them.

[rand_bandit](../../src/nss/rand_bandit.nss) sets `quest1` and `quest_item` from script, for the bandit mage gem bounty.

## Bounties

A finished bounty gets `<tag>_reset` = now + `BOUNTY_RESET_TIME` (21600 seconds, 6 real hours). `RefreshCompletedBounty` runs at login and each module heartbeat. When the time has passed it deletes both saved keys, removes the journal entry and tells the player. On a dev server, developers get theirs back on the next check.

The timer is only set by `AdvanceQuest` landing on a stage with `End` = 1. A bounty finished through `SetQuestEntry`, or with no `End` stage, never reopens. An unfinished bounty has no timer and stays open.

## Login restore

1. `InitialiseAreas` in [on_mod_load](../../src/nss/on_mod_load.nss) runs `area_init` on each area, skipping resrefs that start with `_` and area names that start with `_PREFAB_`.
2. `area_init` reads slots 1 to 19 on each placed creature and adds the tags to `quests` or `bounties`. It doesn't look at placeables, triggers, items or areas.
3. `on_mod_load` then adds six tags by hand: `q_cockatrice_fbasilisk`, `q_cockatrice_fgorgon`, `q_daelan`, `q_linu`, `q_sharwyn`, `q_tomi`.
4. At login, players with more than 0 XP get `GetQuestEntries`, which re-adds each listed quest's journal entry.

If no placed creature carries your quest's tag, add it to that block in `on_mod_load`. Otherwise the saved stage survives but the journal entry is missing after a relog until some script reads the quest. For a `b_` tag you'd have to add it to `bounties`, or it never resets.

`q_luskan_ghoul` and `q_lurks` are the only journal tags on neither list. `q_luskan_ghoul` exists only in the journal and `q_lurks` has no stages.

[on_validatea](../../src/nss/on_validatea.nss) also uses both lists, for a one-time move of old saved values.

## Yellow names

`UpdateQuestgiverHighlights` runs on area enter and after each `AdvanceQuest`. It colors NPCs in `quest_npcs` that have an eligible slot without `questN_nohighlight`. `area_exit` clears it.

An NPC is listed if it has a quest slot and is plot, immortal, or in the commoner, defender or merchant faction. Creatures recreated by `area_refresh` are only listed if they have `quest1`, so start at slot 1.

Use `questN_nohighlight` on NPCs that only check a stage, like gate guards.

## Instance or blueprint?

Placed creatures that aren't immortal, aren't `hen_*` and don't have `skip` = 1 are destroyed by `area_init`. `area_refresh` recreates them from the blueprint resref. Quest variables on the .git instance are lost.

| Object | Put quest variables on |
|---|---|
| Immortal NPC, `hen_*`, or `skip` = 1 | The instance in `src/git` |
| Killable creature | The blueprint in `src/utc`. If it's the only creature with that tag, put the tag on the placed instance too, because restore reads the instance. |
| `treas_*` or `plx_*` placeable | The blueprint in `src/utp` |
| Other placeable | The instance, with `skip` = 1 if it has an inventory |
| Trigger, door, area | The instance |

This reading depends on immortal creatures still being flagged immortal when `area_init` runs, since `ai_onspawn` turns the flag off. That event order hasn't been checked in the engine. The data fits it: most giver prerequisites exist only on instances.

It also makes some instance data dead. `leorio1`, `gulnan`, `desther`, `torin`, `baram` and the `ogre_lord` in `hr_south_hgcave` have quest values in .git that differ from their blueprints, and the blueprint wins. Several of these are in [quest_variables.json](../../tests/baselines/quest_variables.json).

## Adding a quest

Example: an NPC asks for an item, a boss drops it, the NPC pays out.

1. Add a category to `module.jrl.json` with tag `q_example`, stages 1, 2 and 3, and `End` = 1 on stage 3 only.
2. On the giver, set `quest1` = `01_q_example`, `quest2` = `03_q_example` and the `quest2_reward_*` values. Add `quest1_prereq1` if something has to come first.
3. In the giver's conversation, show the offer with `dlg_q_chk_eli1` and run `dlg_q_adv1` on accept. For the turn-in use `dlg_q_chk_eli2` and `dlg_q_adv2`. Slot 2 is eligible only at stage 2, so the player can't skip the item.
4. Make the item blueprint with `quest1` = `02_q_example`.
5. On the boss blueprint set `quest1` = `02_q_example` and `quest_item` = the item resref. For a plain kill quest, use `quest_kill` = 1 instead.
6. Check restore: here the giver carries the tag, so it's fine.
7. Optionally set `heartbeat_script` = `hb_q_talktome` on the giver.
8. Run `python -m pytest tests/test_quests.py tests/test_data.py`. A failure names the new problem. Fix it and leave the baseline alone.
9. Test in game with a fresh character, relog at each stage, and try it with a second player nearby.

For a bounty use a `b_` tag. The rest is the same.

## Tracing a quest

1. Read the journal category for the stage list.
2. Search `src` for `_q_example`. That finds every `questN` and prerequisite, and tells you who grants each stage.
3. Search `src/nss` for `"q_example"` to find scripted reads and writes.
4. For each object with a slot, note its `Conversation` and look in that .dlg.json for `dlg_q_*` hooks with the same slot.
5. For items, search for the resref in `quest_item` and `questN_reward_item` values.

If a player is stuck, compare their saved stage with the slot. Eligible means exactly one less, unless jumpstage is set.

## Pitfalls

- `AdvanceQuestSphere` always uses slot 1. Everything that calls it today uses slot 1, so it's harmless until someone passes another slot.
- `dlg_q_adv1` and `dlg_q_adv` support the `aoe` parameter. `dlg_q_adv2` to `9` ignore it.
- `questN_self_script` runs on whatever called `AdvanceQuest`. For an item pickup that's the module, since `on_item_acq` is a module event.
- Never give a normal item the tag `quest`. It's destroyed on pickup.
- Int variables have to be ints. `core_warden_s` has `quest2_nohighlight` as a string, so it reads as 0.
- `End` on a middle stage counts as a completion, sends the webhook, and starts the timer for bounties.
- Prerequisites are "at or past". There's no way to say "exactly" or "not" in variables. Use a conversation condition for that.
- Renumbering stages breaks existing characters, since the old number stays in their .bic.
- `luskan_baram0`, `bandit_cave` and `hr_south_hgcave` name journal tags that don't exist. They're in the baseline.
- `ud_obelisk` sets `quest2_reward_xp_*` with no `quest2`, so its `quest1` stage pays no XP.
