# Dev server cheats and client tests

Push a script to a running dev server in seconds, teleport, spawn things, and drive the real game to check that your change works. None of it is in the module, so the live server never has it.

You need Docker, a built module, and Python. The client tests also need Windows and a checkout of [cx](https://github.com/b5635/cx).

## Set up once

Put these in `.env`, which git ignores:

```
TFN_DEVKIT_CDKEYS=<your public CD key>
NWNCX=E:\cx
```

Your public CD key is the name of your folder in the dev server's `servervault`. Put commas between keys if there are several. Never commit a real key: this repo is public.

Then follow `docs/windows-dev.md` in the cx checkout once, to build cx and install it in the game.

## The loop

```
python dev/kit.py start --ai
python E:/cx/tools/win/game.py start --connect 127.0.0.1:5134
python E:/cx/tools/win/game.py login
```

Leave out `--ai` if you don't need Role Weaver. Now change a script in `src/nss`, and repeat:

```
python dev/kit.py push
python dev/kit.py do tp core
python E:/cx/tools/win/game.py shot
```

`push` compiles every script that changed since the module was built, and the scripts that include them. It takes a few seconds and needs no restart. Blueprints, areas and dialogue do need a new build.

If a change seems to do nothing, run `push` first. The server may still have the script from the last build.

## kit.py

| Command | What it does |
|---|---|
| `start [--ai]` | Starts the dev server with the cheats, and Role Weaver with `--ai` |
| `push [script ...]` | Puts changed scripts, or the ones you name, on the running server |
| `do <command>` | Runs a cheat as your character |
| `run -e "Out(GetName(oPC));"` | Runs a line of NWScript. `oPC` is you, and `Out()` takes a string and prints it |
| `run file.nss` | The same for a file |
| `log [text]` | The server log, or the lines with that text. `-n` sets how many |
| `stop` | Stops the dev server |

A failure prints `ERROR` or the compiler's message, and exits with 1.

## Cheats

Use them as `python dev/kit.py do <command>`, or in the game's chat as `/dev <command>`. `do help` prints the full list.

| To | Commands |
|---|---|
| Look around | `state` (JSON), `who`, `areas`, `near [metres]`, `windows` |
| Get somewhere | `tp <area>`, `goto <tag>`, `bring <tag>`, `speed 3`, `reveal` |
| Stay alive | `god`, `god off`, `invis`, `heal`, `rest` |
| Get stronger | `level 5`, `xp 1000`, `gold 5000`, `item <resref> [count]` |
| Fight | `spawn <resref> [hostile]`, `kill <tag>`, `killall` |
| Henchmen and quests | `hire tomi`, `dismiss`, `quest <tag> [stage]`, `talk <tag>` |
| Saved and local values | `option <name> [value or clear]`, `int <name>`, `modint <name>` |
| The rest | `script <name>`, `hour 12`, `closewindows`, `save` |

These change your dev character for real. Use one you don't mind losing.

## Who can use them

Only a player whose public CD key is in `TFN_DEVKIT_CDKEYS`. Every cheat checks the key before it does anything, and with an empty list the kit doesn't start. `do` and `run` act as the first allowed player who is online, so they answer `ERROR locked` until you log in.

The scripts are in `dev/nss`, outside `src`, so the build never packs them. Only `docker-compose-devkit.yml` loads them, and they also stay off unless the server's name has `DEV` in it. `tests/test_devkit.py` checks all of this.

To add a cheat, add an `if (sCmd == "...")` to `DevkitCommand` in `dev/nss/devkit_inc.nss` and a line to its help text, then restart with `kit.py start`.

## Client tests

A client test plays the real game and checks what happens. This one hires a henchman and answers the AI offer with both buttons:

```
python dev/kit.py start --ai
python dev/kit.py push
python dev/client_tests/hench_ai_offer.py
```

It starts the game and logs in if that isn't done yet. Each check prints `ok` or `FAIL`, and a failure saves a screenshot and prints where it is.

To write one, copy `hench_ai_offer.py`. `client.py` gives you:

- `enter_world()` starts the game and logs in.
- `dev("tp core")` runs a cheat and returns its answer.
- `game.ask("near goblin")` runs a `game.py` command and returns the JSON.
- `game.click(window, element)` clicks a NUI button with the mouse.
- `soon(question)` waits up to 8 seconds for something to become true.
- `check("what should be true", result)` prints the result and stops on a failure.

Put saved options back in a `finally`, so the next run starts the same way.

## When it doesn't work

| What you see | What to do |
|---|---|
| `ERROR locked` | Log in, and check that your key is in `.env`. Then `kit.py start` again |
| `The server didn't answer` | `kit.py log` shows what the server is doing. If it isn't running, `kit.py start` |
| `CX isn't in the game` | Build it: `python E:/cx/tools/win/dev.py all`. If you just did, antivirus may have removed it, see `docs/windows-dev.md` in cx |
| A henchman says "They seem to have nothing useful to add" | Role Weaver can't reach the AI server in `config/roleweaver.env`. The window and the buttons still work |
