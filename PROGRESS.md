# Progress

Read this first. Update it before you stop.

## Current phase

Phase 1, safety net. See the [refactor plan](docs/plans/refactor-plan.md) and the [test plan](docs/plans/test-plan.md).

## Done

- 2026-12-22: data tests, golden snapshots and baselines for everything in `src/`, plus a full compile check. Six deliberately broken files were all caught.
- 2026-12-22: engine tests on a real server in Docker with fake players. Ten suites, 2,622 checks passing, nine known bugs recorded.
- 2026-12-22: `CLAUDE.md`, the docs and both plans.
- 2026-12-22: CI jobs for both kinds of test. The old Ruby tests in `spec/` are gone, since the data tests cover both of them.
- 2026-12-25: on branch `pr-882`, [Role Weaver](docs/systems/roleweaver.md) is part of the module, so NPCs can talk with AI. The 12 henchmen and players' familiars use it. They can wave, bow and salute, and whoever hired a henchman can ask about the quests in their journal. `TFN_ROLEWEAVER=y` turns it on, and it's off by default. It's Role Weaver's own code, brought in as `rw_*` scripts and the `roleweaver` folder. The service is nearly untouched and the scripts are cut down a lot. It replaces PR 882's separate module and its eight new characters. This is the first change to game scripts: a line in `on_mod_load`, a branch in `on_nwnx_chat` and the `rw_*` scripts. No areas, dialogue or blueprints changed. Tested with it on, using a fake player and a local model. A real player typing in chat hasn't been tested yet.
- 2026-12-26: much more for the talking NPCs to go on, in `roleweaver/npcs.json`. There's common knowledge about Neverwinter and the North, and each henchman has a past, opinions and thoughts about the others, taken from their own dialogue. Some stories they only tell whoever hired them, and four henchmen go by how far the player is in their personal quest. Familiars know the common knowledge too. Only the service changed, no game scripts. Tried on all 12 with a local model.
- 2026-12-28: on `pr-882`, players can turn AI talk off for themselves in Player Options (`option_rw_off`, per account). Henchmen and familiars hear Talk up to 20 metres away with line of sight, up from 10. They also listen in party chat, from any distance with no line of sight, and answer the whole party there. Ordinary NPCs still have no AI. pytest passes; the engine suite has new checks but wasn't run.
- 2026-12-28: Replaced the Aurora toolset workflow with the Moonglow Toolset. Removed the nasher unpack scripts and `win_toolset.bat`; `win_moonglow.bat`, `linux_moonglow.sh` and `macos_moonglow.sh` download the latest release into gitignored `.tools/` and open the nasher project directly with the repo's `override/` as the NWN user override, so there is no unpack step. Data tests pass; no game files changed.
- 2026-12-28: Start-up benchmarks and dev speed-ups. A full dev server is now ready in about 20 s (about 40 s without the shortcuts: `on_mod_load` finished around 22 s, then the 5-second-delayed `InitializeAllHouses()` blocked the first heartbeat); a 13-area dev module is ready in about 7 s. Two normal environment switches control the start-up shortcuts: `TFN_SKIP_PRETTIFY=1` skips the cosmetic prettify placeables and `TFN_FAST_READY=1` calls `mod_check_init` directly instead of waiting for a heartbeat. The dev compose files and the engine tests set both; servers that leave them unset keep the old behaviour. `win_build_dev_module.bat` / `tools/dev_module.py` build a dev module with only selected areas. Data and engine tests pass.
- 2026-12-29: A control panel for Windows and macOS in `tools/control_panel`, opened with `win_control_panel.bat` or `macos_control_panel.command`. It replaces the `win_*.bat` and `macos_*.sh` scripts, apart from the Moonglow ones, and the two macOS compose files; the Linux scripts are unchanged. `control-panel.yml` tests it on GitHub's Windows and macOS runners, with a real build but no server, since they have no Docker.
- 2026-12-29: Fixed the control panel test that failed on macOS now and then. nasher stops reading as soon as the compiler exits, so a build could fail without saying why. The panel now asks the compiler again and shows the real error.
- 2026-12-31: Merged PR 882 (Role Weaver) into master. pytest passes.

The only gameplay change so far is Role Weaver, off by default. Other game files changed only for start-up timing and its hooks in `on_mod_load.nss` and `on_nwnx_chat.nss`.

## Next

1. Push master and see the new CI jobs run on GitHub for the first time.
2. Write the next suites on the test plan's list, starting with party loot and spawns.
3. Decide which entries in [known-bugs.md](docs/known-bugs.md) to fix, and in what order.

## Decisions

The full list is in the [refactor plan](docs/plans/refactor-plan.md#decisions).

## Open questions

These are in the [refactor plan](docs/plans/refactor-plan.md#open-questions) too. The live database backup is the one that blocks a deploy.
