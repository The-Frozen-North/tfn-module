# XP and gold

Numbers marked "tested" are checked by [test_xp](../../tests/engine/nss/test_xp.nss) or [test_gold](../../tests/engine/nss/test_gold.nss). The rest comes from reading the source. Loot gold is in [loot.md](loot.md).

| File | What it does |
|---|---|
| [inc_xp](../../src/nss/inc_xp.nss) | Kill and quest formulas, `GiveXPToPC` |
| [inc_party](../../src/nss/inc_party.nss) | `SetPartyData`: who counts as the party |
| [inc_restxp](../../src/nss/inc_restxp.nss) | Rested XP |
| [inc_gold](../../src/nss/inc_gold.nss) | Charisma pricing and rounding |
| [inc_quest](../../src/nss/inc_quest.nss) | `AdvanceQuest`, which reads quest rewards. See [quests.md](quests.md) |
| [inc_penalty](../../src/nss/inc_penalty.nss) | Respawn losses |

## Always go through GiveXPToPC

`GiveXPToPC` applies the bonuses, keeps fractions and updates rested XP. Calling `SetXP` yourself skips all of it. The respawn penalty does that on purpose.

What it does, in order:

1. Dead players get nothing, unless it's quest XP.
2. Multiplies by the bonus: favored class plus 1% per point of Wisdom over 10 (minus 1% per point under). The total is capped at 1.5.
3. Adds rested XP.
4. Cuts to two decimals, adds the saved remainder, and pays out whole points. The rest goes to `xp_remainder` in the player's database.

| Race | Favored class bonus (1.2) |
|---|---|
| Dwarf | Fighter |
| Elf, gnome | Wizard |
| Halfling | Rogue |
| Half-orc | Barbarian |
| Human, half-elf | 1.2 with three classes, 1.1 with two |

`BASE_RACE` can override the race. Wisdom 20 turns 100 XP into 110 (tested).

## Kill XP

`GetPartyXPValue` works out one value and every player in range gets it.

```
xp = 10
if cr >= level: xp *= 2 ^ ((cr - level) / 5)
if cr <  level: xp *= 2 ^ ((cr - level) / 2)
boss *3, semiboss or rare *2, spellcaster *1.25
cap at 20
rest ambush: / 3
party: * 5 / (4 + party size), never above 1
minimum 0.01
```

- The cap comes after the boss multiplier, so a boss is worth at most 20. `XP_MAX_BOSS` (50) is never used.
- "Spellcaster" means wizard or druid 1+, sorcerer or cleric 2+, or ranger 6+.
- Level is the highest in the party. The code has an average level setting, but it always gets replaced by the highest.

Tested values:

| Case | XP |
|---|---|
| Even fight, solo | 10 |
| Even fight, two players | 8.33 |
| Even fight, rest ambush | 3.33 |
| CR 5 against a level 7 party | 5 |
| CR 5 against a level 1 party | 17.41 |
| CR 5 semiboss against level 7 | 10 |
| CR 5 boss against level 7 | 15 |
| CR 5 boss against level 5 | 20, the cap |

### Party

- Range is 40 m from the kill (`SetPartyData`).
- Henchmen and summons count toward party size and level.
- Dominated creatures, familiars, animal companions and anything with `no_xp_penalty` don't count.
- Dead players still count toward size.

### Per player cuts

If a player already got XP from that creature for stealth, their kill XP drops by 50%. For skill XP such as pickpocketing it drops by 25%.

### Creature variables

| Variable | Effect |
|---|---|
| `boss`, `semiboss`, `rare` | Multipliers above |
| `no_xp` | Worth 0. Nothing in the module sets it right now |
| `no_credit` | `party_credit` never runs, so no XP or loot |
| `no_xp_penalty` | On a henchman: doesn't count toward the party |
| `ambush` | Divides by 3 |

## Quest XP

`GiveQuestXPToPC` takes a tier and a quest level.

```
xp = tier value * (1 + 0.1 * quest level) * level modifier
bluff: * 0.5
```

| Tier | Value |
|---|---|
| 1 | 50 |
| 2 | 100 |
| 3 | 200 |
| 4 | 400 |

The level modifier is +10% for each level the player is under the quest, and -20% for each level over, held between 0.2 and 1.5. A tier or level of 0 gives nothing.

| Case (tested) | XP |
|---|---|
| Tier 1 / 2 / 3 / 4, quest level 1, level 1 player | 55 / 110 / 220 / 440 |
| Tier 2, quest level 5, level 1 player | 210 |
| Tier 3, quest level 12, level 1 player (modifier stops at 1.5) | 660 |
| Tier 4, quest level 1, player at 10000 XP | 88 |
| Tier 2, quest level 1, bluffed | 55 |

Set these on the NPC or object that runs `AdvanceQuest`, where N is the quest slot:

| Variable | Type |
|---|---|
| `questN_reward_xp_tier` | int, 1 to 4 |
| `questN_reward_xp_level` | int |
| `questN_reward_gold` | int |
| `questN_reward_item` | string, resref |

Bluffing halves the XP only. Gold stays the same.

## Other sources

| Source | Amount | Where |
|---|---|---|
| Dialogue skill check | DC / 2.5, between 3 and 16, once per NPC per 30 minutes | `inc_xp` |
| Unlocking | DC / 3, max 14 | `inc_xp` |
| Disarming a trap | min(DC, 50) / 9 | [on_trap_disarm](../../src/nss/on_trap_disarm.nss) |
| Sneaking past an unaware enemy within 10 m | 50% of its kill XP | [on_mod_heartb](../../src/nss/on_mod_heartb.nss) |
| Pickpocketing | 25% of its kill XP | [on_item_acq](../../src/nss/on_item_acq.nss) |
| Petting / feeding a cat or dog | 1 / 3 | `dlg_pet_cat`, `dlg_pet_dog`, `dlg_feed` |
| Animal empathy | None, commented out | [on_pc_skilla](../../src/nss/on_pc_skilla.nss) |

## Rested XP

- Doubles kill XP and the small sources above until the pool runs out. Quest XP doesn't use it.
- The pool holds `700 + 130 * level` (830 at level 1, tested).
- It fills in 24 hours online in an area with `restxp` or in your own house. Offline time counts at 7.5%.
- Resting in your own house adds 4%, 8% or 12% of the cap depending on house price (6000 / 15000 / 40000), once every 6 hours. The comment in the file says 1 / 2 / 3%, which is out of date.

## Levels and respawning

Level N starts at `N * (N - 1) / 2 * 1000` XP.

`GetXPOnRespawn` takes 30 XP per level and never drops you a level. Under 3000 XP there's no penalty. `GetGoldLossOnRespawn` takes 10 + 1/30 of your worth (gold plus a cut of item value), up to 75 gold per level, and never more than your worth.

## Gold and Charisma

These cover quest gold and prices in dialogue. Store prices work differently, see [merchants-and-items.md](merchants-and-items.md).

| Function | Use for | Effect |
|---|---|---|
| `CharismaModifiedGold` | Paying the player | +2% per point of Charisma over 10, -2% per point under |
| `CharismaDiscountedGold` | Charging the player | -2% per point over 10, +2% per point under |

Both stop at 30%. A successful persuade multiplies the cost by 0.66. Results round down: under 10 as is, under 100 to the nearest 5, under 1000 to 10, above that to 50.

Tested, starting from 200:

| Charisma | Earned | Cost | Cost after persuade |
|---|---|---|---|
| 6 | 180 | | |
| 20 | 240 | 160 | 100 |
| 40 | 260 | 140 | |

Persuade rounds twice, so the result can be lower than you'd work out by hand.

When a dialogue has a price, call the same function in the condition, the shown text and the script that takes the gold. DM gold and XP grants over 500 are blocked for non-developers by [dm_chk_limit](../../src/nss/dm_chk_limit.nss).

## Change something here

1. Edit the constant in the include. Every script that includes it needs a recompile.
2. Update the expected numbers in `test_xp` or `test_gold`.
3. Run pytest with `--update-golden` if [balance_constants.json](../../tests/golden/balance_constants.json) changed, and look at the diff.
4. For kill XP, run [dev_xpvalues](../../src/nss/dev_xpvalues.nss) on a dev server. It logs a CSV of XP per area for levels 2 to 12.

## Known problems

- `GetPartyXPValue` takes an `fMultiplier` argument, but a local variable with the same name hides it. Passing it does nothing.
- `XP_MAX_BOSS`, `XP_NOPC`, `PARTY_GAP_MAX` and `PERSUADE_BONUS_MODIFIER` aren't used anywhere. Changing them does nothing.
