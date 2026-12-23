# Progress

Read this first. Update it before you stop.

## Current phase

Phase 1, safety net. See the [refactor plan](docs/plans/refactor-plan.md) and the [test plan](docs/plans/test-plan.md).

## Done

- 2026-12-22: data tests, golden snapshots and baselines for everything in `src/`, plus a full compile check. Six deliberately broken files were all caught.
- 2026-12-22: engine tests on a real server in Docker with fake players. Ten suites, 2,622 checks passing, nine known bugs recorded.
- 2026-12-22: `CLAUDE.md`, the docs and both plans.
- 2026-12-22: CI jobs for both kinds of test. The old compile check in `spec/` could never fail and never compiled anything on Linux. Both are fixed.

No game files have changed yet.

## Next

1. Open a pull request to master and see the new CI jobs run on GitHub for the first time.
2. Write the next suites on the test plan's list, starting with party loot and spawns.
3. Decide which entries in [known-bugs.md](docs/known-bugs.md) to fix, and in what order.

## Decisions

The full list is in the [refactor plan](docs/plans/refactor-plan.md#decisions).

## Open questions

These are in the [refactor plan](docs/plans/refactor-plan.md#open-questions) too. The live database backup is the one that blocks a deploy.
