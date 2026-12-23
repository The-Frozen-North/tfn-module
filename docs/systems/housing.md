# Housing

Player houses in Neverwinter: buying, storage, pets and furniture. Most of the code is in [inc_housing.nss](../../src/nss/inc_housing.nss). Every saved key is listed in [persistence.md](../persistence.md).

A house belongs to a CD key. All characters on that key share it, and a key can own one house at a time.

## Districts and prices

| Type | Price | Containers | Gold chest | Rested XP per rest |
|---|---|---|---|---|
| `slum` | 6000 | 1 | yes | 4% of the cap |
| `norm` | 15000 | 3 | yes | 8% |
| `rich` | 40000 | 6 | yes | 12% |

| District (area tag) | slum | norm | rich |
|---|---|---|---|
| Beggar's Nest (`begg`) | 11 | 6 | 0 |
| City Core (`core`) | 9 | 18 | 7 |
| Docks (`dock`) | 2 | 21 | 8 |
| Blacklake (`blak`) | 0 | 0 | 17 |

Prices are `gold` parameters on [dlg_house_buy](../../src/nss/dlg_house_buy.nss) in `door_house.dlg`. The rested XP tiers in `GiveHouseRestingXP` ([inc_restxp](../../src/nss/inc_restxp.nss)) compare the saved `house_cost` with those same numbers. Raising a price is safe. Lowering one below its tier drops new buyers a tier.

## Startup

1. [on_mod_load](../../src/nss/on_mod_load.nss) calls `InitPlaceablesTable`, then builds rotated copies of the three template areas (`_homeslum`, `_homenorm`, `_homerich`) for east, south and west.
2. About 5 seconds later `InitializeAllHouses` runs. The delay lets the area rotation finish.
3. `InitializeHouses` goes through the doors in each district whose resref starts with `_home`. It works out the house tag, retags the door to `<house tag>_exterior_door`, and calls `InstanceHouseArea` to copy the template that matches the door's facing.
4. `InitializeHouse` names the area and door after the owner and spawns their pets.
5. `LoadAllHousePlaceables` puts the furniture back.
6. The module local `houses_initialized` is set. Until then the door dialog says houses aren't ready ([dlg_house_chkini](../../src/nss/dlg_house_chkini.nss)).

## House tags

The tag is `<area tag>_<door tag><X><Y>`, with the door's position cut to whole numbers. It is the ownership key in the `housing` database.

So this is saved data: the district's area tag, the door's tag (`slum`, `norm`, `rich`) and the door's position. Move a door by a metre in the toolset and its owner loses the house at the next restart. The old row stays in the database pointing at a tag that no longer exists. If a door has to move, rename the row in `housing` with the server stopped.

`GetHomeTagByCDKey` finds a player's house by walking the four district lists, then caches the answer in a module local `<CD key>_home_tag`. `ClearHouseOwnership` clears that cache. If you ever change ownership some other way, clear it too.

## Buying and selling

House doors are locked. Failing to open one starts `door_house.dlg`.

| Script | Job |
|---|---|
| [dlg_house_chkerr](../../src/nss/dlg_house_chkerr.nss) | The interior area doesn't exist |
| [dlg_house_chkcd](../../src/nss/dlg_house_chkcd.nss), [dlg_house_chkcdo](../../src/nss/dlg_house_chkcdo.nss) | Speaker owns it, someone else owns it |
| [dlg_house_chkhom](../../src/nss/dlg_house_chkhom.nss) | Speaker already has a house |
| [dlg_house_chktyp](../../src/nss/dlg_house_chktyp.nss) | Picks the price line. Reads four characters from the door tag at offset 5, so district tags have to stay four letters long |
| [dlg_house_open](../../src/nss/dlg_house_open.nss) | Opens a vacant house for viewing |
| [dlg_house_opencd](../../src/nss/dlg_house_opencd.nss) | Opens it for the owner |
| [dlg_house_buy](../../src/nss/dlg_house_buy.nss) | Buys it |
| [dlg_house_initsl](../../src/nss/dlg_house_initsl.nss), [dlg_house_sell](../../src/nss/dlg_house_sell.nss) | Shows the refund, sells |

Buying checks gold, then `TakeHouseOwnership` checks that the buyer is homeless and writes their CD key to `housing`. After that it takes the gold, saves `house_cost`, adds a map pin and posts to Discord.

Selling pays back 80% of `house_cost`, removes the `housing` row and deletes `house_item_revision` so storage is checked again in the next house.

| On sale | What happens |
|---|---|
| Banked gold | Stays with the CD key, reachable from the next house |
| Stored items | Same, but a smaller house only shows the containers it has. `storage4` to `storage6` need a `rich` house |
| Pets | Saved data stays. The spawned pets aren't removed by the sale, and spawn in the next house after a restart |

Vacant houses close themselves again through [door_house_hb](../../src/nss/door_house_hb.nss), and [door_house_close](../../src/nss/door_house_close.nss) locks the door whenever it shuts.

## Item storage

The chests you see (`storage1` to `storage6`) are props. The real inventory is an `_pc_storage` placeable tagged `<CD key>_<storage resref>`, parked under the floor at Z -500.

1. [enter_house](../../src/nss/enter_house.nss) runs when the owner walks in. For each chest it looks for the container in the world, then in the CD key database, and creates an empty one if both fail.
2. [storage_onuse](../../src/nss/storage_onuse.nss) opens the hidden container for the owner. It refuses while `CanSavePCInfo` is false (polymorphed or bartering), because the character couldn't be saved.
3. [pc_storage_distu](../../src/nss/pc_storage_distu.nss) runs on every item added or removed. It writes the whole container with `StoreCampaignObject`, then exports the character.
4. Identifying an item inside the container saves it too, in [on_pc_lorea](../../src/nss/on_pc_lorea.nss).

Containers stay in memory until the restart, so the database copy is only read once per boot. Don't change a storage resref. It's part of the saved key.

If the treasure database is newer than `house_item_revision`, `enter_house` queues the contents for an item update.

## Gold storage

The gold chest opens `storage_gold.dlg`. [dlg_store_gold](../../src/nss/dlg_store_gold.nss), [dlg_store_goldal](../../src/nss/dlg_store_goldal.nss), [dlg_withd_gold](../../src/nss/dlg_withd_gold.nss) and [dlg_withd_goldal](../../src/nss/dlg_withd_goldal.nss) move gold between the character and the `gold` variable in the CD key database, then export the character. Keep the export.

## Pets

Stray cats and dogs in Neverwinter areas can be adopted through their dialog. [dlg_chk_adoptpet](../../src/nss/dlg_chk_adoptpet.nss) checks for a free slot out of three, and `AdoptPet` quietly does nothing if the player has no house. Even then [dlg_adoptpet](../../src/nss/dlg_adoptpet.nss) still removes the stray.

`SpawnPet` places pets at the `PET_WP1` to `PET_WP3` waypoints. The owner can rename one ([name_pet_nui](../../src/nss/name_pet_nui.nss)) or let it go (`AbandonPet`).

## Furniture

### Buying

Furniture is sold in an area whose placeables are set up by [init_feywild](../../src/nss/init_feywild.nss). It retags each one `_Placeable<appearance number>` and gives it the `buy_furniture` dialog. The price is the placeable's maximum hit points.

`BuyPlaceable` takes the gold and gives the player a `placeable` item with a new `uuid` and the `appearance_type`, `name` and `description` as locals.

`CopyPlaceable` needs the display piece to build furniture later, including at startup. Removing one from the shop makes every placed copy with that appearance disappear from houses. The rows survive, so putting it back restores them.

### Placing

Using the item runs [placeable](../../src/nss/placeable.nss). It checks that the player is in their own home, copies the shop piece to the target spot, inserts a row in `house_placeables` and destroys the item.

### Editing

The house settings object (`home_settings.dlg`, [dlg_toggle_edit](../../src/nss/dlg_toggle_edit.nss)) turns edit mode on. `SetHomeEditMode` sets the area local `edit` and makes every `_HomePlaceable` clickable. Clicking one opens the window from [placeable_edit](../../src/nss/placeable_edit.nss). Its events go straight to [placeable_nui](../../src/nss/placeable_nui.nss).

| Control | Effect |
|---|---|
| North, South, East, West, Up, Down | Moves it one step (0.1) |
| Rotate left, Rotate right | Turns it 10 degrees |
| Fine rotation | Slider, 90 degrees either way from the starting facing |
| Reset | Back to where it was when the window opened, or the last save |
| Edit On / Off | Same toggle as the settings object. While off, the move and rotate controls are disabled |
| Save | Writes position and facing to the database |
| Retrieve | Gives the item back with the same `uuid` and deletes the row |

- Nothing is written until Save. Unsaved moves are gone after a restart.
- Each move destroys the placeable and makes a copy, so object references to furniture don't last.
- Facing is saved as whole degrees.
- Clicks are limited to one every 0.3 seconds. The slider waits 0.3 seconds before applying.

### The placeables table

| Column | Notes |
|---|---|
| `uuid` | Unique. Same value as the item's `uuid` local |
| `appearance_type` | Row number in `placeables.2da`, matches a `_Placeable<n>` shop piece |
| `cd_key` | Owner. The house is looked up from this at startup |
| `position`, `facing` | Position is relative to the area. No house or area is stored |
| `name`, `description` | Text shown on the object |
| `type`, `animation_state` | Never filled in |

`UpdatePlaceable` deletes the row and inserts a new one. A comment there says a plain `UPDATE` didn't work.

## Databases

| Database | Holds |
|---|---|
| `housing` | Owner per house tag, and the house list per district |
| `house_placeables` | Furniture |
| `<CD key>` | `gold`, `house_cost`, `house_item_revision`, `player_name`, pets, stored containers |

All of them survive restarts and deploys. Back them up together with the servervault.

## Known problems

Found by reading the code. None were reproduced in game.

- Failed inserts. [placeable](../../src/nss/placeable.nss) destroys the item without checking that the insert worked. A duplicate `uuid` would leave furniture that vanishes at the next restart.
- The Home map pin is probably wiped along with other pins, see [persistence.md](../persistence.md#other-tables-in-the-character-database).
