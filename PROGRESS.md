# Progress

Read this first. Update it before you stop.

## Current phase

Phase 1, safety net. See the [refactor plan](docs/plans/refactor-plan.md) and the [test plan](docs/plans/test-plan.md).

## Done

- 2026-12-22: data tests, golden snapshots and baselines for everything in `src/`, plus a full compile check. Six deliberately broken files were all caught.
- 2026-12-22: engine tests on a real server in Docker with fake players. Ten suites, 2,622 checks passing, nine known bugs recorded.
- 2026-12-22: `CLAUDE.md`, the docs and both plans.
- 2026-12-22: CI jobs for both kinds of test. The old Ruby tests in `spec/` are gone, since the data tests cover both of them.

- 2026-12-26, branch `more-unit-tests-507` (issue #507): checks for loading screens, climates, the module area list, quests and stages named by scripts and `dlg_q_chk_multi`, and quest variable types. Fixed what they found: 13 loading screens, climates for `northern_east` and `valleyofthedead`, nine Ferron lines that had lost their condition script, a stage list typo, `core_warden_s` `quest2_nohighlight`, and the underground flag on `ud_behold1`, `ud_behold2` and `ud_maker1`. Draft PR #883, not merged yet.

On master, no game files have changed yet.

## Next

1. Open a pull request to master and see the new CI jobs run on GitHub for the first time.
2. Write the next suites on the test plan's list, starting with party loot and spawns.
3. Decide which entries in [known-bugs.md](docs/known-bugs.md) to fix, and in what order.

## Decisions

The full list is in the [refactor plan](docs/plans/refactor-plan.md#decisions).

## Open questions

These are in the [refactor plan](docs/plans/refactor-plan.md#open-questions) too. The live database backup is the one that blocks a deploy.
