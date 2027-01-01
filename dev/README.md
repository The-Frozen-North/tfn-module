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
| Stay alive, or not | `god`, `god off`, `invis`, `heal`, `rest`, `hurt [hit points]` |
| Get stronger | `level 5`, `xp 1000`, `gold 5000`, `item <resref> [count]` |
| Loot and trade | `chest [item resref]`, `shop [shop blueprint]` |
| Fight | `spawn <resref> [hostile]`, `kill <tag>`, `killall` |
| Henchmen and quests | `hire tomi`, `dismiss`, `quest <tag> [stage]`, `talk <tag>` |
| Saved and local values | `option <name> [value or clear]`, `int <name>`, `modint <name>` |
| The rest | `script <name>`, `hour 12`, `closewindows`, `save` |

These change your dev character for real. Use one you don't mind losing.

## Who can use them

Only a player whose public CD key is in `TFN_DEVKIT_CDKEYS`. Every cheat checks the key before it does anything, and with an empty list the kit doesn't start. `do` and `run` act as the first allowed player who is online, so they answer `ERROR locked` until you log in.

The scripts are in `dev/nss`, outside `src`, so the build never packs them. Only `docker-compose-devkit.yml` loads them, and they also stay off unless the server's name has `DEV` in it. `tests/test_devkit.py` checks all of this.

To add a cheat, add an `if (sCmd == "...")` to `DevkitCommand` in `dev/nss/devkit_inc.nss` and a line to its help text, then restart with `kit.py start`.

## Play the game from the command line

`game.py` in the cx checkout does what a player can do. It works while the game is behind other windows. `python E:/cx/tools/win/game.py --help` lists everything, and cx's `docs/remote-control.md` explains it. The ones you'll need most:

| To | Commands |
|---|---|
| See where you are | `state`, `near`, `health`, `items`, `log` |
| Read what's on screen | `screen [text]`, `widgets` for server windows, `dialog`, `shot` for a picture |
| Click | `press "Level Up"` for a text, `close Journal` for a window's X, `click <window> <element>` for a server window |
| Move and use things | `walk <x> <y>`, `go <name>`, `attack <name>`, `examine <name>` |
| Use what you carry | `equip`, `item "<item> on <target>"`, `loot all`, `buy`, `sell` |
| Use abilities | `cast "<spell> on <target>"`, `feat <feat>`, `quick 5`, `rest` |

Put steps you can plan ahead in one call. It's much faster:

```
python E:/cx/tools/win/game.py do 'say "/dev chest nw_it_torch001"' "sleep 1" "go Dev chest" "loot all" "items torch"
```

Killing a peaceful creature turns the town against you. For a test, use `/dev spawn <resref> hostile`.

If you need to know how the game itself works, and you're on the PC with `E:\cx-tools\nwn-ref`, its `README.md` shows how to look up any function of the client.

## Client tests

Use these for what a player sees and clicks. Rules such as rewards, prices and saved data belong in an engine test, see [which one to use](../docs/testing.md#which-one-to-use).

A client test plays the real game and checks what happens. This one hires a henchman and answers the AI offer with both buttons:

```
python dev/kit.py start --ai
python dev/kit.py push
python dev/client_tests/hench_ai_offer.py
```

It starts the game and logs in if that isn't done yet. Each check prints `ok` or `FAIL`, and a failure saves a screenshot and prints where it is.

`play_controls.py` does the same for the basics: getting hurt, a chest, equipping, a shop, abilities and windows. Run it after you change cx or a cheat.

To write one, copy `hench_ai_offer.py`. `client.py` gives you:

- `enter_world()` starts the game and logs in.
- `dev("tp core")` runs a cheat and returns its answer.
- `game.ask("near goblin")` runs a `game.py` command and returns the JSON.
- `game.click(window, element)` clicks a NUI button with the mouse.
- `soon(question)` waits up to 8 seconds for something to become true.
- `check("what should be true", result)` prints the result and stops on a failure.

Put saved options back in a `finally`, so the next run starts the same way.

## Talking to the AI NPCs

Scripts for [Role Weaver](../docs/systems/roleweaver.md) that don't need the game running:

```
python dev/lines.py hen_tomi                          everything he says in the original game
python dev/talk.py hen_tomi "Hello Tomi" "Got a story?"
```

`python dev/area_facts.py status` shows which areas the NPCs have facts about. The [plan](../docs/plans/area-facts-plan.md) says how Haiku writes the rest.

[Giving an NPC their own voice](../docs/roleweaver-voices.md) explains how to use them.

## When it doesn't work

| What you see | What to do |
|---|---|
| `ERROR locked` | Log in, and check that your key is in `.env`. Then `kit.py start` again |
| `The server didn't answer` | `kit.py log` shows what the server is doing. If it isn't running, `kit.py start` |
| `CX isn't in the game` | Build it: `python E:/cx/tools/win/dev.py all`. If you just did, antivirus may have removed it, see `docs/windows-dev.md` in cx |
| A henchman says "They seem to have nothing useful to add" | Role Weaver can't reach the AI server in `config/roleweaver.env`. The window and the buttons still work |
