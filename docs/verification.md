# Verification

Nothing is done until it has been checked, and the check has been seen to pass. This page says what to check, how, and what proof to give.

Assume you made a mistake somewhere. AI sessions invent function names, misremember game rules, misread files and report checks they never ran. People do too. The point of these steps is to catch that before players do.

## The rules

1. **Unverified is not done.** If a check couldn't run, the work isn't finished. Say which check is missing and leave the pull request as a draft.
2. **Only claim what you saw this session.** Every claim in a pull request or report comes from a command you ran or a line you read, and you can say which. "Should work", "probably" and "I believe" mean it wasn't checked.
3. **Never trust memory for names or numbers.** Look up every function, constant, script, resref, tag, variable, 2DA row and strref before you use it. If you can't find it, it doesn't exist.
4. **Docs can be wrong.** These docs were written by people and AI sessions. Where a doc and the code disagree, the code wins. Fix the doc.
5. **A test that never failed proves nothing.** See your check fail without the change (or with the change undone, or with a deliberate break), then pass with it.
6. **Fresh build.** The engine checks run the packed module. After any change in `src/`, pack again (don't pass `--no-pack`).
7. **Read the output.** A run that ends without the words you expected is a failure, even with exit code 0. Read the summary line and any `FAIL` lines.

## Before you change anything

| Check | How |
|---|---|
| The function exists, with these arguments | `python tools/lookup.py func <Name>`. It prints the declaration from `src/nss` or `nwn-base-scripts/nwscript.nss`. Read the argument list and the comment above it |
| The constant exists, with this value | `python tools/lookup.py func <CONSTANT>` |
| The script, blueprint or conversation exists | `python tools/lookup.py script <name>`, `python tools/lookup.py res <name>` |
| The variable is read by that exact name and type | `python tools/lookup.py var <name>`, then read the script line it shows |
| The 2DA row or text line is what you think | `python tools/lookup.py 2da <table> <row>`, `python tools/lookup.py tlk <number>`. Needs the game for tables not in `override/`. Without it, say the value is unchecked |
| The behaviour the issue describes is real | Read the code path from the event to the effect. For a bug, reproduce it with an engine check (level 4 below) before fixing |

## The levels of checking

Run every level that applies, in order. Each one catches mistakes the ones before it can't.

| Level | What | Command | Catches |
|---|---|---|---|
| 1 | Read your own diff | `git diff` | Edits in the wrong place, leftovers, accidental reformatting, typos |
| 2 | Data and compile checks | `python -m pytest` | Bad names, broken links, missing files, scripts that don't compile, changed game data |
| 3 | Boot the real server | `python tests/engine/run.py --boot` | Module doesn't load, start-up script errors, runaway scripts |
| 4 | Behaviour on the real server | `python tests/engine/run.py test_<suite>` | The change doesn't do what it should, or breaks something that ran before |
| 5 | In the game | Dev server and game client, see below | What only shows in the client: visuals, conversation flow, windows, movement, AI |

### Level 1: read the diff

Read every changed line, not a summary of it. Check that:

- Each change is one you meant, in the place you meant.
- Nothing else changed: no reformatting, no line endings flipped, no files you didn't mean to touch (`git status`).
- Names in the diff are spelled exactly as the lookups found them.

### Level 2: pytest

`python -m pytest` must end with `passed` and no `failed`. If a golden or baseline file changed, read that diff too: it is the change to the game, in data form. See [testing.md](testing.md).

### Level 3: boot the server

```
python tests/engine/run.py --boot
```

It packs the module, starts a real server in Docker with the seeded databases, waits for `on_mod_load` to finish, then reads the whole server log. It passes only when:

- the log has `Server: Module loaded`,
- start-up finished (the test hook ran after `on_mod_load`), and
- there's no script error that [known_script_errors.txt](../tests/engine/known_script_errors.txt) doesn't list.

A script error looks like this in the log:

```
Script error: test_zzloop OID: 00000000, Tag: , ERROR: TOO MANY INSTRUCTIONS
Script error: test_zzdiv OID: 00000000, Tag: , ERROR: DIVIDE BY ZERO
```

Every engine run does the same log check, not only `--boot`. The log is kept in `.build/test/server.log`. Search it with `grep -n "Script error\|\[TEST\] FAIL" .build/test/server.log`.

Some mistakes leave no error at all: a missing script run with `ExecuteScript`, or a bad resref given to `CreateObject`, just does nothing. Only a level 4 check that looks at the result catches those.

### Level 4: check the behaviour

Find the suite in `tests/engine/nss` that covers what you changed, or write one ([testing.md](testing.md#writing-a-suite)). Then:

1. Run it before your change and see it pass, or for a bug, see it fail.
2. Make the change.
3. Run it again, packing fresh, and see the result you expected.

If no suite covers it, write a check for it. If it can't be checked by a script on the server, it goes to level 5.

Run a new suite on its own first. A suite that hits a script error stops there, and the ones after it don't run.

Example from [test_spells.nss](../tests/engine/nss/test_spells.nss): it casts Bless Weapon on a longsword and reads the properties the spell put on it. With today's code it passes. With the damage changed to 1d6, the same run printed:

```
FAIL  test_spells: Bless Weapon adds 2d6 damage against undead -- got 7, expected 10
```

which is exactly the change (7 is `IP_CONST_DAMAGEBONUS_1d6`, 10 is `..._2d6`). Seeing that line is what verified the change.

### Level 5: in the game

For what a script can't see: how something looks, sounds or reads, the order of conversation lines, window layout, movement, combat AI, and anything a real player's client does.

1. Build: `win_nasher_install.bat` (Windows) or `linux_nasher_install.sh`.
2. Start the dev server: `win_run_server_dev.bat`. It logs to `.build/logs/`, and `docker logs` on the container shows the same.
3. Start Neverwinter Nights: Enhanced Edition, choose Multiplayer, then Direct Connect to `127.0.0.1:5134`. The DM password is in [docker-compose-dev.yml](../docker-compose-dev.yml).
4. Do the steps from the pull request one by one. Write down what you saw at each step.
5. Read the server log for script errors from that session: `grep -n "Script error" .build/logs/*`.
6. Stop the server: `win_stop_server_dev.bat`.

This needs the game installed and someone, or something, to play it. An AI session that can't start and play the game says so, writes the steps, and leaves the pull request as a draft with "Needs an in-game check". The work isn't done until someone has done them.

## What each place can run

| Where you're working | Levels | Notes |
|---|---|---|
| Windows with Docker Desktop and the game | 1 to 5 | The maintainer's setup |
| Linux or macOS with Docker and network access | 1 to 4 | The first engine run builds the test image (a few minutes) |
| Docker, but the test image can't be built (no network for its build) | 1 to 3, and level 4 for suites without fake players | Add `--plain-image`. It uses the stock server image, skips suites that call `MakePC` and names them as not run. Those still have to pass in CI |
| No Docker, such as some cloud sessions | 1 and 2 here, 3 and 4 in CI | Push to a branch with a pull request. CI runs every engine suite. Wait for it and read the result |
| Anywhere without the game | Not 5 | Write the in-game steps for the maintainer |

Check what you have before you start: `docker info` (Docker running?), `python -m pytest --version`.

## Reading CI

Both CI jobs, `data` and `engine`, must pass on the latest commit.

```
gh api repos/The-Frozen-North/tfn-module/commits/<branch>/check-runs --jq '.check_runs[] | "\(.name) \(.status) \(.conclusion) \(.id)"'
gh api repos/The-Frozen-North/tfn-module/check-runs/<id>/annotations --jq '.[] | .message'
```

The engine job writes each failure, including new script errors, as an annotation, so the second command shows why it failed. The full server log is attached to the run as `server-log`.

Wait for `completed`. `in_progress` is not a pass.

## What to write in the pull request

A section headed **Verification**, with one line per check, in this form:

```
- Verified: python -m pytest: 32,157 passed.
- Verified: run.py --boot: module loaded, start-up finished, no new script errors.
- Verified: run.py test_spells failed before the change ("got 10, expected 7") and passes after.
- Verified: CI data and engine jobs green on 1a2b3c4.
- Not verified: the weapon's glow in game. Needs the in-game check below.
```

Then the in-game steps, if any, numbered, with what the tester should see at each.

Never write "Verified" for something you didn't run in this session. If a check failed and you couldn't fix it, say so plainly, with the output.

## Signs you're about to report something unchecked

Stop and check when you notice yourself:

- writing a function, constant or variable name you haven't looked up this session,
- quoting a number from a doc without having seen it in the code,
- saying a test passed when you didn't read its summary line,
- passing `--no-pack` after editing `src/`,
- describing what the game will show without having seen it,
- feeling sure. Being sure isn't evidence.
