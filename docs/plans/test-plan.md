# Test plan

The aim is to catch a regression before a player does, so tests come before any refactor. AI and combat behaviour are left out by decision.

## Where each kind of mistake gets caught

| Layer | Catches | Speed |
|---|---|---|
| Data tests | Typos, missing files, broken references, accidental changes to rewards or stock | About a minute |
| Compile | Broken scripts | Part of the data tests |
| Engine suites | Wrong rules, wrong maths, lost saves, start-up failures | A minute or two, plus packing |
| Dev server | Conversations, windows, area transitions, how it feels | By hand |

## Coverage by system

| System | Data | Engine | Still missing |
|---|---|---|---|
| Quests | Yes | Yes | Quest items in personal loot, the six quests hardcoded in `on_mod_load`, custom quest scripts |
| Bounties | Yes | Yes | Reset at login |
| XP | Constants | Yes | Party with henchmen, level cap |
| Rested XP | Constants | Yes | Gain over offline time, house rest |
| Gold prices | No | Yes | Shop open and close |
| Loot odds | Constants | Yes | Boss, semiboss and rare drops, chests, personal loot split |
| Shops | Stock snapshot | Stock exists | Restocking |
| Saved data | Key names | Yes | Logout and login round trip |
| Start-up | Events, areas | Yes | Seed mode |
| Blueprints | Yes | Created | What spawn scripts set |
| Areas and spawns | Yes | Loads | Refresh, random spawns, events |
| Conversations | Yes | No | The plugin can't start them |
| Treasure maps | No | No | Everything |
| Random adventurers | No | No | Everything |
| Housing | No | No | Buying, storage, ownership |
| Death and respawn | No | Yes | Raise Dead and Resurrection, stolen items, petrification |
| Henchmen | Blueprints | Created | Hiring, loot owed |
| AI and combat | Blueprints | Created | Left out on purpose |

## Next suites, in order

1. `test_party_loot`: kills by a party with henchmen, boss and semiboss drops, quest items, loot owed.
2. `test_spawns`: refresh one area and check creatures, treasure and events come back.
3. `test_adventurer`: build a few hundred random adventurers and check level, gear and spells.
4. `test_tmap`: a map for each difficulty has a solution, and digging there pays out.
5. `test_housing`: buy, store, lose and rebuy a house.
6. `test_henchman`: hire, dismiss, die, come back.

## Rules

- A bug gets a failing test before it gets a fix.
- Expected numbers come from the design, or from today's behaviour if there's no design. Work them out by hand in the test. Don't call the function under test to get them.
- Random results are checked as ranges wide enough that a correct build doesn't fail.
- A flaky test gets fixed or removed the same day.
- Refactoring a system waits until its row above has engine coverage.
