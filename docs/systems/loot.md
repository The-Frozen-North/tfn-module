# Loot

How items and gold get from the staging chests into a player's hands. Merchant stock and item blueprints are in [merchants-and-items.md](merchants-and-items.md). XP and the gold formulas for quests are in [xp-and-gold.md](xp-and-gold.md).

ACR below means area CR: the `cr` int on the area, copied to `area_cr` on creatures and placeables.

## Where things live

| File | What it does |
|---|---|
| [inc_treasure](../../src/nss/inc_treasure.nss) | Tier thresholds, `GetItemTier`, `InitializeItem`, staging lookups |
| [inc_lootselect](../../src/nss/inc_lootselect.nss) | Picks an item: type, tier, rarity, uniqueness |
| [inc_loot](../../src/nss/inc_loot.nss) | Gold, quantity, animal loot, personal loot, startup value simulation |
| [inc_lootowing](../../src/nss/inc_lootowing.nss) | Decides which party member gets an item |
| [party_credit](../../src/nss/party_credit.nss) | Runs on a kill or an opened treasure. Hands out loot, XP, keys and quest items |
| [seed_treasure](../../src/nss/seed_treasure.nss) | Builds the treasure database |
| [treas_init](../../src/nss/treas_init.nss), [treas_fopen](../../src/nss/treas_fopen.nss), [treas_death](../../src/nss/treas_death.nss) | Treasure placeable setup, first open, bashed |
| [area_init](../../src/nss/area_init.nss), [area_refresh](../../src/nss/area_refresh.nss) | Record treasure spots, then respawn a random subset |
| [ai_onspawn](../../src/nss/ai_onspawn.nss), [ai_ondeath](../../src/nss/ai_ondeath.nss) | Creature setup and the call into `party_credit` |

## The path of a drop

1. A seeding server sorts every item into staging chests and saves them to the `treasures` campaign database.
2. A normal server loads those chests into the `_TREASURE_STAGING` area at startup and sets the module int `treasure_ready`.
3. A creature dies or a treasure is opened, and `party_credit` runs on it.
4. `party_credit` rolls whether there is loot and how many items.
5. For each item, `SelectLootItemForLootSource` picks a loot type and tier, then rarity and uniqueness where the type has them, and returns an item from the matching chest.
6. `DeterminePartyMemberThatGetsItem` picks who it goes to.
7. The item is copied into that player's personal loot container and `InitializeItem` runs on the copy.

`SelectLootItemCustom` returns nothing if `treasure_ready` isn't 1, or if `treasure_tainted` is 1. Opening a staging container by hand taints it ([treas_taint](../../src/nss/treas_taint.nss)), and loot stays off until a restart.

## Tiers

`GetItemTier` works from the item's identified gold value.

| Tier | Value from | Tier | Value from |
|---|---|---|---|
| 1 | 0 | 4 | 7000 |
| 2 | 175 (scrolls 500) | 5 | 16000 |
| 3 | 2000 | 6 (never drops) | over 22000 |

The value is multiplied before the comparison: scrolls ×6, wands and rods ×2, resrefs containing `misc` ×5 (large boxes excepted).

After that come the adjustments:

- A tier 1 item that is unidentified by default goes to tier 2. Scrolls are skipped.
- A name starting with "High Quality" or "Composite" and no enchantment gives tier 2.
- +3 gloves and bracers are tier 5.
- Tower shields, full plate: +1 is tier 4, +2 is tier 5. Half plate +1 is tier 4.
- For non-unique items, "+1", "+2" or "+3" in the name bumps an item sitting in tier 2, 3 or 4 up by one.

## Staging chests

The tag is `_<Type><Rarity>T<tier><NonUnique>`. Rarity and `NonUnique` are left off when they don't apply.

- `_MeleeCommonT3NonUnique`: common tier 3 generic melee weapons
- `_ArmorRareT5`: rare tier 5 unique armor
- `_PotionsT2`: tier 2 potions

Types are `Melee`, `Range`, `Armor`, `Apparel`, `Scrolls`, `Potions`, `Misc`, `MiscCons` and `Jewels`. Only the first four have rarities. Only melee, range, armor and potions have non-unique chests.

The chest description holds the item count, written at seeding by `CountItemsThroughTiers`. Selection rolls `Random(count)` and walks the inventory, so adding or removing items at runtime puts the count out of step.

There is a second set, `_BaseItem<n>T<tier>[AC<n>][NonUnique]`, used by [inc_rand_equip](../../src/nss/inc_rand_equip.nss) to dress NPCs.

### What counts as non-unique

An item is non-unique if its tag is `non_unique`, it has a local int `non_unique`, its resref starts with `nw_`, or its resref doesn't start with `armor`, `weapon` or `apparel`.

### Pool sizes

Counts in the committed [treasures.txt](../../seeded_database/treasures.txt), tiers 1 to 5. A dash means the chest doesn't exist.

| Chest | Unique | NonUnique |
|---|---|---|
| Melee common | - 35 43 46 21 | 10 10 10 10 10 |
| Melee uncommon | - 16 35 36 26 | 8 11 9 9 9 |
| Melee rare | - 23 31 31 15 | 10 14 12 12 12 |
| Range common | - 5 14 9 9 | 3 3 4 4 4 |
| Range uncommon | - 4 12 9 9 | 3 3 4 4 4 |
| Range rare | - 2 7 10 5 | 3 1 3 3 3 |
| Armor common | 6 9 20 19 10 | 3 - 3 3 2 |
| Armor uncommon | - 1 11 18 18 | 5 1 6 6 5 |
| Armor rare | - 15 10 29 26 | - 5 2 6 6 |
| Apparel common | - 46 53 31 8 | none |
| Apparel uncommon | - 13 12 12 3 | none |
| Apparel rare | - 6 9 9 2 | none |
| Scrolls | 46 52 77 52 23 | none |
| Potions | 4 5 16 4 3 | 1 1 1 1 1 |
| Misc | 42 39 23 19 15 | none |
| MiscCons | 8 19 18 13 10 | none |
| Jewels | 4 4 5 3 3 | none |

A missing unique chest falls back to its non-unique version. Nothing falls back the other way, so these rolls give no item:

| Roll | How often it comes up empty |
|---|---|
| Apparel tier 1 | always |
| Armor tier 1 | 25% (rare has no chest at all) |
| Armor tier 2 | 21% (common, when the uniqueness roll says non-unique) |

The percentages use the default rarity and 50% unique odds.

## Picking an item

### Type

Weights from `GetStandardLootTypeWeights`, out of 45.

| Type | Weight | Bit | Type | Weight | Bit |
|---|---|---|---|---|---|
| Potion | 12 | 8 | Range | 4 | 32 |
| Jewel | 7 | 256 | Apparel | 4 | 128 |
| Scroll | 6 | 4 | Misc | 3 | 2 |
| Melee | 5 | 16 | Armor | 2 | 64 |
| | | | MiscCons | 2 | 1 |

Useful masks: `LOOT_TYPE_ANY` 511, `LOOT_TYPE_EQUIPPABLE` 240, `LOOT_TYPE_CONSUMABLE` 13.

### Tier

`GetTierWeight` does this, with `atan` in degrees:

```
base   = 2000                      for tier 1
         (200, 100, 50, 20) * ACR  for tiers 2 to 5
mid    = 1, 1, 7, 10, 13           for tiers 1 to 5
raw    = base * max(0, (68 + atan((ACR - mid) * 0.6)) / 158)
weight = raw ^ (1 + modifier) * 1000
```

Tier 3 first shows up at ACR 3, tier 4 at 6 and tier 5 at 9. ACR 0 gives tier 1 only.

The modifiers add up. Below zero flattens the odds in favour of high tiers, above zero does the opposite.

| Source | Modifier |
|---|---|
| Boss | -0.7 |
| Semiboss (if not a boss) | -0.4 |
| Placeable `treasure` low / medium / high (if neither) | +0.4 / 0 / -0.2 |
| Potion | -0.3 |
| Scroll, MiscCons | -0.2 |

A `rare` creature gets no tier bonus. It only gets more items and gold.

Computed odds in percent, tiers 1 to 5, for types without their own modifier:

| ACR | Normal creature or medium treasure | Low treasure | High treasure | Semiboss | Boss |
|---|---|---|---|---|---|
| 1 | 91 / 9 / 0 / 0 / 0 | 96 / 4 / 0 / 0 / 0 | 86 / 14 / 0 / 0 / 0 | 80 / 20 / 0 / 0 / 0 | 67 / 33 / 0 / 0 / 0 |
| 3 | 77 / 23 / 0.1 / 0 / 0 | 84 / 16 / 0 / 0 / 0 | 72 / 28 / 0.2 / 0 / 0 | 67 / 32 / 1 / 0 / 0 | 55 / 38 / 7 / 0 / 0 |
| 5 | 65 / 33 / 2 / 0 / 0 | 72 / 27 / 0.6 / 0 / 0 | 61 / 35 / 4 / 0 / 0 | 56 / 37 / 7 / 0 / 0 | 46 / 37 / 17 / 0 / 0 |
| 7 | 53 / 37 / 9 / 0.5 / 0 | 59 / 36 / 5 / 0.1 / 0 | 50 / 37 / 12 / 1 / 0 | 45 / 37 / 16 / 3 / 0 | 37 / 33 / 22 / 9 / 0 |
| 9 | 43 / 39 / 16 / 3 / 0 | 47 / 41 / 11 / 0.9 / 0 | 41 / 37 / 18 / 4 / 0.1 | 37 / 35 / 20 / 7 / 0.3 | 31 / 30 / 23 / 13 / 3 |
| 12 | 33 / 40 / 19 / 8 / 1 | 35 / 45 / 16 / 5 / 0.3 | 32 / 37 / 20 / 10 / 2 | 30 / 33 / 21 / 13 / 4 | 26 / 27 / 22 / 17 / 9 |
| 15 | 27 / 41 / 20 / 9 / 3 | 27 / 48 / 17 / 6 / 1 | 27 / 37 / 21 / 11 / 5 | 26 / 33 / 21 / 14 / 7 | 23 / 26 / 21 / 17 / 12 |

Low treasure in the game does worse than its column, because its ACR is also cut (see "Known problems").

### Rarity and uniqueness

Rarity applies to melee, range, armor and apparel. All four use 42 / 33 / 25 for common / uncommon / rare. The code means weapons to use 37 / 33 / 30, but `GetStandardLootRarityWeights` tests `nLootType & (A+B) > 0`, and `>` binds tighter than `&`. The test ends up as `nLootType & 1`, so only MiscCons gets the weapon weights, and it has no rarities.

Unique against non-unique is 50 / 50 (`UNIQUE_ITEM_CHANCE`).

### Which function to call

| Function | Use it for |
|---|---|
| `SelectLootItemForLootSource` | You have a creature or placeable. Reads boss, treasure and ACR from it |
| `SelectLootItemFromACR` | No source, but you know the ACR |
| `SelectLootItemFixedTier` | You want a set tier |
| `...EqualLootTypeOdds` versions | Same, with every allowed type equally likely (pawnshops) |
| `SelectLootItemCustom` | You supply all the weights |

Pass a valid target inventory to get an initialised copy. Pass `OBJECT_INVALID` and you get the staging item itself. Never move, edit or destroy that one. Copy it with `CopyTierItemFromStaging`.

That copy step also sets ammo stacks (1 for magical ammo, 1 to 45 for mundane), rolls wand and rod charges, and runs `InitializeItem`.

## How many items

A creature first rolls for treasure at all:

```
chance = min(100, 30 * 2 ^ ((cr - area_cr) / 2))
```

`half_loot` halves it. Bosses, semibosses, rares and placeables are always 100. A failed roll means no items, and normally no gold.

Then one d100 decides the count from thresholds 5 / 15 / 35, times the quantity multiplier.

| Source | Three | Two | One | None |
|---|---|---|---|---|
| Creature, low treasure (×1) | 5% | 10% | 20% | 65% |
| Medium treasure (×1.75) | 8% | 18% | 35% | 39% |
| High treasure (×3) | 15% | 30% | 55% | 0% |

- Bosses always give 3.
- Rares give at least 2, semibosses at least 1.
- Bashing a treasure open multiplies the thresholds by 0.6.

Treasure maps are a separate roll (`RollForTreasureMap` in [inc_treasuremap](../../src/nss/inc_treasuremap.nss)): 0.4%, ×25 for bosses, ×10 for semibosses, none from low treasure. The area float `treasuremap_multiplier` scales it.

## Gold

`DetermineGoldFromCR` gives `3 + d3(cr)` with a minimum CR of 1, and a 10% chance to double. The average is `(3 + 2 * cr) * 1.1`. It uses ACR. Bosses multiply by 5, semibosses and rares by 3.

Gold is split evenly across players and henchmen. A henchman's share disappears.

## Animals

Magical beasts, animals, vermin and beasts take a different route in `party_credit` and `GenerateAnimalLoot`:

- Smaller than medium gives nothing.
- Otherwise they drop a hide, pelt, carapace or skin worth `size * mult * (maxHP + 4 * HD + 3 * BAB)`, with a 50% chance of a second one.
- No gold, but they still roll for normal items.

The locals `animal_loot` and `no_animal_loot` force this on or off. Nothing in the module uses either right now.

## Boss first kill

The first time a character kills a given boss or semiboss, they get an extra equippable item at a set tier. It's tracked per character as `looted_<resref>`. `GetFirstBossKillGuaranteedLootTier` picks the tier. A semiboss uses 0.7 × ACR, rounded.

| ACR | Tier | ACR | Tier |
|---|---|---|---|
| under 3 | 2 | 9 | 70% 4, else 3 |
| 3 | 15% 3, else 2 | 10 | 5% 5, else 4 |
| 4 | 50% 3, else 2 | 11 | 15% 5, else 4 |
| 5 | 80% 3, else 2 | 12 | 40% 5, else 4 |
| 6 | 10% 4, else 3 | 13 | 80% 5, else 4 |
| 7 | 25% 4, else 3 | 14+ | 5 |
| 8 | 50% 4, else 3 | | |

The flag is only set if an item was created, so an empty pool leaves the bonus for the next kill.

## Who gets it

There are no need or greed rolls. Each party member (henchmen included) starts with 1000 points in `DeterminePartyMemberThatGetsItem`. Members who have received more value than the others lose points to them, and a weighted roll picks the winner. Debts are saved, so it evens out across sessions. The formula is in `inc_lootowing`. The numbers in that file's header comment are out of date.

Henchmen keep potions. Other items they win go to the store linked by their `merchant` local object.

`party_credit` needs a player within 40 m. It sets `no_credit` first and quits if that was already set, so it runs once per object.

### Personal loot

Each player gets their own `_loot_personal` container, placed 100 m under the source and found through `personal_loot_<cdkey>` on the source object. `OpenPersonalLoot` pays the gold and opens the window. Everything goes away after 600 seconds (`LOOT_DESTRUCTION_TIME`).

Creatures drop a `_loot_container` bag as the thing to click. Treasures act as their own.

## Treasure placeables

Any placeable whose resref starts with `treas_` is picked up by `area_init`, which saves its resref, position and facing on the area and deletes it. `area_refresh` then spawns a random selection until it has spent the area's `target_placeable_gold`.

- Placeables with `keep` = 1 always spawn and their value comes out of the budget first.
- One with neither `treasure` nor `keep` never spawns.
- The budget is `(low + med + high value at this ACR) * (width * height + 60) / 60`, times 0.3 if the area has `horse`.
- The value of each tier comes from `CalculatePlaceableLootValues`, a simulation run at startup.

Respawned treasures are created from the **blueprint**. Variables you set on a single placed instance in the toolset are lost. If a treasure needs its own settings, give it its own `.utp`.

## Local variables

On creatures:

| Variable | Type | Effect |
|---|---|---|
| `boss`, `semiboss`, `rare` | int | See above. Also affects XP |
| `half_loot` | int | Halves the treasure chance |
| `no_credit` | int | No loot and no XP |
| `ambush` | int | No loot, XP divided by 3. Set on rest ambushes |
| `quest_item` + `quest1` | string | Item resref and the quest it belongs to. Every eligible player gets one |
| `no_potion` | int | No random cure potion on spawn |
| `area_cr` | int | Set by `ai_onspawn` from the area |

On treasure placeables:

| Variable | Type | Effect |
|---|---|---|
| `treasure` | string | `low`, `medium` or `high` |
| `keep` | int | Always spawns |
| `boss`, `semiboss` | int | As for creatures |
| `locked`, `trapped` | int | Can roll a lock or trap |
| `strength_required` | int | Heavy lid, uses `treas_locked_str` |
| `quantity_mult`, `quality_mult` | float | Override the item count and ACR multipliers |
| `area_cr` | int | Kept if already set before `treas_init` runs |
| `key_item` | string | Resref of a key for each player who doesn't have it |
| `quest_item` + `quest1` | string | As for creatures |
| `scale` | float | Visual size |

On areas: `cr`, `horse`, `unlocked` (no locks), `increased_door_dc`, `treasuremap_multiplier`.

On items: `tfn_item_name` (which staged item this one stands in for), `non_unique`, `identified`, `creature_drop_only`, `is_key`, `nokeybag`.

## Keys

A creature carrying a key (base item key, or local int `is_key`) always leaves a container, and each player without that key gets a copy. When a key is acquired, [on_item_acq](../../src/nss/on_item_acq.nss) turns it into a keybag entry: `haskeytag_<tag>` in the player's database. Set `nokeybag` on a key to keep it as a real item.

## Stealing

[pptreas_open](../../src/nss/pptreas_open.nss) and [pptreas_disturb](../../src/nss/pptreas_disturb.nss) run containers players can steal from. Items are flagged `stolen`. Taking one makes a pick pocket check against the Spot of nearby NPCs. Creatures get pickpocket gold and items in `ai_onspawn`, plus extras from [spawn_pickpocket](../../src/nss/spawn_pickpocket.nss).

## Seeding

A server with `SEED` in its name rebuilds the database through `SeedMonitor` in [on_mod_load](../../src/nss/on_mod_load.nss), then shuts down. Seeding in the [control panel](../building-and-deploying.md#control-panel-windows-and-macos) wraps it and dumps the results into `seeded_database/*.txt`, which get committed. On Linux it's [linux_run_server_dev_seed.sh](../../linux_run_server_dev_seed.sh). The later stages take hours, going by the comments in the code.

A normal server won't start without finished `spawns` and `treasures` databases. It sets a random password and shuts down after 60 seconds.

What `seed_treasure` does:

1. Destroys the old database and makes empty chests.
2. Copies mundane gear from the `_MeleeSeed`, `_RangeSeed` and `_ArmorSeed` chests in the toolset.
3. Tries blueprints numbered 1 to 499 for each of armor, weapon, apparel and misc.
4. Adds `potion1` to `potion89`, scrolls, traps, poisons, jewels and manuals.
5. Generates High Quality, Composite, Cold Iron, Blessed and +1 to +3 versions of mundane gear.
6. Sorts it all with `DistributeTreasureToStores`, counts it, and saves it.

Rarity comes from the base item: belts, boots, bracers, cloaks and gloves are common, rings uncommon, amulets rare. Armor AC 1 to 2 is common, 3 to 5 uncommon, 0 and 6 to 8 rare. Small shields and helmets are common, large shields uncommon, tower shields rare. Weapons go by a base item list in the script.

## Add a loot source

A creature:

1. Give it the standard AI scripts so `ai_onspawn` and `ai_ondeath` run.
2. Check that the area has a `cr` int.
3. Set `boss`, `semiboss` or `half_loot` if it needs one.

A treasure:

1. Copy a `treas_*.utp.json` in `src/utp`, and keep the `treas_` prefix.
2. Set `treasure`, and `keep` if it must always be there. Put every variable on the blueprint.
3. Place more spots than you want filled. The area picks from them.
4. On a dev server, run `dev_listloot` or `dev_arealootval` in the area.

From a script: create the placeable, set its variables, then run `treas_init` on it. [death_maker](../../src/nss/death_maker.nss) does this for the Maker's chests.

For a one-off reward, call `SelectLootItemFixedTier(oTarget, 3, LOOT_TYPE_ARMOR)` and handle an invalid return.

## Debug tools

Run these as DM scripts. Except where noted they're meant for a dev server (`DEV` in the name) and a developer account.

| Script | Shows |
|---|---|
| [dev_arealootval](../../src/nss/dev_arealootval.nss) | Estimated loot value of the current area |
| [dev_allarealoot](../../src/nss/dev_allarealoot.nss) | The same for all areas. Feed the log to [areavaluestocsv.py](../../tools/areavaluestocsv.py) |
| [dev_listloot](../../src/nss/dev_listloot.nss) | Loot sources in the area |
| [dev_lootvortex](../../src/nss/dev_lootvortex.nss) | Kills everything in the area, brings you the loot, and reports its gold value and your XP gain |
| [dev_chestvalue](../../src/nss/dev_chestvalue.nss) | Average item value in each staging chest |
| [dev_refresh](../../src/nss/dev_refresh.nss) | Forces an area refresh. Works on a normal server too, for developers |

[test_loot](../../tests/engine/nss/test_loot.nss) covers tier bits, weights, gold range and empty pools. [balance_constants.json](../../tests/golden/balance_constants.json) snapshots the constants, so a balance change needs `--update-golden`.

## Known problems

Found by reading the source unless noted. Check before you rely on any of these, and check with the maintainers before you "fix" balance.

- Equipped items never drop from kills. `SelectLootItemCustom` only returns the equipped item when it has a target inventory, and `party_credit` passes `OBJECT_INVALID`. It falls through to a random item. Before the loot refactor the equipped item was returned directly.
- Low treasure is penalised twice. `treas_init` uses the exponent constant 0.4 as an ACR multiplier too, so a low treasure at ACR 10 rolls as ACR 4.
- `DeterminePartyMemberThatGetsItem` picks nobody when the roll equals the total, so about 1 item in 1000 is lost when solo.
- The debug estimate in `party_credit` uses 15% for a single item where the real figure is 20%, and skips the semiboss and rare minimums. Startup placeable values come from the same code and run low.
- Weapon rarity weights are never used (see "Rarity and uniqueness"). `test_loot` marks this as a known bug.
