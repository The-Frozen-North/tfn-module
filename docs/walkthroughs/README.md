# Walkthroughs

Real issues from the tracker, worked through with only the docs and `tools/lookup.py`. Each shows the commands, what they printed, and the reasoning, step by step as in [workflow.md](../workflow.md).

| Issue | Kind | Ends with |
|---|---|---|
| [#846 Bless Weapon damage](846-bless-weapon.md) | Balance change to a spell | A one-line change, verified on a real server: the check failed first, then passed. Plus an in-game check |
| [#658 Ferry price](658-ferry-price.md) | Bug report about dialogue and gold | Already fixed in 2023. Suggest closing |
| [#596 Includes with capitals](596-include-case.md) | A new data check | A five-line test, proven to catch the problem |

None of these changes are committed. Line numbers and outputs are from December 2026 and will drift. If you do one of these issues for real, check each step again rather than copying the result.
