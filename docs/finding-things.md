# Finding things

How to find what you need without opening huge files. `src/git` is 362 MB, one area file is 17 MB, and conversations run to thousands of lines of JSON. Opening one whole wastes your context and you'll miss the part you wanted.

## tools/lookup.py

A search helper that reads the JSON for you and prints a short answer. Run it from the repo root. It only reads, it never changes a file.

| Command | Answers |
|---|---|
| `python tools/lookup.py text "hire a ferry"` | Which conversation, item or area has this text players see |
| `python tools/lookup.py dlg ferryman` | A conversation as a tree: NPC lines (`E`), player lines (`R`), conditions (`if ...`) and actions (`[does ...]`) |
| `python tools/lookup.py dlg ferryman --start E15 --depth 2` | Just one branch of it |
| `python tools/lookup.py script dlg_ferry_tele` | Whether a script exists, what kind it is, and every file that runs it |
| `python tools/lookup.py var cost` | Every object that sets a local variable, and every script that reads it |
| `python tools/lookup.py func CharismaDiscountedGold` | Where a function or constant is defined, and where it's used |
| `python tools/lookup.py includes inc_gold` | What an include pulls in, who includes it, how many scripts a change can break |
| `python tools/lookup.py quest q_mirror` | A quest's journal stages, and every NPC, item or placeable that moves it |
| `python tools/lookup.py res thug --placed` | Blueprints whose resref or tag contains the word, and copies placed in areas |
| `python tools/lookup.py area core` | An area's name, flags, variables and how many things are placed. `--all` lists them |
| `python tools/lookup.py item weapon1` | An item blueprint, with its properties turned into words |
| `python tools/lookup.py 2da baseitems 0` | A row of a rules table. `--find TEXT` searches it |
| `python tools/lookup.py tlk 6099` | A line of the game's text |

`--limit N` before the command shows more matches, as in `python tools/lookup.py --limit 200 var heartbeat_script`.

### Reading its output

- In `dlg`, `E` lines are the NPC and `R` lines are the player. `-> R17 (shown above)` means the link goes to a line already printed. Line numbers are positions in `EntryList` and `ReplyList`, which is what links use.
- `[tlk 61564]` means the text isn't in the repo. It's line 61564 of the game's `dialog.tlk`. Read it with `python tools/lookup.py tlk 61564` if the game is installed, and otherwise leave it alone.
- `var` warns you when nothing reads a variable by its exact name. That usually means a typo, and the variable does nothing.
- `script` tells you if a script doesn't exist anywhere. Data that names it does nothing.
- `2da`, `tlk` and part of `item` read the game's files for anything not in `override/`. Set `NWN_ROOT` in `.env` first (see [testing.md](testing.md#setup)). Without the game, `item` still names most values from the constants in `nwn-base-scripts/nwscript.nss`.

## grep

`src/nss` files are small, and plain search works well there.

```
grep -rn "GetLocalInt(OBJECT_SELF, \"cost\")" src/nss
grep -rln "inc_quest" src/nss            # file names only
grep -c "" src/nss/inc_loot.nss          # how many lines, before you read it
```

On Windows PowerShell, `Select-String -Path src\nss\*.nss -Pattern "text"` does the same.

For JSON, search for the exact value with its quotes, then use `lookup.py` to see what it belongs to:

```
grep -l '"value": "hb_q_talktome"' src/git/*.json
```

Don't read a JSON file from the top to find something. Use `grep -n` for the line, then read 40 lines around it.

## Reading scripts

- Find the function first: `python tools/lookup.py func Name`, then read from that line.
- An include is a library: functions declared at the top with a comment, code below. Read the declaration comment, then the body.
- Base game functions such as `GetGold` are declared in `nwn-base-scripts/nwscript.nss`, with a comment saying what they do. `python tools/lookup.py func GetGold` finds them.
- Constants such as `SPELL_BLESS_WEAPON` or `IP_CONST_DAMAGEBONUS_1d6` are in `nwscript.nss` too.

## Git history

Who changed something and why, which is often the fastest way to understand odd code:

```
git log --format="%h %ad %an %s" --date=short -- src/nss/dlg_ferry_tele.nss
git show 2fc7a9f2 -- src/nss/dlg_ferry_tele.nss
git log -S "CharismaModifiedGold" --oneline -- src/nss     # commits that added or removed this text
```

`b5635` is the maintainer, who also commits under other names. `Logg-y` is Loggy, and `SeanMJOBrien` and `seano` are Qlippoth. Ask before changing a large system someone else wrote recently.

## GitHub

```
gh api "repos/The-Frozen-North/tfn-module/issues?state=open&per_page=100" --jq '.[] | select(.pull_request==null) | "\(.number) \(.title)"'
gh api repos/The-Frozen-North/tfn-module/issues/658
gh api repos/The-Frozen-North/tfn-module/issues/658/comments
gh api "repos/The-Frozen-North/tfn-module/pulls?state=open"
```

## The game's own files

What isn't in the repo:

| Thing | Where it is | How to read it |
|---|---|---|
| Base game scripts | `nwn-base-scripts/` | Plain text, in the repo |
| Base game rules tables, such as `spells.2da` | The game install, unless `override/` has a copy | `python tools/lookup.py 2da spells 537` with `NWN_ROOT` set |
| Most text: spell descriptions, many dialogue lines | The game's `dialog.tlk` | `python tools/lookup.py tlk <number>` with `NWN_ROOT` set |
| Base game blueprints, such as `nw_humsailor` | The game install | Names are listed in [tests/base_resources.json](../tests/base_resources.json) |

If you need one of these and the game isn't installed where you're working, say so and ask for the value. Don't guess it.
