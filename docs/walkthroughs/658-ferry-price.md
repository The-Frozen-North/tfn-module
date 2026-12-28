# Walkthrough: issue #658, ferry price

An investigation that ends with "already fixed". Many old issues end this way, so it's worth checking early. Written in December 2026 against commit `5877e47`.

## The issue

> **Neverwinter ferry gold taken is not consistent with dialogue**
> 55 gold was described, 50 was taken.
> 45 gold was described, 60 was taken (after bluff failure i think)

Opened 2023-06-18, no comments.

## 1. Say what's wrong for players

"The ferryman quotes one price and takes a different amount."

## 2. Find the conversation

```
python tools/lookup.py text "hire a ferry"
```

```
  src/dlg/ferryman.dlg.json R0 Text: I don't want to hire a ferry right now.
```

The player statistics window also calls them "Neverwinter Ferries", which confirms this is the one.

## 3. Read the price lines

```
python tools/lookup.py dlg ferryman --start E15 --depth 3
```

```
E15 NPC: Sure. The trip will cost you <CUSTOM4950> gold pieces.
   if dlg_ferry_chkc:
   R17 PC : Of course. Here's the gold.   [does dlg_ferry_tele(target=FERRY_CORE)]
      E18 NPC: You just enjoy the fresh air and leave the rowing to me.
   if dlg_ferry_chkp:
   R16 PC : <StartCheck>[Persuade]</Start> Will you settle for <CUSTOM4951>?   [does dlg_ferry_init]
      if dlg_ferry_pers(target=FERRY_CORE):
      E17 NPC: <StartCheck>[Success]</Start> I guess I can't argue with that. Alright, hop on board.
      E16 NPC: <StartCheck>[Failure]</Start> You think I do this for my health? <CUSTOM4950> gold pieces and that's final.
         if dlg_ferry_chkc:
         -> R17 (shown above)
         ...
```

So the quoted prices are custom tokens 4950 and 4951. Gold is taken in two places: `dlg_ferry_tele` (paying full price) and `dlg_ferry_pers` (a successful persuade). The "bluff failure" in the issue is the failed persuade, line E16.

## 4. Compare what's shown with what's taken

```
python tools/lookup.py func CTOKEN_FERRY_COST
```

shows `dlg_ferry_init` sets the tokens. Read it, and the two scripts that take gold:

| Script | Works out | With |
|---|---|---|
| `dlg_ferry_init` | Token 4950, the full price | `CharismaDiscountedGold(oPC, cost)` |
| `dlg_ferry_init` | Token 4951, the persuade price | `CharismaModifiedPersuadeGold(oPC, cost)` |
| `dlg_ferry_tele` | Gold taken at full price | `CharismaDiscountedGold(oPC, cost)` |
| `dlg_ferry_pers` | Gold taken after a persuade | `CharismaModifiedPersuadeGold(oPC, cost)` |

Each price is taken with the same function that showed it. After a failed persuade, E16 shows token 4950 again, and paying goes through `dlg_ferry_tele`, which matches. The code as it is now doesn't have the bug.

## 5. Check the history

```
git log --format="%h %ad %an %s" --date=short -- src/nss/dlg_ferry_tele.nss src/nss/dlg_ferry_init.nss src/nss/dlg_ferry_pers.nss
```

```
4cdfc06e 2023-09-22 b5635 moved party function into a shared library, ...
2fc7a9f2 2023-08-10 Logg-y Fix ferry prices, fix overwritten seeded dbs
...
5df2d71c 2023-07-09 b5635 associates are now jumped with the player when taking ferries, neverwinter ferry cost halved, ...
```

```
git show 2fc7a9f2 -- src/nss/dlg_ferry_tele.nss
```

```diff
-    int nCost = CharismaModifiedGold(oPC, GetLocalInt(OBJECT_SELF, "cost"));
+    int nCost = CharismaDiscountedGold(oPC, GetLocalInt(OBJECT_SELF, "cost"));
```

That's the bug. Before August 2023 the ferry showed the price with Charisma counted as a discount and charged it with Charisma counted as a bonus ([xp-and-gold.md](../systems/xp-and-gold.md#gold-and-charisma) explains the two). A character with low Charisma was shown more than they paid, and one with high Charisma less, which fits both examples in the issue. The prices in the issue are also from before ferry costs were halved in July 2023.

## 6. How sure is that?

[verification.md](../verification.md) asks what was actually checked:

- Verified by reading: each price is shown and taken with the same function, in the four scripts above, at commit `5877e47`.
- Verified by history: `2fc7a9f2` changed the function that takes the full price, and the issue's numbers fit the old code.
- Not verified on a server: the prices come from conversation scripts, and the engine tests' fake players can't hold a conversation.

So the in-game check goes in the comment for the maintainer:

1. On the dev server, make a character with Charisma 8 and another with Charisma 16, each with 100 gold.
2. With each, ask a ferryman for a trip and note the price he quotes.
3. Pay, and check the gold that was taken equals the quote.
4. Try the persuade line once with each, and check the same.

## 7. Conclusion

Fixed by `2fc7a9f2` on 2023-08-10, as far as the code shows. Suggest closing the issue with a comment pointing at that commit and the in-game steps above. Closing is the maintainer's call, so suggest it rather than doing it.

## 8. Things found on the way

Looking at the ship captains, who work the same way, turned up two other things. Report them separately rather than fixing them inside this issue:

- `GetShipCostPersuade` in `inc_ship.nss` calls `CharismaModifiedPersuadeGold` on a price that `GetShipCost` has already discounted for Charisma, so a persuaded ship fare counts Charisma twice. The ferry counts it once. Shown and charged prices still match, so it's a balance question, not a display bug.
- In `allendry.dlg.json`, the persuade success line for the Port Llast trip (E10) says "The Midnight Rose departs for Highcliff!". Found with `python tools/lookup.py text "Midnight Rose"`.

## What made this quick

- Starting from text in the issue and searching for it.
- Printing only the branch of the conversation that matters.
- Putting "shown" and "taken" side by side before reading anything else.
- Checking `git log` once the code looked right.
