# Walkthrough: issue #846, Bless Weapon damage

A balance change to a spell, done the way [workflow.md](../workflow.md) describes and verified as [verification.md](../verification.md) requires. Written in December 2026 against commit `5877e47`. The change itself isn't committed; this page shows how to make and verify it, with real output.

## The issue

> **Nerf blessed weapon divine damage down to 1d6**
> (no description)

## 1. Say what changes for players

"Bless Weapon gives a weapon 1d6 divine damage against undead, instead of 2d6."

The words could also mean items called "blessed". Check:

```
python tools/lookup.py text blessed
```

Only dialogue lines come back, no item names. So the issue is about the Bless Weapon spell. Say in the pull request that you read it that way.

## 2. Sort it

A number in one script: go ahead. It's combat, so nothing tests it, and the maintainer checks it in game ([spells-and-combat.md](../systems/spells-and-combat.md)).

## 3. Is it done already?

```
git log --format="%h %ad %an %s" --date=short -- src/nss/x2_s0_blssweap.nss
```

No commit since the issue (November 2024) touches it, and there's no open pull request for it.

## 4. Find the script

```
grep -n "SPELL_BLESS_WEAPON" nwn-base-scripts/nwscript.nss
```

```
1415:int SPELL_BLESS_WEAPON                      = 537;
```

```
python tools/lookup.py script x2_s0_blssweap
```

It exists in `src/nss`, so the module already has its own copy. The `x2_` prefix and the "Patch 1.72" note at the top say it came from the Community Patch ([vendored-code.md](../vendored-code.md)). Editing it is the normal way to change a spell here.

With the game installed, `python tools/lookup.py 2da spells 537` shows `ImpactScript` and confirms the name.

## 5. Read the code

The damage is in `AddBlessEffectToWeapon`, near the top of the file:

```c
    // Replace existing temporary anti undead boni
    IPSafeAddItemProperty(oMyWeapon, ItemPropertyDamageBonusVsRace(IP_CONST_RACIALTYPE_UNDEAD, IP_CONST_DAMAGETYPE_DIVINE, IP_CONST_DAMAGEBONUS_2d6), fDuration, X2_IP_ADDPROP_POLICY_REPLACE_EXISTING);
```

Check the constant you'll use exists:

```
grep -n "IP_CONST_DAMAGEBONUS_1d6\b" nwn-base-scripts/nwscript.nss
```

```
4619:int IP_CONST_DAMAGEBONUS_1d6                    = 7;
```

Is the function used anywhere else? `python tools/lookup.py func AddBlessEffectToWeapon` finds it in this file only, called for bolts and for melee weapons. Monsters also cast Bless Weapon (`inc_ai_combat.nss` buffs with it), so the change applies to them too. That's expected for a spell change.

## 6. Make the change

In `src/nss/x2_s0_blssweap.nss`:

```diff
-      grants a +2d6 damage divine to undead
+      grants a +1d6 damage divine to undead
```

```diff
-    IPSafeAddItemProperty(oMyWeapon, ItemPropertyDamageBonusVsRace(IP_CONST_RACIALTYPE_UNDEAD, IP_CONST_DAMAGETYPE_DIVINE, IP_CONST_DAMAGEBONUS_2d6), fDuration, X2_IP_ADDPROP_POLICY_REPLACE_EXISTING);
+    IPSafeAddItemProperty(oMyWeapon, ItemPropertyDamageBonusVsRace(IP_CONST_RACIALTYPE_UNDEAD, IP_CONST_DAMAGETYPE_DIVINE, IP_CONST_DAMAGEBONUS_1d6), fDuration, X2_IP_ADDPROP_POLICY_REPLACE_EXISTING);
```

The first one is the comment at the top of the file. Leave the rest of the file alone, including its old formatting.

## 7. The description players read

The spell's description still says 2d6. It's a line of the game's `dialog.tlk`, so it's replaced in [tlk_overrides.nss](../../src/nss/tlk_overrides.nss):

1. `python tools/lookup.py 2da spells 537` gives the `SpellDesc` line number.
2. `python tools/lookup.py tlk <that number>` gives today's text.
3. Copy the layout of the `// darkfire` block in `tlk_overrides.nss`: a comment with the spell's name, then `SetTlkOverride(<number>, "line\n" + "line\n" + ...);` with the text changed to 1d6.

Both commands need the game (`NWN_ROOT` in `.env`). Where it isn't installed, don't guess the number. Leave the description out and write in the pull request: "The spell description still says 2d6. I couldn't read spells.2da here. Can you give me the SpellDesc number, or add the override?"

## 8. Update the docs

Add a row to the table in [spells-and-combat.md](../systems/spells-and-combat.md#spells-that-differ-from-the-usual-rules):

```
| Bless Weapon | 1d6 divine damage against undead, down from 2d6 | [x2_s0_blssweap](../../src/nss/x2_s0_blssweap.nss) |
```

## 9. Verify

Every level from [verification.md](../verification.md), with the output each one gave. These are real runs from December 2026, with `--plain-image` because the session couldn't build the test image. With Docker Desktop, leave that flag off.

**Level 1, the diff.** `git diff` shows the two lines above and nothing else.

**Level 2, pytest.** `python -m pytest` ends with `passed`, no failures. The compile check built the changed script.

**Level 4 first: see the check fail.** [test_spells.nss](../../tests/engine/nss/test_spells.nss) already casts Bless Weapon on a longsword and reads what it added. Before touching the spell, change its expected value to the one you want:

```diff
-             IP_CONST_DAMAGEBONUS_2d6, "Bless Weapon adds 2d6 damage against undead");
+             IP_CONST_DAMAGEBONUS_1d6, "Bless Weapon adds 1d6 damage against undead");
```

and run it against the unchanged spell:

```
python tests/engine/run.py --plain-image test_spells
```

```
FAIL  test_spells: Bless Weapon adds 1d6 damage against undead -- got 10, expected 7

2 passed, 1 failed, 0 known bugs, 1 suites, 5 known script errors in the log
```

10 is `IP_CONST_DAMAGEBONUS_2d6`, 7 is `IP_CONST_DAMAGEBONUS_1d6`. So the check reads the real property, and it fails for the right reason.

**Level 4: see it pass.** Make the change from step 6 and run again. Don't pass `--no-pack`, since `src/` changed:

```
3 passed, 0 failed, 0 known bugs, 1 suites, 5 known script errors in the log
```

**Level 3, boot.** `python tests/engine/run.py --plain-image --boot`:

```
0 passed, 0 failed, 0 known bugs, 0 suites, 6 known script errors in the log
The module loaded, start-up finished, and the log has no new script errors.
```

**Level 5, in game.** The suite proves the property. It can't see the weapon's glow or the combat log, so these go in the pull request for the maintainer:

1. On the dev server, use a paladin who can cast Bless Weapon, or a scroll of it.
2. Cast it on a melee weapon and examine the weapon. Its divine damage bonus against undead should read 1d6.
3. Hit an undead creature and check that the divine damage in the combat log is 1 to 6.

The pull request stays a draft until someone has done them, or the maintainer says the suite is enough.

## 10. Pitfalls

From [pitfalls.md](../pitfalls.md): every name looked up, a vendored script edited on purpose, no saved names touched, nothing to reseed (the property is temporary), description handled or flagged.

## 11. Pull request

Branch `bless-weapon-1d6-846`, title "Bless Weapon: 1d6 divine damage to undead (#846)". The description says:

- Players: Bless Weapon now adds 1d6 divine damage against undead, down from 2d6. Monsters that cast it are affected too.
- Code: one constant in `x2_s0_blssweap`, the expected value in `test_spells`, and the docs table.
- Verification: the five lines from step 9, each marked Verified or Not verified.
- Needs: the in-game check above, and the description line if it wasn't done.
- Read the issue as the spell, not items called "blessed".
