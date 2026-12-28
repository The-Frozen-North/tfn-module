# The Frozen North: guide for AI sessions

A Neverwinter Nights: Enhanced Edition persistent world. The server is live with players, and their characters and saved data have to keep working after every change.

Read [PROGRESS.md](PROGRESS.md) first, and update it before you stop.

## How to do a task

1. Read the issue and its comments, and say in one sentence what changes for players.
2. Check [docs/workflow.md](docs/workflow.md#2-what-kind-of-task-is-it) for whether to go ahead or ask first.
3. Check it isn't already fixed: read the code as it is now, and `git log` the files.
4. Find things with `python tools/lookup.py` ([docs/finding-things.md](docs/finding-things.md)), not by opening big files.
5. Follow the matching recipe in [docs/recipes.md](docs/recipes.md), and read the system doc it links to.
6. Verify it as [docs/verification.md](docs/verification.md) says: pytest, then the real server (`--boot` and a suite that checks the behaviour), then in game if a script can't see it.
7. Go through [docs/pitfalls.md](docs/pitfalls.md), and open a draft pull request from a branch with a **Verification** section.

**Nothing is done until it's verified.** Assume you've made a mistake. Look up every name before you use it, see each check fail before it passes, and only report what you ran and read this session. A check you couldn't run means the work isn't finished: say so and keep the pull request a draft.

[docs/walkthroughs](docs/walkthroughs/README.md) has three real issues done this way. Words you don't know are in [docs/glossary.md](docs/glossary.md). On Linux and macOS, type `python3` for `python`.

```
python tools/lookup.py text "words players see"   # which file has this text
python tools/lookup.py dlg <conversation>         # a conversation as a readable tree
python tools/lookup.py var <name>                 # who sets and who reads a local variable
python tools/lookup.py script <name>              # does it exist, and who runs it
python tools/lookup.py func <Name>                # where a function or constant is defined and used
python tools/lookup.py quest <tag>                # a quest's stages and who moves it
```

## Rules that protect players

- Saved names are frozen: quest tags, stage numbers, journal tags and every key in [docs/persistence.md](docs/persistence.md). Renaming one silently loses player data, so a rename needs a migration.
- Don't change gameplay as a side effect of a refactor. If a test in `tests/golden` changes, say what changed and why.
- Leave AI and combat behaviour alone. It has no tests, on purpose, so nothing will catch a mistake there.
- Never commit `.env`, `env.2da`, server configs, `.mod` or `.ncs` files.
- Don't push to `master` unless the maintainer asks. The live server is built from it. Work on a branch and open a draft pull request.
- This repo is public. If you find something a player could abuse, tell the maintainer directly. Keep it out of docs, tests, commit messages, issues and pull requests until it's fixed on the live server.
- Back up the live databases before deploying anything that touches saved data.

## Before you edit

- Big files: `src/git` is 362 MB and one file is 17 MB. `src/dlg` files run to thousands of lines. Search them or load them with Python. Don't open them whole.
- Most dialogue text isn't in the repo. A node with only an `id` points into the game's own `dialog.tlk`.
- More than half of `src/nss` came from somewhere else (`nw_`, `x0_`, `x2_`, `x3_`, `70_`, `nwnx_`, `j_`, `util_` and others). Check [docs/vendored-code.md](docs/vendored-code.md) before editing one.
- Systems are driven by local variables that shared scripts read by name. A typo does nothing and reports nothing. Search `src/nss` for the exact name before you use it.
- `area_init` deletes most placed creatures at start-up and `area_refresh` makes them again from the blueprint. Variables you put on one placed copy can be lost. See [areas and spawns](docs/systems/areas-and-spawns.md).
- Script, blueprint and dialogue names are 16 characters at most, lower case.
- Edit `.json` files with small text changes that keep the existing formatting, so the diff stays readable. See [docs/data-format.md](docs/data-format.md).

## Check your work

```
python -m pytest                              # data, golden and compile checks, about a minute
python tests/engine/run.py                    # packs the module and tests it on a real server in Docker
python tests/engine/run.py --no-pack test_xp  # one suite, when only the test changed
python tests/engine/run.py --boot             # start the server, load the module, fail on new script errors
python tests/engine/run.py --plain-image ...  # when the test image can't be built: skips suites with fake players
```

Run pytest after any change. After any change to a script or game data, also boot the server with `--boot`, and run or write a suite that checks the behaviour. Every engine run fails on a script error in the server log that [tests/engine/known_script_errors.txt](tests/engine/known_script_errors.txt) doesn't list. Setup is in [docs/testing.md](docs/testing.md), and what counts as verified is in [docs/verification.md](docs/verification.md).

- Every bug fix gets a check that fails without it.
- `tests/baselines` lists problems we already know about. When you fix one, run `python -m pytest --update-baselines` and check that the list only got shorter.
- A `KnownBug` check in `tests/engine/nss` fails once someone fixes the bug. Change it to `Check` then.

## Where things are

| Topic | Doc |
|---|---|
| Working an issue from start to pull request | [docs/workflow.md](docs/workflow.md) |
| What counts as verified, and the proof to give | [docs/verification.md](docs/verification.md) |
| Step-by-step recipes for common changes | [docs/recipes.md](docs/recipes.md) |
| Checklist before you commit | [docs/pitfalls.md](docs/pitfalls.md) |
| Searching without opening huge files | [docs/finding-things.md](docs/finding-things.md) |
| Game and module terms | [docs/glossary.md](docs/glossary.md) |
| Worked examples | [docs/walkthroughs](docs/walkthroughs/README.md) |
| Every folder, every `inc_` file | [docs/repo-map.md](docs/repo-map.md) |
| Names, prefixes, NWScript traps | [docs/conventions.md](docs/conventions.md) |
| Packing, dev server, seeding, CI | [docs/building-and-deploying.md](docs/building-and-deploying.md) |
| JSON format of game files | [docs/data-format.md](docs/data-format.md) |
| Everything we save | [docs/persistence.md](docs/persistence.md) |
| Code from elsewhere | [docs/vendored-code.md](docs/vendored-code.md) |
| Quests and bounties | [docs/systems/quests.md](docs/systems/quests.md) |
| Conversations | [docs/systems/dialogue.md](docs/systems/dialogue.md) |
| Loot and treasure | [docs/systems/loot.md](docs/systems/loot.md) |
| XP, rested XP, gold | [docs/systems/xp-and-gold.md](docs/systems/xp-and-gold.md) |
| Shops and items | [docs/systems/merchants-and-items.md](docs/systems/merchants-and-items.md) |
| What happens when the server starts | [docs/systems/module-startup.md](docs/systems/module-startup.md) |
| Areas, spawns, events | [docs/systems/areas-and-spawns.md](docs/systems/areas-and-spawns.md) |
| Treasure maps, random adventurers | [docs/systems/treasure-maps-and-adventurers.md](docs/systems/treasure-maps-and-adventurers.md) |
| Henchmen, followers, pets | [docs/systems/henchmen-and-followers.md](docs/systems/henchmen-and-followers.md) |
| Login, death, rest, logout | [docs/systems/player-lifecycle.md](docs/systems/player-lifecycle.md) |
| Player houses | [docs/systems/housing.md](docs/systems/housing.md) |
| Creature AI | [docs/systems/creature-ai.md](docs/systems/creature-ai.md) |
| Spells, feats, combat | [docs/systems/spells-and-combat.md](docs/systems/spells-and-combat.md) |
| Windows, chat commands, webhooks | [docs/systems/ui.md](docs/systems/ui.md) |
| Bugs we know about | [docs/known-bugs.md](docs/known-bugs.md) |
| Plans | [refactor](docs/plans/refactor-plan.md), [tests](docs/plans/test-plan.md) |

## Style

- Match the file you're in. New code: small functions that take plain values, with the reading and writing of objects and databases kept in a thin outer function. Those are the ones we can test.
- Per-player state goes through `SQLocalsPlayer_*`. A local variable on a PC is gone after they log out.
- Stay close to vanilla NWN: level cap 12, no haks, tough fights, rarity in place of nerfs.
- Text players read is casual and plain.
