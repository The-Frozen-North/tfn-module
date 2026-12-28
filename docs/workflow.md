# Working on a task

The steps to take an issue or a request from start to a pull request. Written for AI sessions, small models included, but it works for people too.

On Linux and macOS, type `python3` where these docs say `python`.

## The short version

1. Read the issue and its comments. Say in one sentence what should change for players.
2. Sort it with [the table below](#2-what-kind-of-task-is-it). Stop if it says to ask first.
3. Check it isn't already fixed or being fixed.
4. Find the files with [tools/lookup.py](finding-things.md). Never open a whole `src/git` or `src/dlg` file.
5. Read the system doc for the part you're changing. [CLAUDE.md](../CLAUDE.md) has the list.
6. Find the matching recipe in [recipes.md](recipes.md) and follow it.
7. Make the smallest change that does the job.
8. Verify it at every level that applies: pytest, the real server, in game. See [verification.md](verification.md).
9. Go through [pitfalls.md](pitfalls.md) once.
10. Commit on a new branch and open a draft pull request with a **Verification** section. Unverified means not done.

The rest of this page explains each step. Three worked examples are in [walkthroughs/](walkthroughs/README.md).

## 1. Read the issue

```
gh api repos/The-Frozen-North/tfn-module/issues/846
gh api repos/The-Frozen-North/tfn-module/issues/846/comments
```

Many issues are one line, written by the maintainer as a note to themselves. Turn it into a sentence about what a player sees, such as "Bless Weapon does 1d6 divine damage to undead instead of 2d6." If you can't write that sentence, ask.

When the words fit two things, ask which one. "Blessed weapon" could mean the Bless Weapon spell or items with "blessed" in their name. Search first (`python tools/lookup.py text blessed`), then ask with what you found.

## 2. What kind of task is it?

| Kind | Examples from the issue list | What to do |
|---|---|---|
| A number in one script or one blueprint | Spell damage, a shop price, a lock DC, trap chance | Go ahead. Follow the matching recipe |
| A wrong name or typo in data | A variable name with a typo, a script name that doesn't exist | Go ahead. [tests/baselines](../tests/baselines) often lists it already |
| Text players read | Wrong price in a line, wrong town in a line | Go ahead. Keep the voice of the text around it |
| A new check or test | #596, a test for includes with capitals | Go ahead. See [testing.md](testing.md) |
| A new setting for server owners | #850, #851, making rules or the Discord link configurable | Go ahead, keeping today's value as the default |
| A bug in a system with tests | Quests, loot, XP, gold, saving | Go ahead, and add a check that fails without the fix |
| Creature AI, combat behaviour, henchman AI | #880 militia bows, #861 repeated buffs | Ask first. Nothing tests it and [CLAUDE.md](../CLAUDE.md) says to leave it alone |
| Anything saved for players | Quest tags, stage numbers, keys in [persistence.md](persistence.md) | Ask first. A rename loses player data |
| Balance or design ideas | #843 item balance overhaul, #694 a new questline | Ask first. These need the maintainer's decisions, and are big |
| New areas, models, or anything for the toolset | New dungeons, placing objects by hand | Ask first. Usually needs the toolset on Windows |
| A way players could cheat or farm | | Don't write it down anywhere public. Tell the maintainer directly |

"Ask first" means: write down what you found and what you'd change, and stop. Don't guess at a design decision.

## 3. Check it isn't done already

Old issues are often fixed and never closed.

- Read the code that the issue is about as it is now. Does the problem still follow from it?
- Look at the history of those files: `git log --format="%h %ad %an %s" --date=short -- src/nss/<file>.nss`. A commit after the issue's date with a matching message is a strong sign.
- Look for an open pull request or a branch: `gh api "repos/The-Frozen-North/tfn-module/pulls?state=open"`, and `git branch -r`.
- Read the issue comments. Someone may have said they're on it. #871 has a comment like that.

If it's fixed, say which commit fixed it and suggest closing the issue. Don't close it yourself. [The ferry walkthrough](walkthroughs/658-ferry-price.md) is an example.

## 4. Find the files

[finding-things.md](finding-things.md) has the whole list. The ones you'll use most:

```
python tools/lookup.py text "words a player sees"   # start from what the issue quotes
python tools/lookup.py dlg <conversation>           # read a conversation
python tools/lookup.py script <name>                # who runs a script, and does it exist
python tools/lookup.py var <name>                   # who sets and reads a variable
python tools/lookup.py func <Function>              # where a function is defined and called
```

For anything else, `grep -rn "<exact text>" src/nss` is fine. `src/nss` files are small.

## 5. Read the system doc

The system docs under [systems/](systems) say how each part works, which variables it reads, and what to watch for. Read the whole doc for the system you're changing, and the "Pitfalls" or "Known problems" section at the end most of all. They're short.

If the doc and the code disagree, the code is right. Fix the doc in the same pull request.

## 6 and 7. Make the change

- Change as little as you can. Don't reformat, rename or tidy anything you weren't asked to.
- Edit JSON with small text edits that keep the existing format. [data-format.md](data-format.md) has a Python snippet for bigger edits.
- A script in `src/nss` with a base game name replaces the game's script. Editing one changes the game for everyone. See [vendored-code.md](vendored-code.md).
- If players will notice the change, say so in the pull request, in words a player would use. The maintainer may want to announce it or update the [website](https://the-frozen-north.github.io).

## 8. Verify

[verification.md](verification.md) is the full standard. In short: read your diff, run pytest, boot the server, check the behaviour with an engine suite, and check in game whatever a script can't see. Assume something is wrong until a check shows it isn't.

```
python -m pytest
```

It takes about a minute and needs no game install. It checks every file in `src/`, compiles every script, and compares the data with the snapshots in [tests/golden](../tests/golden). All of it must pass.

- A golden test fails when you meant to change the data, such as a balance number or shop stock. Run `python -m pytest --update-golden`, then read `git diff tests/golden`. Only your change should be there.
- A baseline test fails when you fixed a known problem. Run `python -m pytest --update-baselines`. The diff should only remove lines.
- Anything else that fails is a mistake. Fix it.

Then the real server:

```
python tests/engine/run.py --boot              # the module loads and the log has no new script errors
python tests/engine/run.py test_<suite>        # the behaviour you changed, checked by a script
```

Both need Docker. With Docker but no test image, add `--plain-image`. With no Docker at all, push and let CI run them, then read the result ([verification.md](verification.md#reading-ci)). Wait for both CI jobs to pass before calling the work done.

What scripts can't see, such as how something looks, conversation flow, windows and AI, needs a check in the game client. If you can't do it, write the steps in the pull request and leave it as a draft.

## 9. Check the pitfalls

Read [pitfalls.md](pitfalls.md) and tick each line that applies.

## 10. Branch, commit and pull request

```
git checkout -b fix-846-bless-weapon
git add <only the files you changed>
git commit -m "Bless Weapon: 1d6 divine damage to undead (#846)"
git push -u origin fix-846-bless-weapon
```

- Don't push to `master` unless the maintainer asks. The live server is built from it.
- Open the pull request as a draft unless you were told otherwise.
- In the description: what players will notice, what changed in the code, a **Verification** section as [verification.md](verification.md#what-to-write-in-the-pull-request) describes, what still needs a check in game, and any decision you made that the maintainer might not want.
- Keep anything a player could abuse out of the branch name, commits and description.

Update [PROGRESS.md](../PROGRESS.md) if your change finishes or starts something on its lists.

## When to stop and ask

Stop, say what you found, and ask, when:

- The change would rename a saved name, a quest tag, a stage number or an item resref.
- The task touches AI or combat behaviour.
- You'd have to choose between two designs, two numbers, or two readings of the issue.
- A test fails and you don't understand why.
- The fix needs more than a few files, or a reseed ([building-and-deploying.md](building-and-deploying.md#seeded-databases)).
- You found something that looks like an exploit.
- The docs say a decision is needed, as some entries in [known-bugs.md](known-bugs.md) do.
