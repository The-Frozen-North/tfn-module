# Merchants and items

Tiers, staging chests and seeding are in [loot.md](loot.md). Dialogue prices are in [xp-and-gold.md](xp-and-gold.md).

| File | What it does |
|---|---|
| [on_mod_load](../../src/nss/on_mod_load.nss) | Creates the stores at startup |
| [inc_merchant](../../src/nss/inc_merchant.nss) | Opening, prices, restocking, `CopyChest` |
| `mer_*.nss` | One stock script per merchant |
| `src/utm/merchantN.utm.json` | Store blueprints: markup, buy limits, fixed stock |
| [on_storesella](../../src/nss/on_storesella.nss) | Sends sold items on to a pawnshop |
| [mer_identify](../../src/nss/mer_identify.nss) | Plays the casting visual when a shop identifies something, and logs valuable items |
| [inc_itemupdate](../../src/nss/inc_itemupdate.nss) | Updates items players already own |

## How a merchant works

1. At startup a loop creates `merchant1` to `merchant24` in the `_BASE` area.
2. It runs the script with the same name as the store's **tag** on it. `merchant2` has the tag `mer_olgerd`, so `mer_olgerd.nss` stocks it.
3. The NPC has a local string `merchant` with that tag. Its dialogue runs [merchant](../../src/nss/merchant.nss), which calls `OpenMerchant`.
4. `OpenMerchant` restocks if it's time, works out the price adjustment and opens the store.

Other ways to open one:

| Script | Finds the store by |
|---|---|
| [merchant_local](../../src/nss/merchant_local.nss) | Local object `merchant` |
| [merchant_travel](../../src/nss/merchant_travel.nss) | Local object `store`, for travelling merchants |
| [merchant_no_mark](../../src/nss/merchant_no_mark.nss) | As `merchant`, with no price adjustment |

### Prices

```
adjust = (Appraise + Charisma modifier) / 2, +2 if the NPC is charmed
player buys:  adjust, capped at 20 either way
player sells: adjust / 2, capped at 10 either way
```

These are added to the blueprint's markup and markdown percentages.

### Restocking

A store restocks when someone opens it and 23 hours have passed. The old store is destroyed and rebuilt from the blueprint, so anything players sold to it is gone. Stores outside `_BASE`, and stores with `norestock`, are left alone. On a dev server every open is a restock.

### Selling through to pawnshops

If a store has the local string `target_pawnshop`, items sold to it turn up in that pawnshop.

## The merchants

Markup and markdown are blueprint percentages. BM is the markdown for stolen goods. "Sells on to" is `target_pawnshop`.

| N | Tag | Markup / markdown | Max price | Identify | Sells on to | Notes |
|---|---|---|---|---|---|---|
| 1 | `mer_tavern` | 150 / 0 | | | | No script |
| 2 | `mer_olgerd` | 150 / 20 | 5000 | | | Pawnshop, BM 21 |
| 3 | `mer_nyatar` | 150 / 15 | 4000 | | olgerd | |
| 4 | `mer_jerol` | 160 / 15 | 4000 | | olgerd | |
| 5 | `mer_fenthick` | 150 / 16 | 4000 | | olgerd | |
| 6 | `mer_eltoora` | 160 / 15 | 4000 | 50 | olgerd | |
| 7 | `mer_durga` | 160 / 14 | 4000 | | olgerd | |
| 8 | `mer_argali` | 160 / 15 | 4000 | | olgerd | |
| 9 | `mer_katla` | 160 / 15 | 4000 | | olgerd | Horses |
| 10 | `mer_edario` | 170 / 14 | 3000 | | branson | |
| 11 | `mer_branson` | 160 / 17 | 4000 | | | Pawnshop, BM 25 |
| 12 | `mer_uncus` | 155 / 17 | 500 | | | BM 13 |
| 13 | `mer_ledric` | 150 / 15 | 4000 | | olgerd | |
| 14 | `mer_camilla` | 155 / 18 | 3000 | 75 | | Pawnshop, BM 25 |
| 15 | `mer_haljal` | 150 / 21 | 4000 | 85 | | Pawnshop, BM 21 |
| 16 | `mer_khadala` | 100 / 100 | | | | Closed, see below |
| 17 | `mer_elaith` | 160 / 21 | | 40 | | |
| 18 | `mer_ravyn` | 170 / 18 | 3500 | | | Pawnshop, BM 15 |
| 19 | `mer_rizolvir` | 175 / 16 | 3000 | | ravyn | |
| 20 | `mer_gulhrys` | 172 / 15 | 3400 | 70 | ravyn | |
| 21 | `mer_berna` | 160 / 15 | 1000 | | olgerd | |
| 22 | `mer_haedrig` | 162 / 13 | 3000 | | arto | |
| 23 | `mer_arto` | 155 / 21 | 6000 | 60 | | Pawnshop, BM 21 |
| 24 | `mer_mayne` | 160 / 15 | 1 | 80 | | Only identifies. No script |

`mer_travel`, `mer_travel_nw` and `mer_henchman` are created elsewhere when needed. The travelling ones stock themselves in their OnOpen script, then clear it.

`mer_khadala` returns at the top of its script on purpose. It's a closed gambling merchant, so leave it unless you've been asked to reopen it. `mer_mayne` is also meant to be empty.

Pawnshops roll random stock at a fixed ACR: olgerd 4, camilla 5, branson 7, haljal 7, arto 8, ravyn 10. On top of that they get some guaranteed tier 3 and 4 rolls, and a few 3% shots at tier 5 (`STORE_RANDOM_T5_CHANCE`).

## Stock helpers

| Call | What you get |
|---|---|
| `ApplyEWRAndInfiniteItems(OBJECT_SELF)` | Blueprint stock never runs out, and gets weight reduction applied |
| `CopyChest(OBJECT_SELF, "_ArmorCommonT2", 256, "", TRUE)` | Everything in a staging chest. 256 is all base items, the string filters by description, TRUE is infinite |
| `SelectLootItemFixedTier(OBJECT_SELF, 3, LOOT_TYPE_ARMOR, 0)` | One random item. The last argument is the percent chance of a unique |
| `SelectLootItemFromACR(OBJECT_SELF, 7, LOOT_TYPE_ANY)` | One random item at that ACR |

`CopyChest` says nothing if the chest doesn't exist, so a typo just means missing stock. Plot items never go into stores through the random helpers.

## Add a merchant

1. Copy a `src/utm/merchantN.utm.json` to `merchant25.utm.json`. Set the resref to `merchant25` and give it a new tag, such as `mer_newguy`.
2. Raise the loop limit in `on_mod_load` from `i < 25` to `i < 26`.
3. Write `src/nss/mer_newguy.nss` using the helpers above. Copy a similar merchant.
4. Put the local string `merchant` = `mer_newguy` on the NPC, and run the `merchant` script from its dialogue.
5. Set `target_pawnshop` on the store if sold items should move on.
6. If it charges to identify, set the identify price on the blueprint. Add the tag to the list in `mer_identify` if the NPC should play the visual.
7. Run pytest with `--update-golden`. [store_stock.json](../../tests/golden/store_stock.json) and [merchant_scripts.json](../../tests/golden/merchant_scripts.json) will change.

## Add an item

1. Create the blueprint in `src/uti`. For loot, name it with the next free number: `armorN`, `weaponN`, `apparelN`, `miscN` or `potionN`. The seeder tries up to 499 (89 for potions).
2. Check its gold value, because that sets the tier. Over 22000 never drops.
3. For a generic item, set the tag or a local int to `non_unique`. For one that should drop identified, set `identified` to 1.
4. Reseed (see [loot.md](loot.md)) and commit the changed `seeded_database` dumps. Until then the item doesn't drop and `CopyChest` doesn't see it.

Items placed directly in a store blueprint, given by a quest or carried by a creature work without a reseed.

An item worn by a creature that looks different from the real one can have `tfn_item_name` set to the real item's name.

`InitializeItem` destroys an unidentified item worth 5 gold or less and logs "Zero cost item". If something vanishes on creation, check its cost first. It also calls `AddEWR`, which gives enchanted gear a one-off weight reduction, so a blueprint's weight can differ from the item in game.

## Changing an item players already have

Item blueprints are live for existing copies. On login, [on_client_ent](../../src/nss/on_client_ent.nss) calls `UpdatePCOwnedItemProperties`:

1. It compares the player's `item_revision` with `fingerprint_time` in the `treasures` database. They differ after every reseed.
2. Each owned item is matched to a staged item, by name and base item first, then by resref.
3. If the properties differ, the description, name, value, tag and properties are overwritten, and the player sees a list of changes.

House storage does the same with `house_item_revision`.

- Nerfing or buffing a blueprint changes every copy in the game after the next reseed.
- If you rename an item, keep the resref. It's the only match left.
- Don't reuse an old resref for a different item. Owned copies can turn into the new one.
- The lookup covers armor, melee, range and apparel. Misc items, potions and scrolls aren't updated.
- `DeprecateItem` removes old limited ammo and ammo makers.

## Crafting and enchanting

There's no custom enchanting system. What exists:

- Brew Potion, Scribe Scroll and Craft Wand run through [70_spellhook](../../src/nss/70_spellhook.nss) and [x2_inc_craft](../../src/nss/x2_inc_craft.nss). The gold cost is `caster level * spell level * modifier`. The XP cost is commented out, so they only cost gold.
- The dialogue `item_alterator` opens an appearance editor ([tmog_inc_craft](../../src/nss/tmog_inc_craft.nss) and the other `tmog_*` files). A comment in there calls it a crafting and enchanting system, but it only changes looks. I found no gold cost in it.

Whether the original armor and weapon crafting skills can still be reached in game is unverified.

## Known problems

- `mer_rizolvir` copies from `_RangeRareTTNonUnique`, a typo for `T3`. The rare tier 3 ranged weapons are missing from the shop.
- `mer_haljal` rolls tier 4 armor in two loops. The second one, `d4(3)`, looks like it was meant to be tier 3.
- `on_mod_load` subscribes to `on_request_buya` and `on_request_sella`. Neither script exists.
