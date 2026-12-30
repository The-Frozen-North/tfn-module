# Progress

Read this first. Update it before you stop.

## Current phase

Phase 1, safety net. See the [refactor plan](docs/plans/refactor-plan.md) and the [test plan](docs/plans/test-plan.md).

## Done

- 2026-12-22: data tests, golden snapshots and baselines for everything in `src/`, plus a full compile check. Six deliberately broken files were all caught.
- 2026-12-22: engine tests on a real server in Docker with fake players. Ten suites, 2,622 checks passing, nine known bugs recorded.
- 2026-12-22: `CLAUDE.md`, the docs and both plans.
- 2026-12-22: CI jobs for both kinds of test. The old Ruby tests in `spec/` are gone, since the data tests cover both of them.
- 2026-12-28: Replaced the Aurora toolset workflow with the Moonglow Toolset. Removed the nasher unpack scripts and `win_toolset.bat`; `win_moonglow.bat`, `linux_moonglow.sh` and `macos_moonglow.sh` download the latest release into gitignored `.tools/` and open the nasher project directly with the repo's `override/` as the NWN user override, so there is no unpack step. Data tests pass; no game files changed.
- 2026-12-28: Start-up benchmarks and dev speed-ups. A full dev server is now ready in about 20 s (about 40 s without the shortcuts: `on_mod_load` finished around 22 s, then the 5-second-delayed `InitializeAllHouses()` blocked the first heartbeat); a 13-area dev module is ready in about 7 s. Two normal environment switches control the start-up shortcuts: `TFN_SKIP_PRETTIFY=1` skips the cosmetic prettify placeables and `TFN_FAST_READY=1` calls `mod_check_init` directly instead of waiting for a heartbeat. The dev compose files and the engine tests set both; servers that leave them unset keep the old behaviour. `win_build_dev_module.bat` / `tools/dev_module.py` build a dev module with only selected areas. Data and engine tests pass.
- 2026-12-29: A control panel for Windows and macOS in `tools/control_panel`, opened with `win_control_panel.bat` or `macos_control_panel.command`. It replaces the `win_*.bat` and `macos_*.sh` scripts, apart from the Moonglow ones, and the two macOS compose files; the Linux scripts are unchanged. `control-panel.yml` tests it on GitHub's Windows and macOS runners, with a real build but no server, since they have no Docker.
- 2026-12-29: Fixed the control panel test that failed on macOS now and then. nasher stops reading as soon as the compiler exits, so a build could fail without saying why. The panel now asks the compiler again and shows the real error.
- 2026-12-30: Spell and feat descriptions we change are now shown in the player's own language (German, Spanish, French, Italian, Polish). They were English for everyone. Knock and the three invisibility spells went back to the game's own text. No spell changed.

The only other game files changed so far are start-up timing in `on_mod_load.nss` and `mod_check_init.nss`. No gameplay has changed.

## Next

1. Open a pull request to master and see the new CI jobs run on GitHub for the first time.
2. Write the next suites on the test plan's list, starting with party loot and spawns.
3. Decide which entries in [known-bugs.md](docs/known-bugs.md) to fix, and in what order.

## Decisions

The full list is in the [refactor plan](docs/plans/refactor-plan.md#decisions).

## Open questions

These are in the [refactor plan](docs/plans/refactor-plan.md#open-questions) too. The live database backup is the one that blocks a deploy.
