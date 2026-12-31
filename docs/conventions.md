# Conventions

These are the naming patterns, include rules and NWScript traps in this repo. Counts are from December 2026 and will drift.

## Hard limits

- File names are resrefs: 16 characters at most, without the extension. 307 scripts are already at 16, so expect to shorten words.
- Use lowercase letters, digits and `_`. Every file in `src/` is lowercase.
- A script in `src/nss` replaces the base game script of the same name. 947 of the 2264 do. Check `nwn-base-scripts/` before you pick a name, unless you want to override something.
- All scripts share one flat namespace. There are no folders in the module.

## Script prefixes

### Written for this module

| Prefix | Files | Meaning |
|---|---|---|
| `dlg_` | 291 | Used by conversations. 144 are actions (`void main`), 147 are conditions (`int StartingConditional`). `dlg_chk_*` are checks |
| `on_` | 59 | Module, player and NWNX events. NWNX ones end in `b` for before or `a` for after, such as `on_pc_buyb` |
| `inc_` | 54 | Includes |
| `rand_` | 44 | Creature `spawn_script` that randomises looks, name or gear |
| `hb_` | 27 | `heartbeat_script` for a creature or object |
| `is_` | 25 | Item event script, named `is_<item tag>` |
| `mer_` | 25 | Opens a merchant's store |
| `area_` | 19 | Area events, refresh, and one-off area scripts |
| `enter_` | 18 | Area `enter_script` |
| `hen_` | 17 | Henchmen. `hen_bc_*` are battle cries |
| `door_` | 17 | Door events |
| `vat_`, `vtw_` | 17, 4 | Item dyeing in dialogue. `vtw_` are the conditions |
| `ai_` | 15 | Standard creature events, `ai_on*` |
| `fol_` | 15 | Followers |
| `eve_` | 15 | Dynamic area events, listed in area variables `event1` and up |
| `refresh_` | 14 | Area `refresh_script` |
| `dev_` | 10 | Developer tools, run by hand |
| `spawn_` | 9 | Creature `spawn_script` for one kind of creature |
| `dm_` | 8 | Checks on DM actions |
| `treas_` | 8 | Treasure containers |
| `reward_` | 8 | Generates a quest reward item, run from `quest#_pc_script` |
| `ud_` | 8 | Underdark obelisk puzzle |
| `size_` | 6 | Creature `spawn_script` that scales it: `size_120` is 1.2 times. An `l` at the end also makes it large |
| `commoner_` | 6 | Area heartbeats that keep towns busy |
| `death_` | 5 | Mostly creature `death_script` |
| `seed_` | 4 | Seeding, see [building-and-deploying.md](building-and-deploying.md#seeded-databases) |
| `texovr_` | 4 | Area texture overrides |
| `tmog_` | 4 | Item appearance window |
| `init_` | 3 | Area `init_script` |

Quest areas use the area or character name: `luskan_`, `jhareg_`, `maker2_` to `maker4_`, `layenne_`, `baram_`. Window event scripts end in `_evt` or `_event`.

### From somewhere else

`nw_` (491), `x0_` (265), `x1_` (5), `x2_` (162), `x3_` (28), `70_` (269), `nwnx` (49), `rw_` (17), `j_` (22) and `util_` (7). Many have been edited here. [vendored-code.md](vendored-code.md) says where each comes from and how to treat it. `0i_` and `0e_` (6) are imported window helpers and their events.

In base game names, `s0` is a spell, `s1` a monster ability, `s2` a feat, `s3` an item effect and `t1` a trap.

## Blueprint prefixes

Some of these are read by code, so using or leaving one out changes behaviour.

| Prefix | Type | Meaning | Read by code |
|---|---|---|---|
| `_` | any | System object. Players don't normally see it | Areas starting with `_` are skipped by `area_init` and seeding |
| `hen_` | utc, uti | Henchman and their gear | `area_init` leaves `hen_` creatures alone |
| `random1` to `random9` | utc | Marks a spot for a random spawn | `area_init` turns them into spawn points |
| `sum_` | utc | Summoned creature | No check found |
| `form_` | utc | Formians. Nothing to do with polymorph | No |
| `treas_` | utp | Treasure container | `area_init`, [inc_loot.nss](../src/nss/inc_loot.nss) |
| `plx_` | utp | Placeable that respawns on refresh | `area_init` |
| `pla_` | utp | Other scripted placeables | No |
| `_home` | utd | House doors | `area_init`, [inc_housing.nss](../src/nss/inc_housing.nss) |
| `weapon`, `armor`, `apparel`, `misc`, `potion` + number | uti | Loot items: 433, 202, 207, 113 and 28 | [seed_treasure.nss](../src/nss/seed_treasure.nss) loops over the numbers |
| `cre_` | uti | Creature equipment, 197 | No check found |
| `q_` | uti | Quest item | No check found |
| `key_` | uti | Key | No check found |
| `gamble_` | uti | Placeholder items in the gambling shop | [mer_khadala.nss](../src/nss/mer_khadala.nss) uses the names |
| `trig_random` + number | utt | Encounter triggers | No check found |

Encounters are named for the monster and strength: `wolf_weak`, `troll_moderate`, `undead_strong`. Stores are mostly `merchant1` to `merchant24`.

Area names start with their region: `ud_` Underdark, `pl_` Port Llast, `luskan_`, `nw_` Neverwinter, `nwood` Neverwinter Wood, `mere_` Mere of Dead Men, `core_` City Core, `blak` Blacklake, `beg` Beggar's Nest. `ven_` areas are prefabs. An area whose display name starts with `_PREFAB_` is skipped by `InitialiseAreas` in [on_mod_load.nss](../src/nss/on_mod_load.nss), so none of its spawns or scripts get set up.

In quest references, `q_` is a quest and `b_` is a bounty: `02_q_mirror` is stage 2. See [quests.md](systems/quests.md).

## Code style

Follow the file you're in. The most common style:

- Four spaces, braces on their own line. Some files use tabs.
- Hungarian prefixes: `n` int, `b` bool, `f` float, `s` string, `o` object, `l` location, `v` vector, `e` effect, `j` json. Loop counters are `i`.
- `CamelCase` functions, `UPPER_CASE` constants.
- A leading `_` marks a function that's only for use inside its include.
- Includes put prototypes with a comment at the top and the code below. The toolset shows that comment as help.
- Local variable names are `lower_snake_case`. A `#` in a comment stands for a number, as in `quest#_reward_gold`.

## Includes

`#include "name"` pastes the file in. The include tree has no cycles right now. Keep it that way.

- Don't put `void main` in an include. Most have it commented out at the bottom so the toolset can compile the file by itself. Comment it out again before you save.
- If two includes need each other, declare the function first. [inc_xp.nss](../src/nss/inc_xp.nss) declares `UpdateXPBarUI` before it includes `inc_restxp`, which calls it.
- An include can break on a name clash. Two functions or constants with the same name fail to compile only in scripts that pull in both. For example, `nwnx_data` already includes `inc_array`.
- `ExecuteScript` is the other way to avoid a heavy include. `ai_ondeath` runs `party_credit` like this.
- After you change an include, compile everything. A script you didn't touch can break.
- `inc_ctoken.nss` lists custom dialogue token numbers. Claim yours there.

Includes from light to heavy. Including one from a lower row brings in most of the rows above.

| Layer | Files |
|---|---|
| No includes of their own | `inc_sql`, `inc_array`, `inc_ctoken`, `inc_lock`, `inc_sqlite_time`, `inc_commoner`, `inc_ai_event`, `inc_ai_time`, `inc_ai_waypoint`, `inc_ai_combat2` |
| Small helpers | `inc_debug`, `inc_area`, `inc_event`, `inc_gold`, `inc_cdkeyvars`, `inc_nui_config` |
| Shared base | `inc_general`, `inc_persist`, `inc_xp`, `inc_housing`, `inc_henchman`, `inc_follower`, `inc_webhook` |
| Items | `inc_treasure`, `inc_lootselect`, `inc_rand_equip`, `inc_merchant`, `inc_party` |
| Top | `inc_loot`, `inc_quest`, `inc_adventurer`, `inc_adv_assassin` |

`inc_quest` pulls in about 70 other files. Don't add it to something small, such as `inc_debug`. Anything `inc_quest` already includes can't include it back.

## NWScript traps

### Missing things don't raise errors

A local variable that isn't set reads as 0, `""` or `OBJECT_INVALID`. `ExecuteScript` on a name that doesn't exist does nothing. `CreateObject` with a bad resref returns `OBJECT_INVALID`. Typos stay hidden, so check with `GetIsObjectValid` and search for the exact name.

If 0 is a sensible value, you can't tell it from "not set". Store the value plus 1, or use a second variable.

A real example: the areas `core` and `dock` have a variable called `heartbeatr_script`. `area_hb` reads `heartbeat_script`, so their commoner scripts never run.

### `&` binds looser than `>` and `==`

As in C, `a & b > 0` means `a & (b > 0)`. Write `(a & b) > 0`, or just `if (a & b)`.

`GetStandardLootRarityWeights` in [inc_lootselect.nss](../src/nss/inc_lootselect.nss) has this bug:

```
if (nLootType & (LOOT_TYPE_WEAPON_MELEE + LOOT_TYPE_WEAPON_RANGE) > 0)
```

It tests bit 1, which is `LOOT_TYPE_MISCCONS`. Weapons get the rarity weights meant for other items: 42/33/25, where the constants for weapons say 37/33/30. The compiled code confirms how it's read.

### DelayCommand runs later, with old locals

`DelayCommand(3.0, Foo(GetCurrentHitPoints(oX)))` calls `GetCurrentHitPoints` after 3 seconds, not now. Local variables keep the value they had when you called it. To use a value from now, put it in a variable first.

- An object may be gone by then. Check it inside the delayed function.
- If the object that queued the command is destroyed, the command is lost. Use `AssignCommand(GetModule(), DelayCommand(...))` for something that has to happen, as `SendLootMessage` in [party_credit.nss](../src/nss/party_credit.nss) does.
- Only `void` functions can be delayed. That's why helpers such as `VoidIncrementPlayerStatistic` exist.
- `DelayCommand(0.0, ...)` runs after the current script. [maker2cntrl_evt.nss](../src/nss/maker2cntrl_evt.nss) uses it to remove effects while looping over them, since removing one straight away upsets `GetNextEffect`.

### Whoever creates the effect gets the kill

An effect's creator is `OBJECT_SELF` at the moment `EffectDamage` is called. That object is what `GetLastKiller` returns, and `ai_ondeath` only gives credit if it's a player, belongs to one, or the creature is already `player_tagged`.

To kill something for a player, create the effect inside `AssignCommand`, as [death_maker.nss](../src/nss/death_maker.nss) does:

```
AssignCommand(oPC, ApplyEffectToObject(DURATION_TYPE_INSTANT, EffectDamage(nDamage), oTarget));
```

This gives the kill to the script's owner, because the effect exists before the command is assigned:

```
effect eDamage = EffectDamage(nDamage);
AssignCommand(oPC, ApplyEffectToObject(DURATION_TYPE_INSTANT, eDamage, oTarget));
```

### No arrays

Pick what the nearby code uses:

| Option | Good for |
|---|---|
| Numbered variables, `name1`, `name2` | Settings in the toolset. Loops usually start at 1 and stop at the first empty one, so don't leave gaps |
| [util_i_csvlists](../src/nss/util_i_csvlists.nss) | Short lists of strings. Values can't contain commas |
| `json` | Mixed or nested data |
| [inc_array](../src/nss/inc_array.nss) | Sorting and searching. It uses SQLite. Starts at 0 |

Inside a `struct` you can't have arrays either. Structs can be returned from functions.

### Instruction limit

A script that runs too long is stopped with "Too many instructions", and whatever it hadn't done yet is skipped. In a long loop, split the work with `DelayCommand`, or call `NWNX_Util_SetInstructionsExecuted(0)` in each pass. If you raise the limit with `NWNX_Util_SetInstructionLimit`, put the old value back, as [dev_listloot.nss](../src/nss/dev_listloot.nss) does. During start-up the limit is already very high, so a script that's fine there can fail later.

### Smaller ones

- `OBJECT_SELF` changes inside `AssignCommand` and `ExecuteScript`. In a conversation it's the NPC and the player is `GetPCSpeaker()`.
- `GetFirst`/`GetNext` loops share one position per type. Calling a function that starts the same loop inside yours breaks it.
- Changing the inventory while looping over it can skip items.
- Integer division drops the remainder. Use `IntToFloat` first.
- `Random(6)` gives 0 to 5.
- `==` on strings is case-sensitive. The language has no `null` or `bool`.
- `switch` only takes integers.
- `break` inside a `switch` leaves the switch, and the loop around it keeps going.

These come from general NWScript knowledge. The ones above that name a file were checked against it.
