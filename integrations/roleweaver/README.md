# Optional Role Weaver integration for The Frozen North

This is a contribution for TFN maintainers. The stock Nasher targets, source
files, seeded databases and launch scripts are unchanged. Run the tools here
only to build a separate `TFN-RoleWeaver.mod`. The standard build runs without
Role Weaver.

## What changes in the copy

- The load, chat, NUI and area-entry hooks call TFN's handlers and also connect
  the game to Role Weaver through NWNX and Redis. The adapter restores links for
  eligible residents spawned by TFN's database.
- The converter selects non-hostile characters with authored dialogue. It skips
  marked random spawns and unknown faction matches. **Both** keeps the original
  conversations and adds free chat. The bridge prioritises players in the shared
  pool of 32 active NPC slots.
- TFN retains quest progression, store transactions and rewards. A read-only
  hook shares reached journal entries. Merchant integration uses the existing
  store, customer and appraisal rules. Three approved personal loot handlers
  (`treas_locked`, `treas_fopen`, `treas_open`) still use the player's own interaction.
- The extra Academy residents, their outfits, DM spawn permissions and dialogue
  translation are optional. No AI provider is contacted during the build.
- The external [Server Add-on](https://github.com/RoleWeaverInfo/roleweaver-server)
  owns AI profiles, conversation memory, NPC chatter and the dashboard. Use the
  **source checkout** for builds. The generic release archives omit this adapter.

## Build a test copy

Use Python 3.12, the TFN tools, a complete NWN:EE installation and compatible
NWNX headers. The commands below are for PowerShell at the TFN repository root.
Use a short, private work path with several GB free. The build tools refuse
existing output directories. Keep game content and generated data out of Git.

1. Set `$game` to the installation root containing `data`. Set `$headers` to
   the extracted NWScript headers for your NWNX build. Include the matching
   `nwscript.nss` with NWNXCall declarations. The tested server uses
   8193.37-17 and the 49 NWNX headers from `NWScript-b9be0ed.zip`.
2. Obtain the matching Add-on source. The pin below includes companion orders,
   NPC memory, game bridge recovery, reconnect and revival support.
3. Stage a clean copy of TFN and run the full-world conversion.

```powershell
$game = 'D:\Games\Neverwinter Nights'
$headers = 'D:\nwnx\nwscripts'
$rw = 'D:\TFNBuild\addon'
$native = 'D:\TFNBuild\native'
$out = 'D:\TFNBuild\converted'
$tools = 'integrations/roleweaver'
$compiler = 'tools/win/nwnsc/nwnsc.exe'

git clone https://github.com/RoleWeaverInfo/roleweaver-server.git $rw
git -C $rw checkout --detach 97718a5047fe75ead56fde53753e6aa4af88b83e
python "$tools/stage.py" --includes $headers --output $native
python "$tools/build.py" --repo $native --addon $rw --runtime $game --includes $headers --compiler $compiler --world tfn_staging --output $out --lanterns --dm-spawns --translate
python "$tools/checks.py" --addon $rw --build $out
```

Stop on any error. A completed build has **both** `build.json` and
`TFN-RoleWeaver.mod` in the output directory. Leave all other intermediate
modules, scripts and overrides in the build folder. The compiled output can be
large. Thousands of scripts are generated, so allow time for compilation.

If you already have a matching native build, skip staging and set `$native`
to the TFN checkout with `.build/modules/TFN.mod` and `src/nss`. To use a
different toolchain, run `stage.py --stage-only` with the same paths and pack
the `mod` target in that copy. Older NWNX bytecode is rejected by the adapter.
A rebuild can change NPC identities because the original module checksum
participates in the profile IDs. Always pair profiles with the exact build.

| Build option | Effect |
| --- | --- |
| No extra flags | Original TFN NPCs, companion orders, quest, merchant and loot integration |
| `--lanterns` | Include equipment, skills and bard behaviour for six recruitable level 3 adventurers |
| `--dm-spawns` | Enable the module's temporary and persistent DM spawning hooks. The service must also allow them. |
| `--translate` | Prepare supported dialogue links for the optional RWTranslation plugin. Keep unknown conditions native. |
| `--jobs 4` | Limit parallel supplemental script compilation. Choose 1 through 8. |

## Prepare the service data

For a **new staging instance only**, run the following command before starting
the service. It creates a new private data directory alongside your future
`config.json`. It never reads a live instance or connects to a provider.

```powershell
python "$tools/seed.py" --addon $rw --build $out --data 'D:\TFNBuild\instance\data' --academy --place
```

The seed applies the review, enables companion AI and installs Village Life
presets for eight areas. The six Winter Lanterns are included when the build
has `--lanterns`. The seed option `--academy` also adds Picka Picklepot and
Professor Quibble Quillington. Use `--place` with a DM-spawn build to restore
the extras in the Academy. Omit it to let a DM place them manually.

The seed contains a fresh identity salt. Treat its output as private. Never
use this procedure to replace existing memories or player preferences. On an
existing world, back up and test a migration on an isolated copy first.
Keep the native TFN databases separate from the Add-on data.

## Run on a test server

1. Use an isolated copy of the normal [TFN server](../../docs/building-and-deploying.md),
   including its own database, vault, override, saves and server ports. Stage the
   converted file as `modules/TFN.mod` **only in this copy**. Keep the unconverted
   build. Do not run the normal build over this test installation.
2. Configure compatible NWNX Core, Chat, Events, Creature, Redis, Player, Item,
   Dialog and Util plugins. Point the game and Add-on at the same private Redis.
   Keep the dashboard and Redis off public interfaces. For per-viewer translation,
   follow the [native plugin guide](https://github.com/RoleWeaverInfo/roleweaver-server/blob/97718a5047fe75ead56fde53753e6aa4af88b83e/extensions/nwnx_translation/README.md)
   for the matching Linux x86-64 build and enable translation in the dashboard.
3. Copy the seeded `data` directory privately to the new instance. Copy the
   Add-on's `config.example.json` to `config.json` beside `data`. Set `world_id`
   and `redis_prefix` to the values from `build.json`. Keep
   `placement_owner` set to `world`. For the Academy placements set
   `allow_dm_spawn` and `allow_persistent_spawn` to true. Select unused
   `web_port` and `redis_port` values matching your test environment.
4. From the pinned Add-on checkout, run
   `python3 -m roleweaver.web --config /path/to/instance/config.json`.
   Configure a private dashboard login and your provider locally. Start the game
   and confirm bridge health. The module already includes the game hooks.
   Installing a second generic bridge can duplicate or replace TFN handlers.
5. Follow the [review checklist](REVIEW.md) before switching any live instance.
   To roll back, stop the test services and restore the matching module,
   Add-on and data backups together.

TFN retains its [AGPL licensing](../../LICENSE.md). Make the matching modified
source and build instructions available to players. The Add-on, NWNX and NWN
runtime remain separate dependencies. No live database, game binary, access
key or player record accompanies this integration.
