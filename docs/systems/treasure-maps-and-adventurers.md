# Treasure maps and random adventurers

## Treasure maps

The code is mostly in [inc_treasuremap.nss](../../src/nss/inc_treasuremap.nss). Every possible dig site is worked out ahead of time and stored, with its drawings, in the `tmapsolutions` campaign database. A map item only holds a puzzle ID and a difficulty.

> Never delete the `tmapsolutions` database or its dump. Puzzle IDs would be reassigned and every map players own would point somewhere else. To force a redraw, run `update treasuremaps set tilehash=0` and reseed.

```mermaid
flowchart LR
    A[Seed run: seed_treasuremap] --> B[(tmapsolutions)]
    C[Creature loot or purchase] --> D[Map item: puzzle ID and difficulty]
    B --> D
    D --> E[Player uses map: is_treasuremap]
    E --> F[NUI drawing]
    F --> G{Dig within tolerance?}
    G -- no --> F
    G -- yes --> H[Chest for 5 minutes]
    H --> I[Loot, 15% chance of another map]
```

### Generation

[seed_treasuremap.nss](../../src/nss/seed_treasuremap.nss) goes through every area that passes `CanAreaHaveTreasureMaps`:

- `cr` is above 0
- `notreasuremaps` isn't set
- the area is natural, or has `treasuremaps` = 1
- it has at least one transition

It aims for 0.025 puzzles per tile, minimum one. A site must be walkable, at least 15 m from any `TreasureMapAvoid15m` waypoint, and have a path to more than half of the area's transitions. Each site gets four drawings that show less of the terrain as difficulty goes up.

The current dump has 771 puzzles across 105 areas. A puzzle is redone when the area's CR, tiles or eligibility change. Code comments put a full run at about 4 hours, because each drawing scans up to 100 by 100 points.

### Drops and selection

| Source | Chance |
|---|---|
| Normal kill | 0.4% |
| Semiboss | 4% |
| Boss | 10% |
| Low treasure | None |
| Treasure map chest | 15% |

The area's `treasuremap_multiplier` scales these. [dlg_andriel_act](../../src/nss/dlg_andriel_act.nss) sells maps at about the buyer's level.

Map CR is clamped to 3 to 15. Difficulties 1 to 3 have a 31% chance each and difficulty 4 has 7%. Most maps point somewhere near where they dropped, using the `areadistances` DB. 15% are fully random, as are maps with fewer than five valid areas nearby.

### Digging and rewards

`DigForTreasure` allows 5 m of error plus 5% per Search rank. Players can't dig in combat or mounted, and there's a 6 second cooldown. The chest is tied to the digger's CD key and lasts 5 minutes. A map found in a chest is harder than the one before it.

### Making an area eligible

1. Set `cr`. For an interior or urban area add `treasuremaps` = 1.
2. Put `TreasureMapAvoid15m` waypoints on spots where digging makes no sense.
3. Reseed and commit `seeded_database/tmapsolutions.txt`. It's about 68 MB.
4. Set `treasuremaptext` if the area name is a poor hint.

## Random adventurers

[inc_adventurer.nss](../../src/nss/inc_adventurer.nss) builds these NPCs from one bare blueprint, `adventurer`:

1. `SelectAdventurerHD` uses the area's `adventurer_hd`, or `cr` if that's under 3.
2. `SelectAdventurerPath` picks one of 51 `ADVENTURER_PATH_*` builds by weight.
3. `AdvanceCreatureAlongAdventurerPath` sets race, alignment, abilities, levels, feats and skills.
4. `EquipAdventurer` gives gear by level. Casters use spellbooks from the `randspellbooks` DB.

| Source | Result |
|---|---|
| `eve_adventure` | One adventurer who can be hired as a [follower](henchmen-and-followers.md#followers) |
| `eve_advparty` | One to five members. 30% are hostile assassins, the rest are friendly |
| Rest ambush | 3% chance of an assassin party instead, for PCs of level 3 and up who have a sender after them |

Bigger parties have lower levels each: one member gets area HD + 3, five get HD - 1 or - 2. Level is capped at 12.

Assassins need a sender. [inc_adv_assassin.nss](../../src/nss/inc_adv_assassin.nss) picks one from the target's quest progress, so a new character has no one after them. An `assassinnote` item naming the sender drops through [ondeath_assnote](../../src/nss/ondeath_assnote.nss).

Party state is kept in locals on each member: `adventurer_leader`, `adventurer_party_size`, `adventurer_partyN`, `adventurer_party_type`, `adventurer_party_target` and `adventurer_party_sender`. Members spawn over about two seconds, so don't expect the full party in the same script call.

### Adding a path

1. Add an `ADVENTURER_PATH_*` constant and raise the highest-path constant.
2. Add its weight, plus its cases for race, class, abilities, feats, skills and equipment.
3. For a new caster type, turn on `SEED_SPELLBOOKS` in `on_mod_load.nss` for one seed run.

## Pitfalls

- `SelectAdventurerPath` is off by one. Each path gets the previous path's weight, the first is almost never picked, and about 1% of rolls run past the end and fall back to a random simple class.
- `SelectBountyHunterGroupHD` gives unreachable PCs (distance -1) the highest weight.
- In `DigForTreasure` the wooden plank message is always overwritten by the loose stone one.
- `seed_treasuremap` reuses its query variable when it deletes a bad puzzle. From reading the code, later puzzles in that area then go unchecked.
- `eve_ranger` sets the conversation on the waypoint instead of the ranger.
- Distances are only as fresh as the last seed. An unseeded area counts as unreachable.
