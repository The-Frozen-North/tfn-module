# Area facts plan

Give Role Weaver NPCs something true to say about every area, so they don't make it up. Haiku does the reading and writing, one area at a time. A script gives it the work, checks it and keeps count.

## Where an answer comes from

1. [facts.json](../../roleweaver/facts.json), written by hand
2. `roleweaver/areas`, one file for each area, written by Haiku from our own game files and checked
3. The Forgotten Realms Wiki, when it's turned on, and only for what isn't in the first two

So our own world always wins. The wiki is used twice: Haiku sees what it says about our places while writing, and NPCs look up the wider world in it while talking.

## Why it's worth doing

There are 98 areas players can ask about. The 116 facts written by hand cover the well-known places. Another 139 names have nothing, and those are where NPCs have to guess. It's simple work, but there's too much of it for one sitting, and an AI that does it in one go starts to skip and invent. So each area is a fresh start with only its own sheet.

## How it stays honest

| Risk | What stops it |
|---|---|
| It makes something up | Each fact needs a line copied from the game. Names and numbers that aren't on the sheet are refused |
| It misreads the line | A second request, which didn't write the facts, compares them with the sheet |
| It skips people | Everyone with a name needs a fact or a reason |
| It gives a quest away | Hideouts and missing people aren't on the sheet, and neither is what people say after a quest. Secret names are refused |
| The wiki is wrong for our world | The game wins. Anything after 1372, and who died or betrayed whom, is refused |
| It copies the wiki | Eight words in a row are refused, because the text isn't ours to commit |
| It stops halfway | A finished area is a file in the repo. Run it again and it carries on |
| The module changes later | Each file remembers what the area looked like. A changed area comes up again |

It can still be wrong in a way that only someone who knows the module would notice, so step 4 matters.

## Steps

- [x] Script, guide, checks and tests
- [x] First 6 areas, as an example of what good looks like
- [ ] Everything tried on a real computer, with the [local test](roleweaver-local-test.md)
- [ ] 1. Try 3 areas and read them
- [ ] 2. Run the rest
- [ ] 3. Do the ones that wouldn't come right by hand
- [ ] 4. Read all the facts once, and answer the questions
- [ ] 5. Run pytest and listen to a few NPCs

### Before you start

You need `NWN_ROOT` in `.env`, because most of what people say is in the game's own files, and [Claude Code](https://claude.com/claude-code), signed in. Be on a branch of your own. The script refuses to run on master, and it never pushes.

### 1. Try 3 areas

```
python dev/area_facts.py run 3
python dev/area_facts.py read
```

If they aren't good, change [dev/area_facts.md](../../dev/area_facts.md), which is what Haiku gets to read. Delete the files that were bad from `roleweaver/areas` and run it again.

### 2. Run the rest

```
python dev/area_facts.py run
```

It goes on until nothing is left and commits every 10 areas. It sends about 350,000 tokens if every answer is right the first time, and more with retries. If you reach a usage limit, run it again later. `python dev/area_facts.py status` shows what's left.

### 3. The stubborn ones

After 5 tries, an area goes to the end of the list and the script moves on. It lists the ones that are left. Do those with a bigger model (`run --model sonnet`) or by hand with `next` and `save`.

### 4. Read them

`python dev/area_facts.py read` prints every fact, and Haiku's questions about things that looked wrong in the module. To fix a fact, edit its file in `roleweaver/areas`. If it's important, put it in `facts.json` instead, which always wins.

### 5. Check

```
python -m pytest
python dev/talk.py hen_tomi --made-up
```

Restart the Role Weaver service to load the new facts.

## The prompt, if you'd rather watch

`run` doesn't need this. It's for a normal Claude Code session, with Haiku picked in `/model`. Start a new session now and then, because a long one gets sloppy.

```
Your job is to write facts about the areas of this game, one area at a time, until there are none left.

First read dev/area_facts.md. It says how to write a fact. Follow it exactly.

Then repeat these steps:
1. Run: python dev/area_facts.py next
   If it says "All done", stop and tell me.
2. Read all of .build/area-facts/sheet.md. Everything you may use is in there. Don't use anything you remember from
   earlier areas or from Dungeons & Dragons.
3. Write your answer to .build/area-facts/draft.json.
4. Read each fact again and find it on the sheet. Remove what isn't there.
5. Run: python dev/area_facts.py save
   If it lists problems, fix only those in draft.json and save again. After 5 tries, run
   python dev/area_facts.py later
6. After every 10 areas, commit only roleweaver/areas, with the message
   "More facts about areas for the Role Weaver NPCs".

Don't edit any other file, don't change the script or the guide, and don't push. Don't stop to ask me if you should go on.
```

`save` has all the checks in the table above but the second look.

## When it's done

- `status` says 98 of 98.
- Every question has an answer.
- Someone who knows the module has read all the facts.
- pytest passes.

After that, run it again whenever areas or conversations have changed. It only does those.
