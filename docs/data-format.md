# Data format

Everything in `src/` apart from scripts is a GFF file converted to JSON by `nwn_gff`. GFF is the game's binary format for areas, creatures, items and so on.

## File types

A file is named `<resref>.<type>.json` and lives in `src/<type>/`.

| Type | Files | What it is |
|---|---|---|
| `are` | 504 | Area: size, tiles, weather, light |
| `git` | 511 | Everything placed in an area, plus the area's local variables |
| `gic` | 511 | Toolset comments for the placed things |
| `utc` | 505 | Creature |
| `uti` | 1358 | Item |
| `utp` | 122 | Placeable |
| `ute` | 128 | Encounter. Used here as a spawn table |
| `utm` | 27 | Store |
| `utt` | 21 | Trigger |
| `utw` | 12 | Waypoint |
| `utd` | 10 | Door |
| `dlg` | 416 | Conversation |
| `itp` | 9 | Toolset palette |
| `ifo` | 1 | Module: events, area list, start location |
| `jrl` | 1 | Journal: quests and their stages |
| `fac` | 1 | Factions |

An area is three files with the same name, and it must also be in `Mod_Area_list` in [module.ifo.json](../src/ifo/module.ifo.json). Seven `git` and `gic` pairs have no `are` file and are leftovers: `hr_south12`, `hr_south22`, `nw_eastroad2`, `nw_northroad2`, `nw_river2`, `nw_southeastroa2` and `nw_southroad2`.

## Structure

```json
{
  "__data_type": "UTI ",
  "Cost": {
    "type": "dword",
    "value": 0
  },
  "Tag": {
    "type": "cexostring",
    "value": "quest"
  },
  "TemplateResRef": {
    "type": "resref",
    "value": "q_wailing_rea"
  }
}
```

- `__data_type` is the file type in capitals, padded to four characters. The trailing space matters.
- Every field has a `type` and a `value`. Keep the type a field already has. The game looks for a specific one.
- Fields are sorted by name, ignoring case, with `__` fields first.

| Type | Value |
|---|---|
| `byte`, `word`, `dword` | Unsigned, 8, 16 and 32 bits. Booleans are `byte` 0 or 1 |
| `short`, `int` | Signed, 16 and 32 bits |
| `float` | Decimal |
| `cexostring` | Plain text, such as a tag |
| `resref` | Name of another file, without the extension |
| `cexolocstring` | Text that can be translated |
| `struct` | Nested fields |
| `list` | Array of structs |

### Text players see

```json
"LocalizedName": {
  "id": 24976,
  "type": "cexolocstring",
  "value": {
    "0": "Stolen Reagents"
  }
}
```

`id` is a line number in the base game's `dialog.tlk`. `value` holds text by language and gender: the key is language times 2, plus 1 for female. `"0"` is English, and nearly all text here uses it.

The text in `value` is used when there is one for the player's language, otherwise the `id` is. If you write your own English text and leave the old `id`, players in other languages may see the original, so remove `id` when the meaning changes. An empty `{}` with an `id` means the text comes from the base game.

### Struct IDs

Each struct in a list has a `__struct_id`. For some lists it means something, so copy an existing entry from the same list.

| List | `__struct_id` |
|---|---|
| `EntryList`, `ReplyList`, `StartingList` in `dlg` | Position in the list, from 0 |
| `Categories`, `EntryList` in `jrl` | Position in the list, from 0 |
| `Equip_ItemList` | Equipment slot as a bit: 1 head, 2 chest, 4 boots, 8 gloves, 16 right hand, 32 left hand and so on |
| `StoreList` in `utm` | Store page, 0 to 4 |
| `ItemList` | Position in the list, from 0 |
| `VarTable`, `PropertiesList` | Always 0 |
| `ClassList` | Always 2 |
| `FeatList` | Always 1 |
| Placed objects in `git` | Fixed per kind: creature 4, placeable 9, door 8, encounter 7, trigger 1, waypoint 5, store 11, sound 6 |

Dialogue links use the list position (`Index`), so inserting a node in the middle breaks every link after it. Add nodes at the end. See [dialogue.md](systems/dialogue.md).

## Local variables

`VarTable` holds the variables that scripts read with `GetLocalInt` and friends. Most content here is configured this way.

```json
{
  "__struct_id": 0,
  "Name": {
    "type": "cexostring",
    "value": "boss"
  },
  "Type": {
    "type": "dword",
    "value": 1
  },
  "Value": {
    "type": "int",
    "value": 1
  }
}
```

| `Type` | Meaning | `Value` type | Read with |
|---|---|---|---|
| 1 | int | `int` | `GetLocalInt` |
| 2 | float | `float` | `GetLocalFloat` |
| 3 | string | `cexostring` | `GetLocalString` |

`Type` and `Value` have to agree. Those three are the only ones in the repo.

- A wrong name or type isn't an error. The script reads 0 or `""` and carries on.
- Names are matched exactly, including case and spaces. `sum_pm_shadow` and `sum_sd_shadow` have `X2_SPECIAL_COMBAT_AI_SCRIPT ` with a trailing space, so their special AI never runs.
- An area's variables are in the `git` file. The `are` file has none.
- A file with no variables has no `VarTable`. Add the whole list if you need one.

What each variable does is in the docs under [systems/](systems).

## Resref, tag and filename

| | Resref | Tag |
|---|---|---|
| Limit | 16 characters. Stick to lowercase letters, digits and `_` | 32 characters in the toolset. No longer ones here |
| Unique | Yes, within a type | No, often shared |
| Used by | `CreateObject`, `CreateItemOnObject`, `GetResRef`, script and dialogue fields | `GetObjectByTag`, `GetItemPossessedBy`, transitions |

The filename, without `.<type>.json`, is the resref. `TemplateResRef` inside a blueprint (`ResRef` for `are` and `utm`) should match it. Every blueprint does. Three areas don't: `benzor_shops001`, `tobaro_greene` and `ven_derroslavecm`.

Tags usually don't match. 1138 of the 1358 items have a tag that differs from the filename, 27 quest items share the tag `quest`, and 80 tags are on more than one creature. Look up the tag before you use it in a script.

Two tags have rules:

- Areas get their tag replaced by their resref at start-up, in [area_init.nss](../src/nss/area_init.nss). In scripts, use the resref. Areas starting with `_` are skipped.
- An item's tag picks its script: `is_<tag>` runs for item events. The script name limit leaves 13 characters for the tag. See [inc_itemevent.nss](../src/nss/inc_itemevent.nss).

To rename something, change the filename, the resref inside, and every mention in `src/`, including strings in scripts and `VarTable` values. Players may own the item already, and saved items keep the old resref, so avoid renaming items.

### Blueprints and placed copies

Placing something in an area copies the whole blueprint into the `git` file. The copy doesn't change when you edit the blueprint.

At start-up `area_init` deletes most placed creatures, `treas_` and `plx_` placeables, and the area is refilled from blueprints by resref. For those, edit the blueprint, since changes to the copy are lost. Immortal creatures, henchmen, anything with the `skip` variable, and ordinary placeables keep the placed copy, so edit that. Details are in [areas-and-spawns.md](systems/areas-and-spawns.md#placed-objects).

Around 550 placed creatures use a resref that isn't in `src/utc` or the base game, such as `grackguard`. They'd be deleted at start-up with nothing to replace them. This comes from comparing the files and hasn't been checked in game.

## Editing JSON safely

The files come from nasher and Moonglow, which write them in the same format. Match that format and your diff shows only what you changed.

- Two-space indent, one field per line, a newline at the end of the file, sorted fields.
- Text is stored as real characters, without `\u` escapes.
- For a small edit, change the text directly and leave the rest alone.
- Check that it still parses: `python -m json.tool <file>`. That doesn't check types or references. [The data tests](testing.md) do.

### With Python

`json.load` followed by `json.dump` changes floats. nasher writes `0.9239000000000001` where Python writes `0.9239`, and 451 of the 511 `git` files have numbers like that. Keep floats as text:

```python
import json, re

path = "src/git/core.git.json"

with open(path, encoding="utf-8", newline="") as f:
    raw = f.read()
newline = "\r\n" if "\r\n" in raw else "\n"

data = json.loads(raw, parse_float=lambda s: "@@" + s)

# edit data here. Write new floats as "@@1.5"

out = json.dumps(data, indent=2, ensure_ascii=False)
out = re.sub(r'"@@([^"]*)"', r"\1", out) + "\n"

with open(path, "w", encoding="utf-8", newline="") as f:
    f.write(out.replace("\n", newline))
```

This gives back the same text for all but two files, `_treasure.are.json` and `_treasurebaseitm.are.json`. Those were edited by hand with tabs.

`json.dump` keeps the order you give it, so put new fields in the right alphabetical place.

### Line endings and encoding

- Files are UTF-8 with LF in git. `.gitattributes` has `* text=auto`.
- With `core.autocrlf=true` on Windows they're CRLF on disk. Git converts them, so either is fine to commit, but don't mix them in one file.
- The game uses Windows-1252. `nwn_gff` converts from UTF-8, and characters outside Windows-1252, such as emoji, can't be converted. Avoid them.
- Some old scripts contain bytes that aren't valid UTF-8. Read `.nss` files as Windows-1252 or Latin-1, and don't let an editor convert them.

## Adding a file

1. Copy a similar file and rename it. Keep the name to 16 characters.
2. Set `TemplateResRef` to the same name, then the tag, the name and the variables.
3. For an area, copy all three files and add it to `Mod_Area_list`.
4. Palette entries are optional. `PaletteID` only affects where the toolset lists it.
5. Loot items named `weapon`, `armor`, `apparel` or `misc` plus a number below 500, and `potion` plus a number below 90, are picked up by the next treasure seed. See [Seeded databases](building-and-deploying.md#seeded-databases).
6. Run the data tests.
