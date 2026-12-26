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

## Build with one command

For the standard `TFN.mod`, keep using [TFN's usual build](../../docs/building-and-deploying.md).
The two optional launchers below run the same five steps in a **new directory**.
They fetch the pinned Add-on, pack TFN with matching headers, convert the
world, validate the result and prepare a private service instance with AI
initially offline. They never start, stop or deploy to a server.

### Before you start

- Install Python 3.12 or newer and Git. On x86-64 Linux, install the SQLite
  runtime (`libsqlite3-0` on Ubuntu). Use a Git checkout with executable
  permissions on the bundled Linux tools.
- Locate a full NWN:EE installation including `data/nwn_base.key`,
  `data/nwn_retail.key` and `lang/en/data/dialog.tlk`. Use the directory **above**
  `data`. The dialogue table supplies text needed for NPC memory.
- Obtain the NWScript headers matching your NWNX server. Put the `nwnx_*.nss` files and matching `nwscript.nss` with
  `NWNXCall` and `NWNXPushInt` declarations in one folder. The reference
  build used 8193.37-17 and 49 headers from `NWScript-b9be0ed.zip`.
- Choose a private workspace with several GB free, outside the TFN, Add-on,
  header and game directories. Use short paths on Windows. Each build needs
  a new directory. Keep the results out of Git.

From the TFN repository root, run **one** of these commands. Replace the
example paths with your own. Running the launcher with no arguments in a
terminal prompts for the two paths.

**Windows PowerShell**

```powershell
.\win_build_roleweaver.bat --runtime "D:\Games\Neverwinter Nights" --includes "D:\nwnx\nwscripts"
```

**Linux**

```bash
./linux_build_roleweaver.sh --runtime "$HOME/Games/Neverwinter Nights" --includes "$HOME/nwnx/nwscripts"
```

Use `--check` to check local prerequisites without creating files, contacting
GitHub or compiling. Run again without that flag to build. Use `--help` for
all options. The launchers accept `NWN_ROOT` and `NWNX_HEADERS` in place of
the two path arguments. Set `RW_PYTHON` to a Python executable if needed.

### Choose what to include

With no extra flags, the conversion includes eligible TFN NPCs, merchants,
quest context, personal loot support and companion orders. To add the six
adventurers, both custom Academy residents, DM spawning, initial placements
and translation support, append the following to either command.

```text
--lanterns --academy --dm-spawns --place --translate
```

| Option | Effect |
| --- | --- |
| `--world tfn_demo` | Choose a unique world ID and Redis prefix. Default is `tfn_staging`. Use 1–24 lowercase letters, digits or underscores, starting with a letter. |
| `--output PATH` | Use a new directory instead of the default `TFNBuild/<world>-<timestamp>` under your home directory. |
| `--addon PATH` | Fetch the pinned commit from a local Add-on Git repository instead of GitHub. A ZIP or an installed release lacks the required Git history. |
| `--lanterns` | Include six recruitable level 3 adventurers with their skills, equipment and bard behaviour. |
| `--academy` | Include Picka Picklepot and Professor Quibble Quillington. |
| `--dm-spawns` | Enable temporary and persistent DM spawning in the module and generated service configuration. |
| `--place` | Place the selected extras in the Academy. Requires `--dm-spawns` and either `--lanterns` or `--academy`. |
| `--translate` | Prepare supported dialogue links. Install RWTranslation separately before enabling translation. |
| `--jobs 4` | Use 1–8 workers for the supplemental scripts. |

### Find your build

Allow time for several thousand scripts to compile. Wait for **Setup complete**
and a successful exit. On failure, keep the diagnostics, correct the reported
problem and use a new output directory. An intermediate module alone does
not indicate success.

| Output | Use |
| --- | --- |
| `converted/TFN-RoleWeaver.mod` | AI-enabled copy for a separate test world |
| `converted/build.json` | Module checksum, world ID, Redis prefix and conversion counts |
| `instance/config.json` and `instance/data/` | Private offline settings and matching NPC data for this build |
| `addon/` | The exact Add-on checkout used for the build |
| `native/` | Staged TFN sources and intermediate native module |

Keep the converted module and its matching data together. New builds can
assign different NPC IDs. Never overwrite a running world's database,
memories or player preferences with a fresh seed. See
[Run on a test server](#run-on-a-test-server) for deployment.

## Manual build for maintainers

Skip this section if you used a launcher. For a custom toolchain or a
[historical comparison](REVIEW.md), run the steps individually from the
TFN repository root. The values below are PowerShell examples.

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

### Prepare service data manually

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
3. Transfer the generated `instance/` privately. The launcher already sets the
   world ID, Redis prefix and spawning options in `config.json`. For a manual
   build, copy the Add-on's `config.example.json` to `config.json` beside `data`
   and set `world_id` and `redis_prefix` from `build.json`. Keep
   `placement_owner` set to `world`. For the Academy placements set
   `allow_dm_spawn` and `allow_persistent_spawn` to true. Select unused
   `web_port` and `redis_port` values matching your test environment.
4. From the pinned Add-on checkout, run
   `python3 -m roleweaver.web --config /path/to/instance/config.json`.
   Configure a private dashboard login and select your provider locally. The
   generated configuration starts offline and contains no API key. Start the game
   and confirm bridge health. The module already includes the game hooks.
   Installing a second generic bridge can duplicate or replace TFN handlers.
5. Follow the [review checklist](REVIEW.md) before switching any live instance.
   To roll back, stop the test services and restore the matching module,
   Add-on and data backups together.

TFN retains its [AGPL licensing](../../LICENSE.md). Make the matching modified
source and build instructions available to players. The Add-on, NWNX and NWN
runtime remain separate dependencies. No live database, game binary, access
key or player record accompanies this integration.
