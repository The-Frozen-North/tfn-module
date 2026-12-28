# Pitfalls checklist

Go through this before you commit. Each line is a mistake that has happened here or that the code makes easy. The link has the details.

## Verification

- [ ] Every function, constant, script, resref and variable name in your change was looked up this session, and found.
- [ ] You read your whole diff line by line.
- [ ] `python -m pytest` ends with `passed` and no failures.
- [ ] `python tests/engine/run.py --boot` passed on a fresh pack, or CI's engine job did.
- [ ] A suite checks the behaviour you changed, and you saw it fail without the change.
- [ ] Anything only the game client shows was checked in game, or the pull request says it wasn't and stays a draft.
- [ ] The pull request has a **Verification** section listing only checks you ran. ([verification.md](verification.md))

## Every change

- [ ] `python -m pytest` passes, and any golden or baseline diff contains only what you meant. ([testing.md](testing.md))
- [ ] You changed only what the task needs. No reformatting, renaming or tidying on the side.
- [ ] No saved name changed: quest tags, stage numbers, journal tags, item resrefs, `SQLocalsPlayer` keys. ([persistence.md](persistence.md))
- [ ] No `.env`, `env.2da`, server config, `.mod`, `.ncs` or `.sqlite3` file is staged. Check `git status`.
- [ ] Nothing in the branch, commits or pull request explains how to exploit the game.
- [ ] You're on a branch, not `master`, unless the maintainer asked otherwise.

## Names

- [ ] Every new script, blueprint and conversation name is 16 characters or fewer, lower case, letters, digits and `_`. ([conventions.md](conventions.md#hard-limits))
- [ ] A new script name isn't already a base game script, unless you mean to replace it. Check `nwn-base-scripts/` and `python tools/lookup.py script <name>`.
- [ ] Every variable name you use is spelled exactly as the script reads it. `python tools/lookup.py var <name>` must show both a setter and a reader. A typo does nothing and reports nothing.
- [ ] Variable types match: a number stored as a string reads as 0. ([data-format.md](data-format.md#local-variables))

## Scripts

- [ ] If you changed an include, every script still compiles. The pytest run covers it, and `python tools/lookup.py includes <name>` shows how many scripts it reaches.
- [ ] No `void main` left uncommented in an include. ([conventions.md](conventions.md#includes))
- [ ] `a & b > 0` is written `(a & b) > 0`. ([conventions.md](conventions.md#-binds-looser-than--and-))
- [ ] Values used inside `DelayCommand` were worked out before the delay, and objects are checked inside the delayed call. ([conventions.md](conventions.md#delaycommand-runs-later-with-old-locals))
- [ ] Damage done for a player is created inside `AssignCommand(oPC, ...)`, or the player gets no kill credit. ([conventions.md](conventions.md#whoever-creates-the-effect-gets-the-kill))
- [ ] Per-player state is saved with `SQLocalsPlayer_*` or keyed by player, not stored as a plain local on a shared NPC or on the PC. ([conventions.md](conventions.md))
- [ ] Long loops won't hit the instruction limit. ([conventions.md](conventions.md#instruction-limit))
- [ ] If you edited a vendored script (`nw_`, `x0_`, `x2_`, `70_`, `j_`, `nwnx_` and others), you know it replaces the base game version for everything that uses it. ([vendored-code.md](vendored-code.md))
- [ ] If you changed the spell hook in `70_spellhook`, you changed the copy in `x2_inc_spellhook` too. ([spells-and-combat.md](systems/spells-and-combat.md))

## Data files

- [ ] JSON edits keep the file's format: two spaces, sorted fields, the same `type` on each field. ([data-format.md](data-format.md#editing-json-safely))
- [ ] You edited the blueprint for creatures and `treas_`/`plx_` placeables, because `area_init` replaces placed copies of those. Immortal creatures, henchmen and things with `skip` keep the placed copy. ([data-format.md](data-format.md#blueprints-and-placed-copies))
- [ ] Area variables went in the `.git` file, not the `.are` file.
- [ ] An area's enter, exit and heartbeat scripts are set with `*_script` variables, since `area_init` overwrites the toolset ones. ([areas-and-spawns.md](systems/areas-and-spawns.md))
- [ ] Numbered variables (`random1`, `random2`, `event1` ...) have no gaps. Loops stop at the first missing number.
- [ ] Text you wrote has no characters outside Windows-1252, such as emoji or curly quotes from another program.
- [ ] If you replaced text that had an `id`, you removed the `id` when the meaning changed. ([data-format.md](data-format.md#text-players-see))
- [ ] New 2DA rows are added at the end, and files new to `override/` were added with `git add -f`. ([building-and-deploying.md](building-and-deploying.md#override-2da-tlk-and-haks))

## Conversations

- [ ] New lines were added at the end of `EntryList` or `ReplyList`. Inserting in the middle breaks every link after it. ([dialogue.md](systems/dialogue.md#adding-or-editing-a-conversation))
- [ ] Condition scripts don't change anything. They run every time the line list is worked out.
- [ ] Every NPC that uses the conversation has the `questN` slots its hooks read. ([dialogue.md](systems/dialogue.md#pitfalls))
- [ ] Parameter keys match what the script reads with `GetScriptParam`. `python tools/lookup.py script <name>` lists them. The tests don't check this.
- [ ] A custom token is set on the way to the line that shows it, and you used the number from `inc_ctoken.nss`.

## Quests

- [ ] Stage numbers didn't change, or every script that sets them by number was changed too. ([quests.md](systems/quests.md#who-calls-it))
- [ ] Reward variables are `questN_reward_xp_tier`, `questN_reward_xp_level`, `questN_reward_gold`, `questN_reward_item`. Look-alikes such as `questN_xp_tier` do nothing.

## Loot and items

- [ ] If you changed a loot item's value or properties, you said in the pull request that a treasure reseed is needed. Until then the change doesn't reach drops or owned copies. ([merchants-and-items.md](systems/merchants-and-items.md#changing-an-item-players-already-have))
- [ ] You didn't reuse an old item resref for a different item. Owned copies would turn into it.

## Things nothing tests

- [ ] For AI, combat, spells, windows, movement and conversation flow, the pull request lists the in-game check the maintainer should do.
