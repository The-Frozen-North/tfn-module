# Henchmen, followers and pets

| | Henchman | Follower | Pet |
|---|---|---|---|
| Who | 12 named characters, `hen_*` | Any creature with int `follower` = 1 | Familiars, companions, house pets |
| Levels with the PC | Yes | No | By class level |
| Counts for loot | Yes | No | No |
| Shares XP | Yes | Yes | No |
| Can be rehired | Yes, returns to a spawn point | No, destroyed when dismissed | |
| Code | [inc_henchman](../../src/nss/inc_henchman.nss), `hen_*` | [inc_follower](../../src/nss/inc_follower.nss), `fol_*` | [pet_tweak](../../src/nss/pet_tweak.nss), [inc_housing](../../src/nss/inc_housing.nss) |

The engine limit is raised to 999 at boot. The real limit is the persuade check, which gets harder with each hire.

## Henchmen

| Spawn area | Henchmen |
|---|---|
| `core_blade` | Daelan, Sharwyn, Tomi, Linu |
| `acad_lobby` | Bim |
| `highcliff_inn` | Dorna, Mischa, Xanos |
| `lith_temple` | Valen, Nathyrra |
| `pl_barracks` | Grimgnaw, Boddyknock |

`hen_bishop` has a blueprint and dialog but no spawn point, and none of the lists include him.

### Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Waiting: hen_respawn creates at spawn point
    Waiting --> Hired: hen_hire or persuade
    Hired --> Hired: hen_scale matches PC level
    Hired --> Dead: killed
    Dead --> Hired: revived
    Dead --> Gone: master respawns or stays away
    Hired --> Gone: dismissed, or master away 5 minutes
    Gone --> Waiting: hen_respawn
```

- [hen_respawn](../../src/nss/hen_respawn.nss) is the `heartbeat_script` of `core_blade`. It recreates any of the 12 that don't exist anywhere, at `<resref>_spawn_point`.
- The first hire is free. After that it's persuade DC 11 + 6 per henchman ([hen_hirepe](../../src/nss/hen_hirepe.nss)), with 15 minutes between failed tries.
- The master is stored on the module as `<resref>_master`, holding the PC's UUID. It survives a relog and is lost on a restart.
- `ScaleHenchman` levels the henchman to the PC, minimum 2, and adds gear bonuses by level. [hen_scale](../../src/nss/hen_scale.nss) calls it.
- `CheckMasterAssignment` dismisses a henchman after 50 heartbeats without a master. `RehireHenchman` reattaches them at login.
- On dismissal, `DismissHenchman` sells their personal loot to a pawnshop and destroys them after 10 seconds.
- They can be revived three times by standing near them out of combat. After that they need raise dead.

Killing a commoner or defender makes non-evil henchmen and followers leave.

### Blueprint

Copy an existing one, such as [hen_daelan](../../src/utc/hen_daelan.utc.json).

| Field | Value |
|---|---|
| Tag and resref | Both `hen_<name>` |
| Class | Level 1, single class |
| Event scripts | The `j_ai_*` set. Normal creatures use `ai_*` |
| `heartbeat_script` | `hen_scale` (Mischa uses `hen_mischa`) |
| `ability` | Int, ability constant boosted as they level. 0 is strength |
| `battlecry_script` | `hen_bc_<name>`, optional |
| `questN` | Quest variables, optional |

### How to add a henchman

1. Create the blueprint and the dialog. The dialog uses `hen_chk_hired`, `hen_chk_master`, `hen_none_hire`, `hen_chknone`, `hen_chkpecd`, `hen_hirepe` and `hen_dismiss`, so copy an existing one.
2. Place a waypoint tagged `hen_<name>_spawn_point`.
3. Add the resref to `hen_respawn.nss`.
4. Add the tag to the `DoRevive` list in [on_mod_heartb.nss](../../src/nss/on_mod_heartb.nss).
5. In `inc_henchman.nss`, update `GetHenchmanCount`, `RehireHenchman`, `ClearDeadHenchman` and `GetPawnshopForHenchman`. Add a case to `ScaleHenchman` if they multiclass.
6. Optionally add lines to [hen_banter.nss](../../src/nss/hen_banter.nss).
7. On a dev server, test hire, level up, death, revive, relog and dismissal.

Missing one of the lists in steps 3 to 5 fails quietly. For example, a henchman left out of `RehireHenchman` won't rejoin after a relog.

## Followers

Blueprints with `follower` = 1: `adventurer`, `adventurervet`, `drow_rebel`, `merc_kendrack`, `militia`, `paladin` and `paladin_vet`. A rescued ranger gets it from [hb_rangerhelpme](../../src/nss/hb_rangerhelpme.nss).

- `SetFollowerMaster` stores the PC's UUID on the creature as `master`, sets the tag to `follower`, swaps in the `j_ai_*` scripts and sets `no_credit`.
- Area cleanup skips creatures with `master` set.
- [fol_hirepe](../../src/nss/fol_hirepe.nss) uses the creature's `persuade_dc`. [fol_hirepem](../../src/nss/fol_hirepem.nss), used by militia, is DC 10 + 6 per follower.
- [fol_heartb](../../src/nss/fol_heartb.nss) reattaches a follower to its master, or dismisses it after 25 heartbeats alone.
- `DismissFollower` puts the `ai_*` scripts back and destroys the creature after 10 seconds.

To make a creature hireable, set `follower` = 1 and give it a dialog that uses the `fol_*` scripts. The militia dialog is a good one to copy.

## Pets

`pet_tweak` adjusts familiars and animal companions by appearance and the master's class levels. The summon scripts run it, and it stores the creature on the master as `pet`. `DestroyPet` in [inc_general](../../src/nss/inc_general.nss) removes it when the master dies.

House pets are separate. `AdoptPet`, `SpawnPet` and `AbandonPet` in `inc_housing.nss` manage up to three per CD key, saved in that key's campaign database. They appear at `PET_WP1` to `PET_WP3` in the player's house.

## Pitfalls

- Don't give another creature a resref starting with `hen`. Loot, area set-up and DM spawn checks all go by that prefix. (`hen_pavel` in `acad_train` is an existing exception.)
- Because `SetFollowerMaster` changes the tag, `GetObjectByTag` with the original tag stops finding a hired creature.
- `hen_scale` calls `ScaleHenchman` twice and acts on the second result, which is false because the first call did the work. As a result `AI_SetUpSpells` doesn't seem to run after a level up.
- The visibility loops in `SetMaster` and `ClearMaster` use `oPlayer` where `oParty` looks intended, so other party members don't get the update.
- `on_client_exit` changes the henchman list while looping over it, see [module start-up](module-startup.md#pitfalls).
