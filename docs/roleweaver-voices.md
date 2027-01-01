# Giving an NPC their own voice

How to make a [Role Weaver](systems/roleweaver.md) NPC talk like the character players know from the game. All twelve henchmen were done this way, so open `roleweaver/npcs.json` next to this and use one of them as a pattern. Most of the work is reading.

## 1. Read everything they say

```
python dev/lines.py hen_tomi
python dev/lines.py hen_sharwyn --sample 60
python dev/lines.py --find "Grimash't"
python dev/lines.py --range 102240 103060
```

The first prints their conversation, their banter and their recorded lines, using the copy of the game named by `NWN_ROOT` in `.env`. `--sample` spreads a smaller number over the whole lot. In this module some henchmen have only a dozen or two lines of their own. The rest of what they said is in the original campaigns, so search for a name or a word only they would use, then print the lines around it with `--range`.

Answer these while you read:

- How long are their sentences? Do they say "I don't" or "I do not"?
- Which words and exclamations keep coming back? What do they call people?
- What makes their lines funny, and do they know they're being funny?
- What happens to the jokes when somebody dies, or when somebody is nice to them?
- What would they never say?

The last one matters a lot. Left alone, the AI gives you the stock version: dwarves say "aye, laddie", drow purr, bards call you darling. Dorna never says "aye" in the game.

## 2. Write the entry

In `roleweaver/npcs.json`:

- `voice` is your answers from above, as instructions. Describe what they do, because "witty and sarcastic" gives you every rogue ever written. Xanos's says he makes a grand claim and then sand, stairs or hunger spoils it. End with a NEVER list.
- `length` is how long their replies are. Without it they get the shared one.
- `examples` does more than everything else put together. It holds two kinds of lines, real ones from the game and ones you write.
- `lore` is what they know. If an answer needs a fact, it goes here.

Real lines have only `says`, and have to be word for word:

```json
{"says": "Oy now! Don't get too far ahead! I can only run so bleedin' fast, ya know."}
```

- Pick eight to twenty that show off how they talk. Banter is usually best.
- Leave out lines with `<FirstName>` or another placeholder in the middle. One after a comma can just be dropped.
- Leave out anything from a story in `opens_up`, since strangers would get it too, and anything a player might not have reached yet.
- Leave out lines that don't fit here. In the campaign Boddyknock is a sorcerer and Valen has a mace, and neither is true in this module.

The ones you write have `heard` as well, which is what someone said to them:

```json
{"heard": "You are ugly.", "says": "An' you're tall. We've all got our troubles."}
```

- Write eighteen to twenty-four, in your own words.
- Cover hello, how are you, this place, a noise in the dark, fear, an insult, a compliment, grief, a request to do something nasty, loot, a won fight, a story, what to do next, and a modern word they can't know.
- Mix lengths. Put in one or two answers of three words if they'd do that.
- Use a different joke, object and opening each time. If two examples mention boots, every third answer will.
- Only put in facts you'd be happy to hear repeated to a player, since the AI treats them as true. "What should we do next?" needs an answer that names no job, or they'll send players looking for it.

## 3. Listen to them

```
python dev/talk.py hen_dorna "Hello Dorna" "Got a story?"
python dev/talk.py hen_dorna --all --save before.txt
python dev/talk.py hen_sharwyn --all --tale 2
```

`--all` has twelve short conversations that go after the usual weak spots. It asks about two people the NPC knows, from the `FRIENDS` list in `talk.py`, so add a new NPC there. Save one before you start and one after. Then read the answers with the name covered up. If you can't tell who it is, the voice isn't done.

| What you hear | What to do |
|---|---|
| The same word or object over and over | Find it in `examples` or `voice` and take it out, or leave it in once |
| Every answer starts the same way | Give the examples different openings |
| An example comes back word for word | The test question is too close to it. Ask something else before you judge |
| All the jokes are about the same few things | You listed topics in `voice`. Describe how the joke works instead |
| Sounds like any dwarf, any elf, any bard | Add the clichés to NEVER |
| Jokes when somebody is grieving | Say in `voice` what they do then, and add an example |
| Every answer turns into a speech | Shorten `length`, and check how long your examples are |
| Makes up family, lovers or battles | Put the true version in `lore`, or say what they don't talk about |
| Makes up a place, a shop or a person | Add the real one to [facts.json](systems/roleweaver.md#adding-a-fact). Run `--made-up` to hear more of these |
| Says out loud what you told them to do ("I go stiff, then I own up") | Rewrite that bit of `voice` as what other people would hear |
| Talks about the wrong weapon, or calls a friend "she" when he's a man | Put it in `lore`. Check the blueprint for what they carry |
| Keeps dragging the talk back to the quest | Use fewer examples that mention a job |

Change one thing, listen again. The AI answers differently every time, so run a conversation twice before you decide that something helped.

## 4. Check it

```
python dev/lines.py hen_dorna --check
python -m pytest tests/test_roleweaver.py
docker restart build-roleweaver-1
```

`--check` finds real lines that aren't in the game word for word, and lines you wrote that share five words in a row with it. The restart makes a running dev server use the new file, and then you can [talk to them in the game](../dev/README.md).

A new NPC also has to be on the script's list. [Adding an NPC](systems/roleweaver.md#adding-an-npc) explains that.

The henchmen were tuned on a 35B model running at home. A different model will have different habits, so listen again after you switch.
