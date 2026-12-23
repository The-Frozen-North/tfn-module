# Dialogue

Conversations are `src/dlg/<resref>.dlg.json`, the JSON form of Neverwinter Nights DLG files. There are 416. About 100 aren't attached to any creature, placeable or door and aren't named in a script. Most of those have original campaign names (`m1q*`, `m2q*`).

Quest variables and stages are explained in [quests.md](quests.md).

## File structure

| Field | Where | Meaning |
|---|---|---|
| `StartingList` | root | Opening lines, tried top to bottom. The first one whose condition passes is used, so put the most specific first and an unconditional one last. |
| `EntryList` | root | NPC lines |
| `ReplyList` | root | Player lines |
| `RepliesList` | entry | Links to player lines. Every link that passes is shown. |
| `EntriesList` | reply | Links to NPC lines. The first link that passes is used. |
| `Index` | link | Position in the other list, from 0 |
| `Active`, `ConditionParams` | link | Condition script and its parameters |
| `Script`, `ActionParams` | entry or reply | Action script and its parameters, run when the line is reached |
| `IsChild` | link | 1 for a link to a line that's owned elsewhere. The toolset shows these in gray. |
| `EndConversation`, `EndConverAbort` | root | Scripts for a normal end and an abort. `nw_walk_wp` is the usual value. |
| `Text` | entry or reply | English is key `"0"` |
| `Quest`, `QuestEntry` | entry or reply | The engine's own journal hook. Leave `Quest` empty. |

Conditions sit on links and actions sit on lines. The same line can be reached through one link with a condition and another without.

A reply with empty text shows as "Continue", or ends the conversation if it has no links. That's engine behavior and nothing in the repo sets it.

`Quest` writes to the journal without saving a stage. No conversation uses it with a tag from our journal. The leftovers are campaign tags, listed in [dialogue_journal_tags_exist.json](../../tests/baselines/dialogue_journal_tags_exist.json).

A parameter is a `Key` and `Value` pair, both strings:

```json
{
  "__struct_id": 0,
  "Active": { "type": "resref", "value": "dlg_q_chk_eli" },
  "ConditionParams": {
    "type": "list",
    "value": [
      {
        "__struct_id": 0,
        "Key": { "type": "cexostring", "value": "target" },
        "Value": { "type": "cexostring", "value": "2" }
      }
    ]
  },
  "Index": { "type": "dword", "value": 3 }
}
```

### Text tokens

`<StartCheck>[Persuade]</Start>` marks a skill check and `<StartAction>[She nods.]</Start>` marks an action. `<FirstName>`, `<class>`, `<sir/madam>` and similar are filled in by the engine. `<CUSTOM4501>` style tokens are set by `SetCustomToken`, with the numbers in [inc_ctoken.nss](../../src/nss/inc_ctoken.nss). An action or an earlier condition has to set the token before the line is shown.

## How a conversation starts

- Creatures: [ai_onconverse](../../src/nss/ai_onconverse.nss) calls `BeginConversation` with the local string `conversation_override`, or the creature's own `Conversation` if that's empty. It does nothing if the creature is dead, petrified, in combat or can't perceive the speaker.
- Placeables: `converse`, `converse_click`, `converse_open` or `placea_converseq` as the used or clicked script.
- Doors: `converse_door`, `door_converse`, `door_converseq`.
- Code: [acad_warn](../../src/nss/acad_warn.nss), [hb_warden](../../src/nss/hb_warden.nss), `percep_dahanna` and others start one directly.

`OBJECT_SELF` in every hook is the object that owns the conversation, and `GetPCSpeaker()` is the player. When a player talks to themselves (`_dev_tool`, for example), both are the player.

## Script families

There are no `gc_` or `ga_` scripts here. A condition is `int StartingConditional()` and an action is `void main()`.

| Family | Kind | What it's for |
|---|---|---|
| `dlg_q_*` | both | Quest slots, next section |
| `dlg_chk_*` | condition | Skill, gold, items, class, cooldown and area checks |
| `dlg_set_*`, `dlg_take_*`, `dlg_give_*` | action | Set state, take or give things |
| `dlg_ship_*`, `dlg_ferry_*`, `dlg_divine_*`, `dlg_avista_*`, `dlg_relevel_*` | both | Paid services. Usually `_init` sets the price tokens, `_chkc` checks full price, `_chkp` checks the persuaded price and cooldown, `_pers` rolls. |
| `dlg_house_*`, `dlg_furn_*` | both | Player housing and furniture |
| `dlg_adventp*` | both | Random adventurer parties |
| `dlg_fam_*`, `dlg_ani_*`, `dlg_pet_*` | action, except `dlg_pet_happy` | Familiar, companion and pet choice |
| `dlg_tlp_*`, `dlg_xp`, `dlg_gold`, `dlg_qst_rest*`, `dlg_qst_temple` | action | Developer menu. They check `GetIsDeveloper`. |
| `hen_*` | both | Named henchmen |
| `fol_*` | both | Generic followers |
| `merchant*` | action | Open a shop |
| `warden_tele` | action | Jump the speaker to the waypoint named in `warden_tele_wp` on the NPC |
| `flee_q_*` | action | Advance slot 1 for everyone near, then the NPC leaves |
| `vat_*`, `vtw_*`, `lcs_*` | both | Item appearance editors |
| `nw_d1_*`, `nw_d2_*`, `nw_ch_*` | action, condition, both | BioWare scripts, mostly in [nwn-base-scripts](../../nwn-base-scripts) |
| `m1*`, `m2*`, `m3*`, `c1journ_*`, `templ_*` | both | Campaign scripts that aren't in the repo |

Two BioWare conditions are overridden and matter everywhere: [nw_d2_intl](../../src/nss/nw_d2_intl.nss) (low intelligence) always returns FALSE, and [nw_d2_intn](../../src/nss/nw_d2_intn.nss) (normal intelligence) always returns TRUE. All low-intelligence lines are off. They're on about 4400 links each.

### General scripts with parameters

Names are exact. A misspelled key is silently ignored.

| Script | Parameters | Notes |
|---|---|---|
| `dlg_chk_gold` | `gold` | Has at least this much |
| `dlg_take_gold` | `amount` | The key differs from the check |
| `dlg_chk_skill` | `skill` (row number), `value` | Compares ranks, no roll |
| `dlg_chk_lvl` | `minlvl`, `maxlvl` | Inclusive. TRUE if neither is given. |
| `dlg_has_resref` | `resref` | Item in inventory |
| `dlg_chk_areatag` | `areatag`, `not` | |
| `dlg_chk_door_opn` | `door` | |
| `dlg_rand` | `chance` | Percent |
| `dlg_chk_talked`, `dlg_set_talked` | none | Has met this NPC. Matched on NPC name, lasts until restart. |
| `dlg_set_int`, `dlg_chk_not_int` | `name`, `value` | Saved on the character. A value of 0 does nothing. |
| `dlg_set_pcdb_int` | `var`, `value` | Saved on the character |
| `dlg_chk_pcdb_int` | `var` | TRUE if non-zero |
| `dlg_set_var_int` | `var`, `val` | Local int on the NPC, shared by all players |
| `dlg_set_respawn`, `dlg_chk_respawn` | `respawn` | Respawn point |

The saved ones share a namespace with quest stages. Never use a quest tag as `name` or `var`.

## Quest hooks

The number in a hook is the slot, meaning the `questN` variable on the speaker. It isn't the quest stage.

| Script | Kind | Passes or does |
|---|---|---|
| `dlg_q_chk_eli1` to `9` | condition | Player can take slot N now |
| `dlg_q_chk_atc1` to `9` | condition | Player is exactly at the slot's stage |
| `dlg_q_chk_atp1` to `4` | condition | Player is at or past the slot's stage |
| `dlg_q_adv1` to `9` | action | Advance slot N. `dlg_q_adv1` also takes `aoe`. |
| `dlg_q_chk_advb1` to `9` | condition | Bluff against `questN_bluff_dc`. Advances on success. |
| [dlg_q_chk_eli](../../src/nss/dlg_q_chk_eli.nss), [dlg_q_chk_atp](../../src/nss/dlg_q_chk_atp.nss), [dlg_q_chk_advb](../../src/nss/dlg_q_chk_advb.nss) | condition | Same, with the slot in `target` |
| [dlg_q_adv](../../src/nss/dlg_q_adv.nss) | action | Same, with `target`, plus `aoe` = `1` |
| [dlg_q_chk_elinpc](../../src/nss/dlg_q_chk_elinpc.nss) | condition | Eligible, and the NPC tagged `npc_tag` is alive, in sight and within 15 m |
| [dlg_q_chk_multi](../../src/nss/dlg_q_chk_multi.nss) | condition | `quest` and `stages`, such as `q_golems` and `20,21,26`. Uses real stage numbers and no slot. |
| `dlg_qst_ckgrad` | condition | Same check as `dlg_q_chk_atp1` |

Use the `target` form for slots 10 to 19. There's no `dlg_q_chk_atc` or numbered `atp` above 4. Numbered scripts ignore `target`.

With `aoe` = `1` every PC within 30 m is advanced, each with their own eligibility check. `AdvanceQuestSphere` always uses slot 1, so `aoe` with any other target advances the wrong slot. All current uses are slot 1.

### Example

`rolkid` has `quest1` = `01_q_bugbear_bandits` and `quest2` = `03_q_bugbear_bandits`. The wagon in the bandit cave grants stage 2.

| Player stage | Opening condition that passes | Then |
|---|---|---|
| 0 | `dlg_q_chk_eli`, target 1 | Offer, and `dlg_q_adv` target 1 on accept |
| 1 | none, falls to the last opening | "Any luck finding those supplies?" The turn-in reply is hidden. |
| 2 | none, falls to the last opening | The turn-in reply shows through `dlg_q_chk_eli` target 2, and its answer runs `dlg_q_adv` target 2 |
| 3 | `dlg_q_chk_atp2` | "You're out of luck" |

## Skill checks

A roll happens inside a condition on the link from the player's line to the NPC's answer. The success line comes first with the rolling condition, and the failure line comes second with none:

```
Reply "[Persuade] Pay me more."      link condition: dlg_chk_perscd   (hidden during cooldown)
  1. Entry "[Success] Fine."         link condition: dlg_chk_pers     (rolls)
  2. Entry "[Failure] No."           no condition
```

Never put a rolling condition on a link to a player line. It would roll while the list of replies is being built.

| Roll | Cooldown check | DC from | Notes |
|---|---|---|---|
| [dlg_chk_pers](../../src/nss/dlg_chk_pers.nss) | `dlg_chk_perscd` | `dc`, or local int `persuade_dc` | |
| [dlg_chk_bluf](../../src/nss/dlg_chk_bluf.nss) | `dlg_chk_blufcd` | `dc`, or `bluff_dc`, or 13 | 1 point toward chaos, even on failure |
| [dlg_chk_inti](../../src/nss/dlg_chk_inti.nss) | `dlg_chk_inticd` | `dc`, or `intimidate_dc` | |
| `dlg_bluf_chk` | `dlg_bluf_chkused` | `bluff` | Older pair |
| `dlg_inti_chk` | `dlg_inti_chkused` | `intimidate` | Older pair, no XP |
| `dlg_rob_intim` | `dlg_chk_robicd` | `dc` | Pays `gold`, 3 points toward evil |
| `dlg_chk_blufrob` | `dlg_chk_brobcd` | `dc`, or 13 | Pays `gold`, 3 points toward chaos |
| `dlg_q_chk_advb*` | none | `questN_bluff_dc` | 4 points toward chaos, half quest XP |
| `hen_hirepe` | `hen_chkpecd` | 11 + 6 per henchman | Hires on success |
| `fol_hirepem` | `fol_chkpecd` | 10 + 6 per follower | Hires on success |

Keep a roll with its own cooldown script.

Cooldowns last 15 minutes. `SetTemporaryInt` in [inc_persist](../../src/nss/inc_persist.nss) keeps them on the module, keyed by CD key, character name and NPC tag, so NPCs that share a tag share the cooldown. It always stores 1, whatever value you pass. Most rolls set the cooldown only on failure. The robbery, ship, ferry and henchman rolls set it either way.

Without a `dc` or a local variable, persuade and intimidate roll against 0. Set one.

## Hidden lines: `false` and `_false`

A condition naming a script that doesn't exist fails, and the line is hidden. The module uses `false` (67 links, 1 action) and `_false` (16 links) on purpose to switch off lines without deleting them. Neither script exists. Don't create them, and don't clean up those links.

They appear in `aghaaz`, `cavallas`, `ferron`, `graxx`, `guardian`, `juni`, `maker3_ghost`, `seer`, `hen_daelan`, `hen_linu`, `hen_sharwyn` and `hen_tomi`, and as `_false` in `aldo`, `m1q2_emernik`, `m1q5a07aldo` and `m1q5a07hect`.

Any other missing condition hides its line too, which is how a typo looks. A missing action just doesn't run. Known ones are in [dialogue_scripts_exist.json](../../tests/baselines/dialogue_scripts_exist.json).

## Shops

| Script | Store comes from | Used by |
|---|---|---|
| [merchant](../../src/nss/merchant.nss) | Local string `merchant` on the NPC, a store tag | Fixed shopkeepers |
| [merchant_local](../../src/nss/merchant_local.nss) | Local object `merchant`, created by `SetMaster` | Henchmen |
| [merchant_travel](../../src/nss/merchant_travel.nss) | Local object `store`, set by `eve_travelmer` and `eve_travelmer_nw` | Traveling merchants |
| [merchant_no_mark](../../src/nss/merchant_no_mark.nss) | Local string `merchant` | Opens at flat prices |

All four restock the store if it's due. All but the last go through `OpenMerchant` in [inc_merchant](../../src/nss/inc_merchant.nss), which applies appraise and charisma. If `OpenMerchant` can't find the store, nothing opens and only a debug message is sent. The `merchant` string also makes a plot or immortal NPC `dm_immune` in `area_init`.

## Henchmen and followers

| Step | Henchman | Follower |
|---|---|---|
| Hired by someone else | `hen_chk_hired` | `fol_chk_hired`, `fol_chk_hiredm` |
| Hired by the speaker | `hen_chk_master` | `fol_chkmaster` |
| Speaker has none | `hen_chknone` | `fol_chknone` |
| Free hire | `hen_none_hire` | `fol_none_hire` |
| Persuade hire | `hen_chkpecd` then `hen_hirepe` | `fol_chkpecd` then `fol_hirepem` |
| Dismiss | `hen_dismiss` | `fol_dismiss` |
| Weapon choice | | `fol_range`, `fol_melee`, checked by `fol_chk_range`, `fol_chk_melee` |

`hen_chk_master` also puts the henchman back in the party if they lost their master, so it isn't a pure check. `SetMaster` in [inc_henchman](../../src/nss/inc_henchman.nss) only works on resrefs that start with `hen`.

Henchman personal quests start from a placeable with its own conversation: `brooch`, `chalice`, `document` and `elixir`. They use `dlg_q_chk_elinpc` to require the right henchman nearby.

## Adding or editing a conversation

The toolset is safest for new branches. For JSON edits:

1. Add new lines at the end of `EntryList` or `ReplyList`. Inserting or deleting in the middle shifts every `Index` after it.
2. Copy an existing node of the same kind so all fields are there. Keep `__struct_id` in step with the position in its list, as in the other files.
3. Add the link in the parent's `RepliesList` or `EntriesList`. Mind the order.
4. Set scripts and parameters. Resrefs are at most 16 characters.
5. For quest hooks, check that every object using the conversation has the matching `questN`. Search for the resref in `src/git`, `src/utc`, `src/utp` and `src/utd`.
6. For a new file, set `Conversation` on the speaker. Killable NPCs need it on the blueprint, see "Instance or blueprint?" in [quests.md](quests.md).
7. Run `python -m pytest tests/test_data.py tests/test_quests.py`. It catches bad links, unreachable lines, missing scripts, bad slots and hooks with no matching speaker variable.

The tests don't check parameter names, or whether a condition script is used as an action. Check those by reading the script.

To turn a line off, put `false` in `Active` on each link to it.

## Pitfalls

- Hooks read variables from the speaker. Reusing a conversation on another NPC without the same slots makes its quest lines disappear.
- Conditions run every time the engine works out which lines to show. Keep side effects to links from a reply to an entry.
- `dlg_q_chk_multi` and `dlg_qst_*` hold stage numbers or quest assumptions outside the slots. Check them when renumbering.
- Local variables on the NPC are shared by every player who talks to it. Use a saved value or a key with the player in it for per-player state.
- `seer` passes `maxlevel` to `dlg_chk_lvl`, which reads `maxlvl`. The condition always passes.
- `adventureparty1` passes `isleader` and `greeting` to [dlg_adventp1c](../../src/nss/dlg_adventp1c.nss), which reads neither. So every party member can give the leader's greeting. The script does read `isnotleader`, but nothing sets it.
- `merc_kendrack` uses `fol_chk_ranged` and `fol_chk_meleed`, which don't exist, so its weapon choice lines never show.
- `herban` and `drake` name alignment scripts that don't exist (`dlg_good1`, `dlg_chaos1evil1`, `dlg_chao1`, `dlg_evil1`), so those choices don't shift alignment.
