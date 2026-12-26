# Reviewing the TFN integration

The changes live under `integrations/roleweaver/`. Neither the TFN sources
nor its workflows need to change. The [build guide](README.md) explains how
to create a separate module and matching service data from current source.

## What to review

| File | Purpose |
| --- | --- |
| `automate.py` and the two root launchers | Check prerequisites, fetch the pinned Add-on, run the build and create a new offline service configuration |
| `stage.py` | Copy the module sources to a fresh workspace, overlay the matching NWNX headers and pack the native module |
| `build.py` | Call the pinned full-world converter, configure the three trusted treasure handlers, optionally attach the new adventurer scripts and verify the output |
| `translate.py` | Wrap eligible dialogue conditions, keep unknown links native and check the dialogue graph, scripts and parameters |
| `seed.py` | Prepare a new service database from the matching review, without connecting to the game or reading a running server |
| `lanterns/` | Six recruitable adventurers, their Academy homes, personal equipment, skills and Nell's occasional battle verses |
| `academy.json`, `village.json` | Two optional Academy residents and eight area chatter presets |
| `checks.py`, `reference.json` | Offline regression checks and a fingerprint of the original deployment |

The [TFN adapter](https://github.com/RoleWeaverInfo/roleweaver-server/tree/97718a5047fe75ead56fde53753e6aa4af88b83e/integrations/frozen-north)
and [world converter](https://github.com/RoleWeaverInfo/roleweaver-server/blob/97718a5047fe75ead56fde53753e6aa4af88b83e/tools/build_frozen_north_test.py)
remain in the Add-on source. They handle the original TFN event chains,
read-only quest queries, shop mapping, creature selection and scripted spawns.
The module-side configuration keeps the original dialogue path for all
converted NPCs. Selecting AI-only mode later can change that behaviour.

## Deployment reference

The original native module was built from TFN commit
`de30ad3e38a2e1bb1307ef9cf83460c5aa2de99e`, using matching NWNX headers.
The contribution is based on `5877e474aaa65fd6840f4a08f83fae2cd66b788f`.
The game content under `src/` is unchanged between those commits. The
reference header ZIP has SHA-256
`b8b97aeddf9532fa32814b6d0c40dea26190d8c804a0d6b04d9e754d482a2102`.

The hosted build kept 7,862 generated dialogue scripts from the first
conversion. Subsequent patches added recruitment, item use, party orders,
translation, persistent NPC memory, bridge scheduling, locks and traps,
return-home, reconnect and revival support. The normal build compiles all
scripts with one current set of headers and omits a one-time home repair.

The historical check below is optional. It requires the **original native
input** matching `source_sha256` in [reference.json](reference.json), the original
Windows toolchain and both pinned Add-on source revisions. Nasher records a
build date and script compilation can vary between runs. A new native build
will usually have a different hash. Use the normal instructions for new
worlds. In the clean staging check, all 8,504 native resource identifiers
matched the original input, but 92 compiled scripts differed. Validate the
new build in game before deploying. Never substitute a new hash in the
reference file to force a match.

Using the variables from the [manual build](README.md#manual-build-for-maintainers), point `$native` at the original
TFN source checkout containing its original `.build/modules/TFN.mod`.
Use new output paths for the following commands.

```powershell
$old = 'D:\TFNBuild\addon-initial'
$replay = 'D:\TFNBuild\replay'
git clone https://github.com/RoleWeaverInfo/roleweaver-server.git $old
git -C $old checkout --detach e8213983aab248f7eaec1c311eabaf1412604623
python "$tools/build.py" --repo $native --addon $rw --runtime $game --includes $headers --compiler $compiler --world rwfrozennorth --output $replay --lanterns --dm-spawns --legacy-homes --translate --replay-addon $old
python "$tools/checks.py" --addon $rw --build $replay
```

Replay recompiles the original conversation wrappers with their old includes
and restores the historical order of archive entries. It fails if the final
module differs from the recorded deployment. Keep this output offline or
use an isolated test server with its own Redis and data. The historical
namespace belongs to an existing world.

### Reference results

- 504 areas, 865 placed NPCs and 89 reusable NPC blueprints, including 35 merchants.
- 8,136 excluded entries. Native scripts, store definitions and quest journals
  are compared against the input. The source and result contain 5,753 resources
  in the converter's protected categories.
- 415 prepared dialogues, 32,922 prepared links and 2,338 links left native.
  Translation uses 20,318 compiled condition wrappers.
- 45,118 resources in the final module. No server vault, chat history, player
  data, saved characters, credentials, live configuration, database or compiled
  game file is distributed through this patch.

## Test the launchers

Run `python -m unittest discover -s integrations/roleweaver/tests -b` from the
repository root for the offline tests. They cover argument validation, missing
dialogue data, failure handling and configuration. They need no game files.
For a full test use the [one-command build](README.md#build-with-one-command)
on each platform and verify the module, configuration and seed together.

## Staging acceptance

- [ ] Pack and start an unmodified TFN test instance. Check that it has no new
      startup requirement. Keep its data separate from the enhanced instance.
- [ ] Start the enhanced test instance. Check the bridge, Redis connection and
      plugin status. Confirm the 954 profiles and eight optional Academy NPCs
      for the reference dataset.
- [ ] Start and turn in a native quest. Verify a companion knows only reached
      journal information. Compare quest rewards against the standard module.
- [ ] Check Berna's stock, appraisal and purchase flow. Use two characters to
      check personal loot remains separate after a recruit picks a lock.
- [ ] Test a detected trap, healing, spell use, inventory and a short
      disconnect. Revive a fallen character in place and check their party.
      Respawn and verify only stranded recruits return home.
- [ ] Check conversation choices with two viewer languages. Confirm a
      conditional quest branch executes exactly once.
- [ ] Stop only the AI service on the isolated instance. Test native dialogue,
      stores and quest hand-ins with NWNX and Redis still running. Check AI
      recovery after restart. Do not assume automatic fallback in AI-only mode.
