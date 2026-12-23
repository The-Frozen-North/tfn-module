# Refactor plan

Make the module easy to change safely, for people and for AI sessions, without players noticing. Quests come first because they're the most scattered: one quest can live in the journal, on creatures, items, placeables and area instances, and in numbered dialogue hooks.

## Decisions

- Saved data stays as it is: quest tags, stage numbers, journal tags and keys.
- No gameplay changes before phase 4. AI and combat stay unchanged throughout.
- Quest files are YAML.
- Bounties keep the 6 hour reset.
- Low Intelligence dialogue goes away.
- `false` and `_false` hide lines on purpose. They become one real script, `dlg_hide`.
- `heartbeatr_script` on core and dock is a typo and gets fixed.
- `creature_density_mod` and other variables nobody reads get removed.
- The Jasperre AI stays for named henchmen.
- Tools are Python and work on Windows first.
- CI may run a Docker server for as long as it needs.
- The wiki moves into `docs/`.

## Quest files

One file per quest in `quests/`. It lists each place a stage is given, because the same stage can have different conditions and rewards depending on who gives it (12 of the 265 stages do).

```yaml
tag: q_example
name: An example quest
stages:
  1: { journal: "Someone asked me for help." }
  10: { journal: "I found what they wanted." }
  26: { journal: "It's done.", end: true }
steps:
  - on: example_giver      # blueprint, or area:tag for one placed copy
    slot: 1
    stage: 1
  - on: example_giver
    slot: 2
    stage: 26
    requires: [q_example@10]
    reward: { gold: 100, xp: { tier: 2, level: 6 } }
```

- Stage numbers are written out. Several quests have gaps, and those numbers are in player saves.
- Rewards belong to a step. `q_tomes` stage 1 pays six different items, `q_charwood` stage 3 pays three, and `q_hotenow_pass` stage 2 has two XP levels. One reward per stage would lose that.
- `quest_kill`, `quest_item` and the custom scripts need a place in the file too.
- A generator writes the journal and variables from these files. The first version has to produce no changes at all.

Dialogue moves from numbered hooks to two scripts with parameters: `q_is` (quest, stage, and at, past or next) for conditions and `q_set` (quest, stage) for actions.

Try it on `q_tomes`, `q_golems` and `b_goblin` before converting the rest. The first two cover most of the odd cases.

## Phases

### 0. Orientation

`CLAUDE.md`, `PROGRESS.md` and the docs. Done when a new session can find where any quest advances using only the docs.

### 1. Safety net

Data tests, golden snapshots, engine tests and CI, following the [test plan](test-plan.md). Then fix what they found, starting with the entries in [known-bugs.md](../known-bugs.md) that need no design decision.

Done when CI is green, fails on a deliberately broken file of each kind, and `test_party_loot` and `test_spawns` exist.

### 2. Readable everything

One Python tool, `tools/tfn`, with read-only commands first:

- `tfn dlg show <name>` prints a conversation with the game's text filled in and each hook's quest and stage
- `tfn vars <resource> [tag]` prints variables without opening a 17 MB file
- `tfn quest explain <tag>` prints one quest from start to finish

Then `quest extract` and `quest generate`. Done when generating on a clean checkout changes nothing.

### 3. More engine tests

The rest of the test plan's list, so everything phases 4 and 5 touch is covered.

### 4. New quest system

Convert the three pilot quests, play them on the dev server with an existing character, then convert the rest. Delete the 40 numbered scripts at the end.

Done when nothing uses a numbered script, tests are green, and three quests and one bounty play through with an existing character.

### 5. Cleanup

- Low Intelligence dialogue and original campaign leftovers
- One data-driven shop script, with the stock snapshot proving nothing changed
- Copy-pasted teleport, vat and skill check scripts folded together
- `area_init` and `area_refresh` split into named functions
- Unused NWNX includes and variables removed
- One set of build scripts in place of three

### 6. New content

New quests start as a YAML file and get checked before they reach the server.

## Before each deploy

1. Data tests and engine tests pass.
2. Back up the live databases and the character vault.
3. Play the changed part on the dev server with an old character and a new one.
4. Keep the previous `.mod` so you can roll back.

## Open questions

- Where is the live database, and how is it backed up?
- What is Moonglow, and does it change how files get edited?
- Which player complaints should get a test first?
- What does the game do when a dialogue condition script is missing? There are 1,616 such references, and fake players can't start conversations, so this needs a quick look on the dev server.
