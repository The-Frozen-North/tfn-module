# Progress

Read this first. Update it before you stop.

## Current phase

Phase 1, safety net. See the [refactor plan](docs/plans/refactor-plan.md) and the [test plan](docs/plans/test-plan.md).

## Done

- 2026-12-22: data tests, golden snapshots and baselines for everything in `src/`, plus a full compile check. Six deliberately broken files were all caught.
- 2026-12-22: engine tests on a real server in Docker with fake players. Ten suites, 2,622 checks passing, nine known bugs recorded.
- 2026-12-22: `CLAUDE.md`, the docs and both plans.
- 2026-12-22: CI jobs for both kinds of test. The old Ruby tests in `spec/` are gone, since the data tests cover both of them.
- 2026-12-28: docs for smaller models: [workflow](docs/workflow.md), [recipes](docs/recipes.md), [pitfalls](docs/pitfalls.md), [finding things](docs/finding-things.md), [glossary](docs/glossary.md), three [walkthroughs](docs/walkthroughs/README.md), and the search helper `tools/lookup.py` with its tests.
- 2026-12-28: [verification standard](docs/verification.md). `run.py --boot` starts the server and checks the log, every engine run fails on a new script error, `--plain-image` runs what it can without the test image, and `test_spells` checks what Bless Weapon puts on a weapon.

No game files have changed yet.

## Next

1. Open a pull request to master and see the new CI jobs run on GitHub for the first time.
2. Write the next suites on the test plan's list, starting with party loot and spawns.
3. Decide which entries in [known-bugs.md](docs/known-bugs.md) to fix, and in what order.

## Decisions

The full list is in the [refactor plan](docs/plans/refactor-plan.md#decisions).

## Open questions

These are in the [refactor plan](docs/plans/refactor-plan.md#open-questions) too. The live database backup is the one that blocks a deploy.
