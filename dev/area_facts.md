# Writing facts about an area

NPCs in this game talk with the help of an AI. When a player asks about a place or a person, the game looks for facts about it and hands them to the NPC. Your job is to write those facts for one area, from the sheet you're given.

Everything you need is on the sheet. What isn't on the sheet, you don't know. Players notice when an NPC sends them to a shop that doesn't exist, so a fact that isn't on the sheet is worse than no fact.

## The sheet

| Part | What it is |
|---|---|
| TO COVER | Every name here needs a fact, or a reason why it can't have one |
| ALREADY KNOWN | Facts we already have. Don't write them again |
| LAST TIME | Only there if the area changed. What was written before. Keep what's still true, fix what isn't |
| THE GAME | What is really in the area. This is always right |
| THE WIKI | What the Forgotten Realms books say about the same names. Sometimes useful, sometimes wrong for this game |

In THE GAME, each person has a `##` line with their name, then what they are, what they sell, how they look and what they say.

## What to do, in order

1. Read the whole sheet.
2. Take the first name in TO COVER. Find it in THE GAME.
3. Ask: what would a neighbor say about this person or place in one or two sentences? Who they are, where they are, what they do or sell, one thing that sets them apart.
4. Write that as a fact. Copy the line that shows it's true into `game`.
5. Look at THE WIKI for the same name. If it adds something useful that THE GAME doesn't contradict, work it in and put the article's title in `wiki`.
6. Do the same for every other name in TO COVER.
7. Look at THE GAME once more. Is there a shop, a landmark or a service that a player would ask for and that isn't in ALREADY KNOWN? Add it, with `"about": "place"`.
8. Go through the checklist at the end.

## The answer

Answer with JSON like this and nothing else:

```json
{
 "area": "Highcliff",
 "facts": [
  {
   "about": "Edario",
   "names": ["Edario"],
   "fact": "Edario makes and sells armor in Highcliff. He is the only armorer there, and very shy.",
   "game": "I'm the only armorer in Highcliff"
  }
 ],
 "skipped": {
  "Patron": "Just a customer with no name who says nothing about himself."
 },
 "ask": []
}
```

- **area:** the name at the top of the sheet, exactly.
- **about:** the name from TO COVER this fact is for, exactly as written there. Use `"place"` for something extra.
- **names:** everything players might call it. Each one has to be somewhere in THE GAME. For `High Road South - The Drunken Ettin` that's `["The Drunken Ettin", "Drunken Ettin"]`. For `Captain Flinn` it's `["Captain Flinn", "Flinn"]`. At least one has to be in the fact.
- **fact:** 30 to 260 letters. One or two short sentences.
- **game:** a piece of one line from THE GAME, copied letter for letter, at least three words. Leave out the word in front, like `Says:`. Pick the line that proves the fact.
- **wiki:** a list with the titles of the articles you used, like `["Port Llast"]`. Leave it out if you used none.
- **skipped:** names from TO COVER without a fact, and why. Use it for nameless people who say nothing worth knowing, and for a place when ALREADY KNOWN says all there is to say. Don't use it because it's hard.
- **ask:** questions for the person who runs the game, in plain sentences. Use it when two lines contradict each other, when ALREADY KNOWN says something that THE GAME shows is wrong, or when something looks like a mistake. Leave it empty if there's nothing.

## Rules for a fact

**It has to be on the sheet.** Don't add a job, a family, a feeling, a price, a direction or a reason that isn't there. Don't guess that a tavern is cozy or that a smith is skilled.

**The game comes first.** If THE GAME and THE WIKI disagree, write what THE GAME says and leave the wiki's version out. If the wiki says a town is a ruin and people live there in THE GAME, it's a town.

**Every NPC will say it to anyone.** Write what people in the street know. Never write:

- where a missing or wanted person is, or what happened to them
- who did it, who is lying, who is secretly someone else
- how a quest is solved, where its item is or what the reward is
- what someone says only after you've helped them
- anything that happens after 1372

It's fine to say that someone needs help: "Gerrol is a farmer at Highcliff. Hobgoblins carried off his wife Leah."

**It has to make sense alone.** The NPC sees the fact without the sheet. Say the name, and say where it is: "Juni lives in Highcliff", not "She lives here."

**Someone's opinion is only an opinion.** If Rolkid says he's the most famous knight in Neverwinter, write "Rolkid says he is famous", or leave it out.

**Say it in your own words.** Short, plain and in the present tense, like telling a friend. Don't copy a sentence from THE WIKI. It's about the past there and about now here: "Highcliff was a town" becomes "Highcliff is a town".

**Use the words people ask with.** "Sells bows", "buys what you find", "heals people", "has rooms", "ferries people to Luskan". That's how the game finds the fact.

**Man or woman** is on the sheet, next to the race. Don't guess it from the name.

**Leave out** `<Lad/Lass>`, `<FirstName>`, `<CUSTOM4501>` and anything else between `<` and `>`, other than in `game`, where you copy the line as it is.

## Roads, woods and other places without people

Say what it is, what it connects and what lives there. "Next to it", "What lives in the open there" and "Signs" have all you need.

> The Neverwinter East Road runs from the city's north gate to the Neverwinter River. Bandits, goblins and wolves roam along it.

Write "What lives in the open there" the way people talk: `wolf` is "wolves". If it's a town, leave the animals out.

## Good and bad

Sheet: *Says: Farming, mostly. Though to be perfectly honest, there hasn't been much of that since this area became so dangerous.*

| Fact | |
|---|---|
| Gerrol farms near Highcliff, though the roads are too dangerous for much of it now. | Good |
| Gerrol is a wealthy farmer who grows wheat. | Bad. Nothing says wealthy or wheat |
| He hasn't farmed much lately. | Bad. Who, and where? |
| Gerrol will pay you 200 gold for the hobgoblin chief's head. | Bad. That's a quest reward |
| Gerrol is a kind, hardworking man with a heart of gold. | Bad. That's your opinion, and it helps nobody |

## When your answer comes back

If something is wrong, you get a list. Fix only what it names, keep the rest the same, and answer with the whole JSON again. If a name or a number "isn't in THE GAME", take it out. Don't look for another way to keep it.

## Checklist

- Every name in TO COVER is an `about` or in `skipped`.
- Every fact says who or what, and where.
- Every `game` is copied letter for letter.
- Nothing is there that the sheet doesn't say.
- Nothing gives a quest away.
- The answer is JSON and nothing else.
