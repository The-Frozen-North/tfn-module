# Recipes

Step-by-step instructions for the changes people ask for most. Each one says where to look, what to edit, and how to check it. Read [workflow.md](workflow.md) first, and the system doc each recipe links to.

The system docs have more recipes of their own, listed at [the end](#recipes-in-the-system-docs).

Every recipe ends the same way, even where its last step only names pytest: verify at each level in [verification.md](verification.md). Read the diff, run pytest, boot the server with `python tests/engine/run.py --boot`, run or write a suite that shows the behaviour changed, and check in game what a script can't see. A recipe isn't finished until those pass.

Contents:

1. [Change a balance number in a script](#1-change-a-balance-number-in-a-script)
2. [Change a spell](#2-change-a-spell)
3. [Change an item's properties](#3-change-an-items-properties)
4. [Change text in a conversation](#4-change-text-in-a-conversation)
5. [Add a line or a choice to a conversation](#5-add-a-line-or-a-choice-to-a-conversation)
6. [Fix a misspelled variable or script name in the data](#6-fix-a-misspelled-variable-or-script-name-in-the-data)
7. [Set a variable on an area, creature or placeable](#7-set-a-variable-on-an-area-creature-or-placeable)
8. [Change a quest's reward or step](#8-change-a-quests-reward-or-step)
9. [Change what a shop sells](#9-change-what-a-shop-sells)
10. [Change spawns, traps or locks in an area](#10-change-spawns-traps-or-locks-in-an-area)
11. [Make a server setting configurable](#11-make-a-server-setting-configurable)
12. [Add a data check](#12-add-a-data-check)
13. [Add an engine test](#13-add-an-engine-test)
14. [Fix a bug in a system that has tests](#14-fix-a-bug-in-a-system-that-has-tests)

---

## 1. Change a balance number in a script

For "make X cheaper", "lower the chance of Y" when the number is a constant in an include.

1. Find it: `grep -n "const" src/nss/inc_<system>.nss`, or `python tools/lookup.py func <CONSTANT_NAME>`.
2. Check every use: `python tools/lookup.py func <CONSTANT_NAME>`. A constant can feed more than one system.
3. Change the value. Keep the type: `0.66` stays a float, `30` stays an int.
4. If the comment next to it states the old value, update the comment.
5. Run `python -m pytest`. The `balance_constants` golden test fails, which is expected. Run `python -m pytest --update-golden` and check that `git diff tests/golden` shows only your number.
6. If the engine tests cover that system (XP, gold, loot, death, quests), they may check the old number. Fix the test to the new one and say so in the pull request.

Numbers written straight into a function, not as a constant, are not in the golden file. Search for them with `grep -n`.

## 2. Change a spell

Read [spells-and-combat.md](systems/spells-and-combat.md) first. Combat changes have no tests on purpose, so the maintainer checks them in game. [Walkthrough: Bless Weapon](walkthroughs/846-bless-weapon.md) does this end to end.

1. Find the spell's number: `grep -n "SPELL_<NAME>" nwn-base-scripts/nwscript.nss`. For Bless Weapon that's `SPELL_BLESS_WEAPON = 537`.
2. Find its script. Search for the constant in our scripts: `grep -ln "SPELL_BLESS_WEAPON" src/nss/*.nss`. The impact script is usually named after the spell, such as `x2_s0_blssweap`. With the game installed, `python tools/lookup.py 2da spells 537` shows `ImpactScript` for certain.
3. If `src/nss/<script>.nss` exists, edit it. If not, copy it from `nwn-base-scripts/` first. Either way you're replacing the game's version for everyone, players and monsters alike.
4. Make the change. Use the constants from `nwscript.nss` (`IP_CONST_DAMAGEBONUS_1d6`, `DAMAGE_TYPE_DIVINE`) rather than bare numbers.
5. Update the description players read. It's a line in `dialog.tlk`, replaced at start-up by [tlk_overrides.nss](../src/nss/tlk_overrides.nss):
   - Get the description's line number from the `SpellDesc` column: `python tools/lookup.py 2da spells 537`.
   - Get the current text: `python tools/lookup.py tlk <SpellDesc>`.
   - Add a `SetTlkOverride(<SpellDesc>, "...")` block to `tlk_overrides.nss`, copying the layout of the others there, with your change.
   - Without the game installed you can't get either value. Say so in the pull request and ask the maintainer for the line number, rather than guessing.
6. Add the spell to the table in [spells-and-combat.md](systems/spells-and-combat.md#spells-that-differ-from-the-usual-rules).
7. Run `python -m pytest`. It compiles the script.
8. Check what the spell does on a real server. Add a check to [test_spells.nss](../tests/engine/nss/test_spells.nss) that casts it and reads what it put on the target, as the Bless Weapon check does. Run the suite before your change (it should fail once you set the new expected value), then after, packing fresh: `python tests/engine/run.py test_spells`.
9. Boot check: `python tests/engine/run.py --boot`.
10. In the pull request, give the in-game check for what the suite can't see: which class casts it, on what, and what the player should see.

## 3. Change an item's properties

For "nerf this item", "this item should give +2 not +3". Read [merchants-and-items.md](systems/merchants-and-items.md).

1. Find the item: `python tools/lookup.py text "<item name>"` or `python tools/lookup.py res <word>`. Item blueprints are in `src/uti/`.
2. See what it has: `python tools/lookup.py item <resref>`. Each property is printed as its numbers and their meaning.
3. Properties are entries in `PropertiesList`:

   | Field | Meaning |
   |---|---|
   | `PropertyName` | Row of `override/itempropdef.2da`: what kind of bonus. 16 is damage, 56 is attack bonus |
   | `Subtype` | Row of the table in that row's `SubTypeResRef` column. For damage, the damage type |
   | `CostTable` | Row of `override/iprp_costtable.2da`: which table `CostValue` points into |
   | `CostValue` | The size of the bonus, as a row of that table. For damage, `IP_CONST_DAMAGEBONUS_*` in `nwscript.nss` gives the rows: 7 is 1d6, 10 is 2d6 |
   | `Param1`, `Param1Value` | An extra setting, used by few properties. 255 means none |
   | `ChanceAppear` | Always 100 |

4. To change a bonus, change `CostValue` and leave the rest. To change its type, change `Subtype`. To add a property, copy an entry from another item that has it, then fix the numbers.
5. Check the result reads right: `python tools/lookup.py item <resref>`.
6. Think about the item's value (`Cost`). The tier comes from it, and over 22000 never drops. If the change should move the item's tier, say so in the pull request.
7. Run `python -m pytest`.
8. Write in the pull request that a treasure reseed is needed before the change reaches drops and copies players own. Loot items are named `weaponN`, `armorN`, `apparelN`, `miscN` and `potionN`. Items given by quests, placed in shops or worn by creatures work without one.

Players who own the item get the new properties on login after the next reseed, with a message listing what changed. Misc items, potions and scrolls don't update.

## 4. Change text in a conversation

For a wrong word, a wrong place name, a price that doesn't match.

1. Find the line: `python tools/lookup.py text "<words from the line>"`. It prints the file and the line, such as `src/dlg/allendry.dlg.json E10`.
2. See it in context: `python tools/lookup.py dlg allendry --start E10 --depth 1`. Check the conditions and actions around it, so the new text still fits every path that reaches it.
3. Find it in the file: `grep -n "<a few words>" src/dlg/allendry.dlg.json`.
4. Change only the text inside `"0": "..."`. Keep markup such as `<StartCheck>[Persuade]</Start>`, tokens such as `<CUSTOM4501>`, and engine tokens such as `<FirstName>` working.
5. If the field also has an `id`, and you changed what the line means, delete the `"id": ...,` line. Otherwise players in other languages see the old line. ([data-format.md](data-format.md#text-players-see))
6. Lines shown as `[tlk N]` have no English text in the repo. To replace one, add `"0": "your text"` inside `value` and remove the `id`.
7. Keep the voice: casual and plain, the way the NPC already speaks.
8. Run `python -m pytest tests/test_data.py`.

## 5. Add a line or a choice to a conversation

Follow "Adding or editing a conversation" in [dialogue.md](systems/dialogue.md#adding-or-editing-a-conversation). In short:

1. Print the conversation first: `python tools/lookup.py dlg <name>`. Decide which line the new one hangs under.
2. Copy an existing line of the same kind (NPC or player) and add the copy at the **end** of `EntryList` or `ReplyList`. Its position is its number. Set `__struct_id` to that number, as the other entries do.
3. Add a link to it from the parent: a new entry in the parent's `RepliesList` (under an NPC line) or `EntriesList` (under a player line). The link's `Index` is the new line's number. Order matters: under an NPC line players see links in order, under a player line the first link that passes wins.
4. Set the condition (`Active` and `ConditionParams`) on the link, and the action (`Script` and `ActionParams`) on the line.
5. Print it again and check the tree reads right.
6. Run `python -m pytest tests/test_data.py tests/test_quests.py`. It catches bad links, missing scripts and quest hooks without matching NPC variables.

The general-purpose condition and action scripts, with their parameter names, are listed in [dialogue.md](systems/dialogue.md#general-scripts-with-parameters).

## 6. Fix a misspelled variable or script name in the data

For data that names something that doesn't exist. [known-bugs.md](known-bugs.md) and `tests/baselines` list many.

1. Confirm it: `python tools/lookup.py var <wrong name>` should say no script reads it, and `python tools/lookup.py var <right name>` should show the reader. For scripts, `python tools/lookup.py script <wrong name>` says it doesn't exist.
2. Check that fixing it is wanted. A typo that has been live for years has made the game work a certain way, and fixing it changes play. [known-bugs.md](known-bugs.md) marks the ones already decided. Ask about the rest.
3. Find each place: `grep -n '"value": "<wrong name>"' src/*/*.json`.
4. Change the name. Keep the variable's `Type` and value.
5. Run `python -m pytest`. The baseline test now fails because a known problem went away. Run `python -m pytest --update-baselines` and check that `git diff tests/baselines` only removes lines.
6. Remove the entry from [known-bugs.md](known-bugs.md) and the system doc's known problems, if it's there.

## 7. Set a variable on an area, creature or placeable

1. Check the exact name and type the script reads: `python tools/lookup.py var <name>`, then read the script line it shows. The system docs have tables of every variable each system reads.
2. Pick the right file:

   | Object | Where the variable goes |
   |---|---|
   | Area | The area's `src/git/<area>.git.json`, top-level `VarTable`. Not the `.are` file |
   | Ordinary creature | The blueprint `src/utc/<resref>.utc.json`. `area_init` replaces placed copies |
   | Immortal creature, henchman, or anything with `skip` | The placed copy in the area's `.git` file |
   | `treas_` or `plx_` placeable | The blueprint in `src/utp/` |
   | Other placeable, door, trigger | The placed copy in the area's `.git` file |

3. Use `python tools/lookup.py area <area> --all` to find a placed copy's number in its list.
4. Copy a `VarTable` entry from another object, then set `Name`, `Type` (1 int, 2 float, 3 string) and the matching `Value` type (`int`, `float`, `cexostring`). If the object has no `VarTable`, add the whole field in its alphabetical place. ([data-format.md](data-format.md#local-variables))
5. Run `python tools/lookup.py var <name>` again to see it listed, then `python -m pytest`.

## 8. Change a quest's reward or step

Read [quests.md](systems/quests.md) first.

1. See everything about the quest: `python tools/lookup.py quest <tag>`. It lists the journal stages and each object with the slots that move it.
2. Rewards are slot variables on the object that gives that step: `questN_reward_xp_tier` (1 to 4), `questN_reward_xp_level`, `questN_reward_gold`, `questN_reward_item`. Change them as in [recipe 7](#7-set-a-variable-on-an-area-creature-or-placeable).
3. Journal text is in `src/jrl/module.jrl.json`. Change text freely, as in [recipe 4](#4-change-text-in-a-conversation). Never change a `Tag` or an `ID`, since players' saved progress uses them.
4. Adding a stage in the middle means renumbering, which breaks saved progress. Ask first. Adding one at the end is safer.
5. Run `python -m pytest`. The `journal` and `quest_steps` golden tests fail when quests change. Update them with `--update-golden` and read the diff.
6. If you can, run `python tests/engine/run.py --no-pack test_quest` after packing once, or let CI run the engine tests.

## 9. Change what a shop sells

Read [merchants-and-items.md](systems/merchants-and-items.md).

1. Find the merchant's store tag. The NPC has a variable `merchant`: `python tools/lookup.py res <npc name> --placed`, then look at its variables with `python tools/lookup.py area <area> --all`.
2. The tag is also the name of the script that stocks the store: `src/nss/mer_<name>.nss`. Fixed stock is in the store blueprint `src/utm/merchantN.utm.json`.
3. Change the script with the helpers listed in the doc (`CopyChest`, `SelectLootItemFixedTier` and so on). A misspelled chest name gives no error, just no stock. Check chest names against the ones other merchants use.
4. Run `python -m pytest`. The `store_stock` and `merchant_scripts` golden tests show the change. Update them and read the diff.

## 10. Change spawns, traps or locks in an area

Read [areas-and-spawns.md](systems/areas-and-spawns.md). Most of this is area variables.

1. Look at the area: `python tools/lookup.py area <area>`.
2. The variables are in the "Area variables" tables of the doc: `randomN` and `randomN_spawns` for spawns, `trapped` for traps, `unlocked` for locks, `cr` for difficulty.
3. Change them as in [recipe 7](#7-set-a-variable-on-an-area-creature-or-placeable).
4. A change to `trapped`, or to the tiles of a trapped area, needs a seed for ground trap positions. Say so in the pull request.
5. For trap or lock odds across every area, the numbers are in `inc_trap.nss` and `inc_lock.nss`. That's [recipe 1](#1-change-a-balance-number-in-a-script). Read the known problems first: `less_traps` doesn't work for ground traps today.
6. Run `python -m pytest`. `area_settings` is a golden test.

## 11. Make a server setting configurable

For "allow X to be customized" (#850, #851): server owners who run their own copy want to change something without editing scripts.

The pattern already used for secrets is a row in `env.2da`, which each server keeps outside git. A template is in [templates/env.2da](../templates/env.2da), and `inc_webhook.nss` reads rows with `Get2DAString("env", "Value", ENV_DISCORD_KEY_ROW)`.

1. Find every place the value is written today: `grep -rn "<the value>" src/nss`. For the Discord link that's `DISCORD_LINK` in `0i_win_layouts.nss` and a string in `on_client_ent.nss`.
2. Add a row at the end of `templates/env.2da`, with the next free number, a label and a placeholder. Never renumber rows.
3. Add a constant for the row number next to the others (`ENV_..._ROW` in `inc_webhook.nss`), and one function that returns the setting, falling back to today's value when the row is empty:

   ```c
   const int ENV_DISCORD_LINK_ROW = 6;

   string GetDiscordLink()
   {
       string sLink = Get2DAString("env", "Value", ENV_DISCORD_LINK_ROW);
       if (sLink == "" || GetStringLeft(sLink, 1) == "<") return "https://discord.gg/qKqRUDZ";
       return sLink;
   }
   ```

   The second check treats the template's `<PLACEHOLDER>` as empty.
4. Replace each hard-coded use with the function.
5. The live server's `env.2da` doesn't have the new row, so the fallback keeps it working unchanged. Say so in the pull request.
6. Add the row to the table in [building-and-deploying.md](building-and-deploying.md#settings-files) or the system doc.
7. Run `python -m pytest`.

Settings that aren't secret and are the same for every copy of the server can go in `config/common.env` instead, but only NWNX and server options are read from there today.

## 12. Add a data check

For "add a test that catches X" when X can be seen in the files. [Walkthrough: includes with capitals](walkthroughs/596-include-case.md) does this end to end.

1. Pick the file. Checks on scripts go in `tests/test_scripts.py`, on any JSON file in `tests/checks.py` (run once per file by `tests/tfn.py`), on quests in `tests/test_quests.py`.
2. Copy a nearby test. The helpers are in `tests/tfn.py`: `tfn.files("nss")`, `tfn.script(path)` (a script without its comments), `tfn.load(path)`, `tfn.val(obj, "Field")`, `tfn.variables(obj)`.
3. If the problem already exists in some files and fixing them is a separate job, use the `baseline` fixture like the tests around it do. The current list is written to `tests/baselines/<name>.json` with `--update-baselines`.
4. Prove it works: break one file on purpose, see the test fail, then undo it.
5. Run the whole suite: `python -m pytest`.
6. Add a line for it to the table in [testing.md](testing.md#data-tests).

## 13. Add an engine test

For checking behaviour that only shows when scripts run: XP paid, gold taken, quest stages set. Follow "Writing a suite" in [testing.md](testing.md#writing-a-suite).

1. Add `tests/engine/nss/test_<topic>.nss`, copying an existing suite.
2. Make a fake player with `MakePC()`, do the thing, check with `CheckInt` or the other checks in `tests/engine/nss/inc_test.nss`, and end with `EndSuite()`.
3. For a bug you're not fixing yet, use `KnownBug` with the right answer.
4. Run `python tests/engine/run.py test_<topic>` if you have Docker. Otherwise push and read the `engine` CI job and its `server-log` artifact.

## 14. Fix a bug in a system that has tests

Quests, loot, XP, gold, saving and spawns have tests. For those:

1. Write the check first, as in recipe 12 or 13. It should fail because of the bug.
2. If the bug is in [known-bugs.md](known-bugs.md) and an engine test has a `KnownBug` for it, change that `KnownBug` to `Check` once fixed.
3. Fix the code.
4. Run the tests. The new check passes and nothing else changed.
5. Remove the bug from [known-bugs.md](known-bugs.md) and the system doc.
6. If players will notice the fix, say what they'll notice in the pull request.

---

## Recipes in the system docs

| Task | Where |
|---|---|
| Add an area | [areas-and-spawns.md](systems/areas-and-spawns.md#how-to-add-an-area) |
| Add a spawn group | [areas-and-spawns.md](systems/areas-and-spawns.md#how-to-add-a-spawn) |
| Add a boss | [areas-and-spawns.md](systems/areas-and-spawns.md#how-to-add-a-boss) |
| Change one creature's behaviour settings | [creature-ai.md](systems/creature-ai.md#changing-one-creature) (ask first) |
| Add a henchman | [henchmen-and-followers.md](systems/henchmen-and-followers.md#how-to-add-a-henchman) |
| Add a merchant | [merchants-and-items.md](systems/merchants-and-items.md#add-a-merchant) |
| Add an item | [merchants-and-items.md](systems/merchants-and-items.md#add-an-item) |
| Add a loot source | [loot.md](systems/loot.md#add-a-loot-source) |
| Add a window | [ui.md](systems/ui.md#adding-a-window) |
| Add a saved key | [persistence.md](persistence.md#adding-a-key) |
| Migrate a saved key | [persistence.md](persistence.md#migrating-a-key) (ask first) |
| Seed the databases | [building-and-deploying.md](building-and-deploying.md#seeded-databases) |
| Bring in code from elsewhere | [vendored-code.md](vendored-code.md#bringing-in-more) |
