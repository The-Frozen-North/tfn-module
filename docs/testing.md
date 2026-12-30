# Testing

There are two kinds of test. The data tests read the files in `src/` and take about a minute. The engine tests start a real server in Docker and run NWScript on it.

## Setup

You need Python 3.10 or newer, and Docker Desktop for the engine tests.

```powershell
pip install -r tests/requirements.txt
```

```powershell
copy .env.sample .env
```

Set `NWN_ROOT` in `.env` to your NWN:EE folder. Only `tests/base_game.py` uses it, to list what the base game contains. That list is saved in `tests/base_resources.json`, so you only need the game when the list has to be rebuilt after a game update.

## Data tests

```powershell
python -m pytest
```

| File | Checks |
|---|---|
| `test_data.py` | Every file in `src/`: names, types, and that each script, conversation, creature and item it mentions exists |
| `test_scripts.py` | Variables nobody reads, items and scripts that code asks for but nobody made |
| `test_quests.py` | Stages a player can't reach, dialogue hooks pointing at empty quest slots |
| `test_persistence.py` | Every name we save data under is unchanged and listed in [persistence.md](persistence.md) |
| `test_golden.py` | Snapshots of quest steps, rewards, shop stock, area settings and balance numbers |
| `test_compile.py` | Every script compiles |
| `test_descriptions.py` | Every description we change is translated, with the same numbers as the English |

Two folders hold expected results:

- `tests/baselines` is the list of problems that were there before the tests. New ones fail. Fixed ones fail as well, until you take them off the list with `--update-baselines`.
- `tests/golden` is what the game data says today. If you meant to change it, run `--update-golden` and read the diff before you commit. That diff is the easiest place to review a balance change.

To run part of it: `python -m pytest -k goblin`.

## Engine tests

```powershell
python tests/engine/run.py
```

The first run builds a Docker image and packs the module, which takes a few minutes. After that, `--no-pack` skips packing. Only use it when nothing in `src/` changed, or you'll be testing the old module.

The runner packs a copy of the module into `.build/test`, loads the seeded databases, compiles the suites in `tests/engine/nss` and starts the server. The container has no network and no open ports, and it doesn't get `env.2da`, so it can't reach the live server or Discord. It's removed when the run ends. The server log stays in `.build/test/server.log`. The test server sets `TFN_SKIP_PRETTIFY=1` and `TFN_FAST_READY=1`, so it skips the cosmetic prettify placeables and opens without waiting for the first heartbeat.

| Suite | Checks |
|---|---|
| `test_blueprints` | Every creature, item and placeable can be created |
| `test_death` | XP and gold lost, death counts, and what respawning puts back |
| `test_gold` | Charisma prices and rounding |
| `test_kill` | A real kill pays XP and moves a quest |
| `test_loot` | Tier odds, gold ranges, and that each kind of loot drops |
| `test_module` | Every area loads, shops have stock, every quest is restored at login |
| `test_persist` | Saved values come back unchanged and aren't shared between players |
| `test_player` | The fake player behaves like a real one |
| `test_quest` | Stages, prerequisites, bluffing, rewards, bounty resets, area credit |
| `test_tlk` | Changed descriptions exist in every language, and unchanged ones keep the game's text |
| `test_xp` | Quest XP, kill XP, leftovers, Wisdom, rested XP |

### Fake players

The suites use [NWNX TestPlayer](https://github.com/nwnxee/unified/pull/1923), a plugin that makes the server treat a creature as a logged-in player. It isn't merged into NWNX yet, so `tests/engine/Dockerfile` builds it from a fixed commit. `old-nwnx.sed` adapts it to the NWNX version our server uses.

Fake players can hold gold, XP, items, journal entries and saved variables. They can't talk to NPCs, click windows, walk through area transitions or be DMs, and nothing about them is written to a character file. Those still need a person on the dev server.

Never turn the plugin on for the live server.

### Writing a suite

Add `tests/engine/nss/test_something.nss`. The runner finds it by name.

```c
#include "inc_test"
#include "inc_gold"

void main()
{
    object oPC = MakePC();
    CheckInt(CharismaModifiedGold(oPC, 200), 200, "10 Charisma changes nothing");
    RemovePC(oPC);
    EndSuite();
}
```

- Finish with `EndSuite()`. Otherwise the runner reports that the suite never finished.
- For something we know is wrong, use `KnownBug` with the behaviour you want. It tells you when the bug gets fixed.
- Split long loops with `DelayCommand`. A script that runs too many instructions is stopped by the game, and `test_loot` and `test_blueprints` both hit that.
- The game credits a kill to whoever created the damage effect, so create it inside an `AssignCommand` to the player.
- `MakePC` gives each player a new CD key, so tests don't see each other's saved data.

## CI

[build.yml](../.github/workflows/build.yml) runs the data tests and the engine tests on every push to master and every pull request. The server log is attached to each engine run.
