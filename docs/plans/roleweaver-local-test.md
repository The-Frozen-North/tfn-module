# Testing the Role Weaver facts on your own computer

For an AI session on the maintainer's PC. The branch `roleweaver-facts` was only tested in the cloud, with a stand-in for both AIs. Nobody has seen Haiku write facts yet, heard an NPC use them on a real model, or talked to one in the real game. Your job is to find out if it works, and fix what doesn't.

Use the biggest model you have for this session. It has to judge what Haiku writes. The scripts start Haiku by themselves.

## Rules

- Work in a fresh copy of the repo. Don't touch the maintainer's own checkout, other than to copy the files named below from it.
- Never stop, start or change a live server. You can stop, start and restart dev servers and their containers whenever you need to.
- Never print, log or commit what's in `.env` or `config/roleweaver.env`. They have keys in them.
- Commit fixes to `roleweaver-facts`. Ask before you push. Don't open a pull request, and never touch `master`.
- CLAUDE.md applies. Every bug you fix gets a test that fails without the fix.
- "It should work" isn't a result. Run it, and keep the output. If you couldn't run something, say so.
- Don't make a check looser to get a pass. If a check refuses something that's right, say which fact it was, then fix the check and add that fact as a test.
- Commands that take minutes go in the background, and you read their output while they run.

Keep a table of every step in `.build/local-test.md`: what you ran, what you expected, what happened, what you changed. If your session gets long or stops, that's how you carry on.

## 1. Get it

1. Find the maintainer's own checkout of tfn-module. Ask if you can't.
2. In the folder next to it, run:

   ```
   git clone --branch roleweaver-facts --single-branch https://github.com/The-Frozen-North/tfn-module tfn-facts-test
   ```

   It's a big repo, so this takes a while. Work in `tfn-facts-test` from here on.
3. Copy `.env` and `config/roleweaver.env` from their checkout. If one is missing, copy it from `.env.sample` or `config/roleweaver-template.env` and ask for what has to go in it.
4. Check that `NWN_ROOT` in `.env` is right: `lang/en/data/dialog.tlk` has to be in that folder.
5. Check that `python --version` is 3.9 or newer and that `claude --version` works. Run `python -m pip install -r tests/requirements.txt`.

**Good:** `git status` is clean, so neither copied file shows up in it.

## 2. The tests

```
python -m pytest
```

**Good:** nothing fails. If something does, run it on `master` too before you blame the branch.

## 3. The wiki

```
python dev/area_facts.py status
python dev/area_facts.py status
```

**Good:** the first one says it's downloading the wiki, and the second one doesn't. `.build/roleweaver/wiki` has a `.zip` and a `wiki.db`, and the time on the `.zip` is the same after both. It says 6 of 98 areas are done.

If it says an area "changed since", the game on this PC has other text than the one in the cloud. That's fine, but write it down.

## 4. What Haiku gets to read

```
python dev/area_facts.py next
```

Open `.build/area-facts/sheet.md` and compare it with the game's files in `src`. Do the same for `thundertree`, `dock` and `nwood_nwest` after step 5, in `.build/area-facts/log`.

**Good:** people's lines are real text and not empty. Nothing on the sheet gives away how a quest ends. Nobody with a name who stands in that area is missing.

## 5. Haiku writes facts

These 12 are different on purpose: big, small, no people, a city, an inn, the Underdark.

```
python dev/area_facts.py run --no-commit --only begg dock nwood_nwest lith pl_barracks pl_crackedanvil hr_south1_inn luskan_south mere_central northern_east thundertree_heal icelakes
```

Then `python dev/area_facts.py read`. Each area has a log in `.build/area-facts/log` with the sheet, every answer and why it was refused.

Check every fact yourself against its sheet. Don't ask Haiku to. Give each one of these:

| Mark | Meaning |
|---|---|
| Right | On the sheet, and useful |
| Useless | True, but nobody would ask, or it says nothing |
| Wrong | Any part isn't on the sheet, or someone is mixed up with someone else |
| Spoiler | Gives a quest away |

Then look at what's missing: names in `skipped` that deserved a fact, and shops or services nobody mentioned.

**Good:** no Wrong, no Spoiler, no more than 1 in 10 Useless, and no area that needed all 5 tries.

### If it isn't good

1. Group the mistakes by cause. Fix the cause that made the most.
2. Change the right thing:
   - Haiku misunderstands the job: `dev/area_facts.md`. Add an example before you add a rule, and keep it short.
   - Something false got through that a script could catch: `problems()` in `dev/area_facts.py`, with a test.
   - Something right was refused: the same, with that fact as a test.
   - The sheet is missing something or gives something away: `World` in the same file, or `hidden_places` and `secret` in `roleweaver/facts.json`.
3. Delete these 12 from `roleweaver/areas` and run them again. A change that fixes one area can break another, so always run all 12.
4. Then run 6 you haven't seen, so you know it isn't only good at these: `beg_helm1 core_prison1 highcliff_temple nw_ruraln pl_jax river_mirar`.

Stop after 4 rounds, even if it isn't perfect. Say what's left and what you'd try next.

Also try the things that go wrong: press Ctrl+C halfway and run it again, run it on `master`, and run it with a model name that doesn't exist. It should stop with a message a person understands, and lose nothing that was done.

When the facts are good, commit them.

## 6. Do NPCs use them?

This talks to the AI in `config/roleweaver.env`, without the game. Set `ROLEWEAVER_WIKI=y` in your copy first. Make the old version too:

```
git fetch origin master:refs/remotes/origin/master
git worktree add --no-checkout --detach ../tfn-facts-before origin/master
git -C ../tfn-facts-before checkout origin/master -- roleweaver dev src/jrl config
```

Copy `dev/talk.py` and `config/roleweaver.env` from this copy into it. Then run this in both, with another file name for each:

```
python dev/talk.py hen_tomi --made-up --save ../after-tomi.txt
python dev/talk.py hen_linu --made-up --save ../after-linu.txt
python dev/talk.py hen_valen --made-up --save ../after-valen.txt
```

What a good answer does is next to each question in `dev/talk.py`. Count, for before and after, how many answers name a person, place, job or event that doesn't exist.

Then ask about what's new, with `--prompt` to see which facts were found:

```
python dev/talk.py hen_tomi "Who is Juni?" "Is the High Road safe?" --prompt
python dev/talk.py hen_tomi "Who runs the Cracked Anvil?" "What do you know about Waterdeep?" --prompt
```

**Good:** clearly fewer made-up answers than before, and ideally none. Our own facts come before the wiki's. Waterdeep comes from the wiki. They still sound like themselves, and don't recite facts like a guidebook. Answers don't take longer than before.

If the right fact was found and the answer is still wrong, the prompt in `roleweaver/provider.py` is the problem. If no fact was found, it's `roleweaver/lookup.py`. Read [giving an NPC their own voice](../roleweaver-voices.md) before you change a voice.

## 7. The dev server

Needs Docker Desktop. All our servers use port 5134, and every copy of the repo uses the same container names. Stop any server that's already running before you start another; you can start it again afterwards.

1. Delete `.build/roleweaver/wiki`, so you see the service download it by itself.
2. Build a small module. The first time takes a few minutes: `python tools/dev_module.py core core_blade`
3. `python dev/kit.py start --ai`. It needs `TFN_DEVKIT_CDKEYS` in `.env`, see [dev/README.md](../../dev/README.md).
   If it says the server didn't answer, wait a moment and run `python dev/kit.py do help`. "ERROR locked" is fine, because nobody is logged in yet.
4. Find the service's container with `docker ps` and read its log with `docker logs`.
5. Restart that container and read the log again.

**Good:** no errors. The first log says it's getting the wiki and made `wiki.db`. After the restart it says the wiki is ready and doesn't download.

## 8. In the game

Ask the maintainer before you start the game. [dev/README.md](../../dev/README.md) has the commands. Hire Tomi with the cheat, turn AI talk on when the window asks, and say these in Talk:

- "Tomi, who sells bows in Neverwinter?" Twenty in a Quiver in the Docks. Jerol runs it.
- "And what about Silverhollow?" He's never heard of it.
- "Who is Tymora?" Luck. That's from the wiki.

**Good:** an answer in the chat each time, in his own voice, and no errors in the server's or the service's log. Then stop the dev server.

## 9. Clean up and report

Remove the old version with `git worktree remove --force ../tfn-facts-before`. Run `python -m pytest` once more. Commit what you fixed.

Then tell the maintainer, in this order and in plain words:

1. Does it work? Yes, no, or what part of it.
2. The numbers: facts right, useless, wrong and spoilers in the first and last round. Made-up answers before and after.
3. The 5 worst things Haiku or an NPC said, word for word, and if they're fixed.
4. What you changed, one line for each commit.
5. What you couldn't test.
6. Is it ready to run on all 98 areas? If so, give the command.
7. What would make it better, the most useful first.

Ask if you may push.
