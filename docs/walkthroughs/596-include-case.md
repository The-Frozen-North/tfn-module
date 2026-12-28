# Walkthrough: issue #596, includes with capitals

Adding a data check. Written in December 2026 against commit `5877e47`. The check below was run and works, but isn't committed.

## The issue

> **Add unit test to check if a script has an include with uppercase characters**
> This causes linux to fail compilation

## 1. Say what changes

"pytest fails when a script has `#include "Inc_Gold"` instead of `#include "inc_gold"`, so the problem is caught before it breaks the Linux build."

## 2. Sort it

A new check: go ahead ([workflow.md](../workflow.md#2-what-kind-of-task-is-it)).

## 3. Is it done already?

```
grep -n "lower" tests/test_scripts.py
```

`test_includes_exist` already checks that each include exists, but it compares lower-cased names (`i.lower() not in names`), so a capitalised include passes. Nothing checks the case.

Are there any today?

```
grep -n '#include *"[^"]*[A-Z]' src/nss/*.nss
```

```
src/nss/j_ai_onheartbeat.nss:441:#include "J_INC_HEARTBEAT"
src/nss/j_inc_other_ai.nss:22:    This is included, by #include "J_INC_OTHER_AI" in other AI files.
src/nss/nw_c2_gatedbad.nss:13://#include "NW_O2_CONINCLUDE"
```

All three are inside comments, which the compiler ignores. So the check must ignore comments too. `tfn.script(path)` in `tests/tfn.py` returns a script with its comments removed, and `test_includes_exist` already uses it.

## 4. Write the check

Put it in `tests/test_scripts.py`, straight after `test_includes_exist`, copying its shape:

```python
@by_name(ALL)
def test_includes_are_lowercase(path):
    upper = [i for i in re.findall(r'^\s*#include\s+"([^"]+)"', tfn.script(path), re.M) if i != i.lower()]
    assert not upper, f"includes with capitals break the build on Linux: {upper}"
```

- `@by_name(ALL)` runs it once per script, named after the script, so a failure names the file.
- No baseline is needed, because no script fails it today.

## 5. Prove it catches the problem

Make a broken script, run only the new check on it, then delete it:

```
printf '#include "INC_GOLD"\nvoid main(){}\n' > src/nss/zz_tmp_case.nss
python -m pytest tests/test_scripts.py -k "lowercase and zz_tmp"
rm src/nss/zz_tmp_case.nss
```

```
E       assert not ['INC_GOLD']
1 failed
```

Then the real run:

```
python -m pytest tests/test_scripts.py -k lowercase
```

```
2264 passed
```

## 6. Verify and finish

This change touches tests only, no game files, so levels 1 and 2 of [verification.md](../verification.md) cover it. The server checks would run the same module as before.

- Verified: the check failed on a deliberately broken script and passed on the real ones (step 5).
- Run the whole suite: `python -m pytest`, and read the summary line.
- Add the check to the `test_scripts.py` row in [testing.md](../testing.md#data-tests): "includes written in lower case".
- Branch `include-case-test-596`, pull request "Check that includes are lower case (#596)". In the description: what it checks, that no script fails it today, and that commented-out includes are ignored on purpose.

## What made this quick

- Reading the test next to where the new one goes, and copying its shape.
- Checking what the repo has today before deciding how strict the check is.
- Breaking a file on purpose to see the check fail.
