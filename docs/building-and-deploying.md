# Building and deploying

The module is stored as text in `src/`. [nasher](https://github.com/squattingmonk/nasher) turns the JSON into GFF files, compiles the scripts, packs everything into `TFN.mod`, and a Docker container running NWNX:EE loads it. Tests are covered in [testing.md](testing.md).

## Control panel (Windows and macOS)

Double-click `win_control_panel.bat` on Windows or `macos_control_panel.command` on a Mac. You need:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/), to run a server. The window says so if it's missing or switched off. Building works without it.
- [Python](https://www.python.org/downloads/) 3.9 or newer with Tk, which the python.org installers include.
- On a Mac, Apple silicon, since the build tools in the repo don't run on Intel Macs, and a folder without a space anywhere in its path, since nasher can't build in one that has.

To test the module, press **Start** on the Dev server page. The first time it builds the module too, which takes a few minutes. When it says it's running, use Direct Connect in the game to `127.0.0.1:5134`.

| Page | What it does |
|---|---|
| Dev server | Starts and stops your own test server, and builds the module |
| Seeding | Runs the seed server and saves the results to [seeded_database/](#seeded-databases) |
| Live server | Builds the current code and puts it on the server players join |
| Settings | The dev server, the game rules in `common.env`, and the live server's name, passwords, developers and webhooks |
| Tools | Opens Moonglow, compiles one script, and puts it on a running dev server |

Things it takes care of:

- A build that fails or is stopped leaves the last good module where it was.
- Seeding needs a full, current module, and `seeded_database/` only changes once the seed server has finished by itself.
- The live server keeps running until the new build has worked. Player databases and the vault are never touched.
- The dev, seed and live servers share port 5134. It won't start one while another is running.

It follows the system's light or dark mode. Auto, Light and Dark at the bottom left change that, and the choice is kept in `.env`.

The code is in [tools/control_panel/](../tools/control_panel): `core.py` does the work, `config.py` edits the settings files, `app.py` and `widgets.py` draw the window. It works in the same folders as the Linux scripts, which don't use it.

## Moonglow

Edit the module with the [Moonglow Toolset](https://github.com/jadzziaa/moonglow-toolset): **Open Moonglow** on the control panel's Tools page, or run `win_moonglow.bat` on Windows, `linux_moonglow.sh` on Linux or `macos_moonglow.sh` on macOS. The first time, that downloads the latest release into `.tools/moonglow`. It opens the nasher project from the repo root, which is also the NWN user folder, so Moonglow reads the checked-in `override/` directly. It reads and writes `src/` directly too, so there is no unpack step. Pass `update` to a script, or use **Get the newest version** on the Tools page, to download a newer release. Moonglow needs your NWN:EE install; if it doesn't find it, set the folder under Tools › Options › Folders. On macOS, allow Moonglow under System Settings › Privacy & Security the first time, since the release is not notarized.

## Faster dev starts

The full module is 504 areas. Loading them is most of a dev start-up: about 10 to 13 seconds on this machine. `on_mod_load` adds about 6 to 8 seconds. Without the shortcuts below, the server then waits for its first heartbeat, which has to run after the 5-second-delayed `InitializeAllHouses()` finishes; that is about 40 seconds to ready in total on this machine. The dev compose files turn on both shortcuts, bringing the full module to about 20 seconds and a 13-area module to about 7.

- The dev compose files set `TFN_SKIP_PRETTIFY=1` and `TFN_FAST_READY=1`. These are ordinary environment switches; servers that leave them unset keep the normal behaviour. `TFN_SKIP_PRETTIFY` skips the 23,000 cosmetic placeables, which saves a few seconds; tick **Show decoration** in the control panel's settings when you need to see it. `TFN_FAST_READY` makes `on_mod_load` call `mod_check_init` directly, so the server opens as soon as loading finishes instead of after the delayed house setup.
- `python tools/dev_module.py <areas...>` builds a module with every script and blueprint, the entry area, all system areas, and only the areas you name, for example `python tools/dev_module.py core dock`. With no areas it reuses the last selection. The control panel shows it as a partial module and can start it.

  The first build copies the compiled scripts from the last full build, so it takes under a minute; later builds only compile what changed. If there is no full build to copy from, the first build compiles every script and takes a few minutes. The selection is saved in `.build/dev-module/areas.txt`. Areas you leave out don't exist, so transitions to them fail and their quests and NPCs are missing. Build the full module again before you seed.

For script-only changes while a dev server is already running, use **Send to the dev server** on the Tools page instead of rebuilding and restarting. From the command line, `python dev/kit.py push` does it for every changed script, see [dev/README.md](../dev/README.md).

## Tools and versions

The build tools are committed under [tools/](../tools), so there's nothing to install apart from Docker, and Python for the control panel or if you seed. The Moonglow Toolset is downloaded on first use.

| Tool | Windows | Linux | macOS (arm64) | Used for |
|---|---|---|---|---|
| Moonglow Toolset | latest release, downloaded | latest release, downloaded | latest release, downloaded | Edit the module from `src` |
| nasher | 0.20.0 | 0.19.0 | 0.19.0 per its changelog | Convert, compile, pack |
| nwnsc | 1.1.5 | not checked | not checked | Compiles `.nss` to `.ncs` |
| nwn_gff, nwn_erf, nwn_tlk | in `neverwinter64/` | in `neverwinter/` | in `neverwinter/` | GFF, ERF and TLK conversion |
| sqlite3 | 3.47.0 | not checked | not checked | Loads and dumps the seeded databases |

`nwn-base-scripts/` holds the base game scripts, including `nwscript.nss`, which the compiler needs. You don't need a game install to build.

The server image is `nwnxee/unified:2f732e7` everywhere. It's made for Intel and AMD, so on a Mac the control panel sets `DOCKER_DEFAULT_PLATFORM=linux/amd64` and Docker Desktop emulates it.

The Linux scripts call `docker-compose` with a hyphen. If you only have the `docker compose` plugin, they fail. The control panel works with either.

## nasher.cfg

[nasher.cfg](../nasher.cfg) includes `src/**/*.{nss,json}`. That skips `src/bak/`, which holds old binary dialogues. The `"*" = "src/$ext"` rule means a new file goes to the folder named after its type.

| Target | Output | Used by |
|---|---|---|
| `mod` | `.build/modules/TFN.mod` | Everything. It's first, so it's the default |
| `test` | `.build/test/modules/TFN.mod` | The engine tests only |

The Linux install script passes these flags. The control panel runs `nasher pack` instead, which needs no `--installDir`:

| Flag | Effect |
|---|---|
| `--nssFlags:"-oe -i <repo>/nwn-base-scripts"` | Optimise, allow non-BioWare syntax, and look in `nwn-base-scripts` for includes |
| `--installDir:<repo>/.build` | Install there instead of your NWN documents folder |
| `--no` | Answer no to every prompt |
| `--clean` | Only in `linux_run_server.sh`. Clears nasher's cache first |

nasher keeps its cache in `.nasher/` and only rebuilds what changed. If a build looks stale, delete `.nasher/`.

`truncateFloats` defaults to 4. Moonglow reads that setting from `.nasher/user.cfg` and writes floats the same way.

### Editing with Moonglow

The Moonglow launcher opens the project directly from the repo root and uses it as the NWN user folder, so `override/` changes apply on the next launch. Moonglow reads `nasher.cfg`, saves only the resources you change, and writes new files where the `"*" = "src/$ext"` rule puts them. It does not stage changes in git, so look at `git status` before you commit.

Moonglow writes JSON numbers in nasher's format. The first edit to an older file can shorten some floats or change `-0.0` to `0.0`, so that diff can be larger than the change you made.

## Compiling one script

The Tools page in the control panel can check that one script compiles, or compile it into `.build/development` for the running dev server.

The game prefers files in `development` over the module and picks them up while the server runs. The control panel clears them when you build. If you put any there by hand, delete the `.ncs` files when you're done, or they'll keep hiding the module's version.

If you change an include, every script that includes it needs a recompile. nasher follows chained includes for you. The Tools page doesn't.

By hand, from the repo root:

```
tools/win/nwnsc/nwnsc.exe -oe -i "src/nss;nwn-base-scripts" -b <existing folder> src/nss/<script>.nss
```

nwnsc doesn't create the output folder. It stops at the first error unless you pass `-y`, and returns a non-zero exit code if anything failed. A missing `;` or bracket can make it run forever, at least on Linux. The control panel gives up after a while and says so.

## Servers

| | Dev | Seed | Live |
|---|---|---|---|
| Start (Windows, macOS) | Control panel, Dev server | Control panel, Seeding | Control panel, Live server. Ticking the box runs `git pull` first |
| Start (Linux) | `linux_run_server_dev.sh` | `linux_run_server_dev_seed.sh` | `linux_run_server.sh`, always pulls |
| Compose file | [docker-compose-dev.yml](../docker-compose-dev.yml) | [docker-compose-dev-seed.yml](../docker-compose-dev-seed.yml) | `server/docker-compose.yml`, which you make from a template |
| Runs in | `.build/` | `.build/` | `server/` |
| Builds the module | No | No | Yes |
| Public | No | No | Yes |

All three use port 5134, so only one can run at a time. The folder in "Runs in" is mounted as `/nwn/home`, and its `logs/` folder gets the server logs.

The server name changes what the module does. `main` in [on_mod_load.nss](../src/nss/on_mod_load.nss) checks it:

- Contains `DEV`: sets the module variables `dev` and `debug_verbose`. `GetIsDevServer` in [inc_debug.nss](../src/nss/inc_debug.nss) reads `dev`.
- Contains `SEED`: runs the seeding stages and shuts down. Nobody can play on it.

Don't put either word in a live server name.

On a normal start, `on_mod_load` checks that the `spawns` and `treasures` databases have `finished` set to 1. If not, it locks the server with a random password and shuts it down after 60 seconds. Otherwise the password stays random until [mod_check_init.nss](../src/nss/mod_check_init.nss) sees that loading is done.

### Setting up a live server

On Windows or macOS, fill in Settings, Live server in the control panel, then press **Build and start** on the Live server page. By hand, or on Linux:

1. Copy [server/docker-compose-template.yml](../server/docker-compose-template.yml) to `server/docker-compose.yml`, or use [docker-compose-with-analytics-template.yml](../server/docker-compose-with-analytics-template.yml) for InfluxDB and Grafana.
2. Create `server/env/` and copy [templates/env.2da](../templates/env.2da) and [templates/env_dm.2da](../templates/env_dm.2da) into it. Fill them in there.
3. Run `linux_run_server.sh`.

Each run rebuilds the module, replaces `server/override`, and reloads the six seeded databases. Player databases and the server vault are left alone. See [persistence.md](persistence.md) for what lives where.

The analytics template has `influxdb:` and `grafana:` at the top level instead of under `services:`, so it needs fixing before Compose will accept it. The Grafana files it mounts are in [grafana-provisioning/](../grafana-provisioning) and have to be copied to `server/` by hand.

## Settings files

| File | In git | Holds |
|---|---|---|
| [config/common.env](../config/common.env) | Yes | Server options and NWNX plugin switches for every server |
| `config/influxdb.env`, `config/grafana.env` | No | Analytics passwords. Copy the `-template.env` files |
| `server/env/env.2da` | No | Developer CD keys and names, Discord webhooks |
| `server/env/env_dm.2da` | No | DM CD key whitelist |
| `.env` | No | Local test settings, see [testing.md](testing.md), and the control panel's dev server settings |

In `common.env`, `NWNX_CORE_SKIP_ALL=y` turns every plugin off, and each one is turned on with `NWNX_<PLUGIN>_SKIP=n`. If a new `nwnx_*` call does nothing, check there first. `NWN_MAXLEVEL` is 12 and enforce legal characters is on.

The dev and seed servers don't get an `env.2da`, so `GetIsDeveloper` returns false there. The dev DM password is in the compose file, unless you set your own in the control panel.

## Seeded databases

Some data takes too long to work out at start-up, so it's calculated once and committed as SQL dumps in [seeded_database/](../seeded_database). The install and live scripts load them into fresh `.sqlite3` files.

| Dump | Holds | Made by | Seed again when you |
|---|---|---|---|
| `spawns.txt` | Trap positions for areas with `trapped` set | [seed_area_spawns.nss](../src/nss/seed_area_spawns.nss) | Add or reshape a trapped area |
| `treasures.txt` | Loot items sorted into tier chests | [seed_treasure.nss](../src/nss/seed_treasure.nss) | Add, remove or change loot items |
| `randspellbooks.txt` | Spellbooks for random casters | [seed_rand_spells.nss](../src/nss/seed_rand_spells.nss) | Change spell weights. Off by default |
| `prettify.txt` | Positions of scattered decoration | Area `prettify_script`, [inc_prettify.nss](../src/nss/inc_prettify.nss) | Change the tiles in an area that has one |
| `tmapsolutions.txt` | Treasure map locations and drawings | [seed_treasuremap.nss](../src/nss/seed_treasuremap.nss) | Change tiles or `cr` in an area with maps |
| `areadistances.txt` | Travel distance between areas | `PrepareAreaTransitionDB` in [inc_areadist.nss](../src/nss/inc_areadist.nss) | Add an area or change a transition |

To seed:

On Windows or macOS, open Seeding in the control panel, tick what you need and press **Start seeding**. The ticks replace the `SEED_*` constants for that run, without changing the file. Then check the diff and commit it. On Linux:

1. Build the module with the install script.
2. Set the `SEED_*` constants at the top of `on_mod_load.nss` if you want to skip stages, and build again.
3. Run the seed script. It stays in the foreground, the server shuts itself down when finished, and the script dumps the databases back to `seeded_database/`.
4. Check the diff and commit it.

The comments in `on_mod_load.nss` give rough times from scratch: about 7 minutes for area connections, 40 for prettify and 4 hours for treasure maps. Those three skip areas that haven't changed, so a normal run is much shorter.

Things to watch:

- Don't delete `tmapsolutions`. Players' maps store a puzzle ID that points into it, so a fresh one changes every map they own.
- If you stop the seed server early, the Linux script still deletes the old dumps and writes out whatever was there. Use `git checkout -- seeded_database` to get them back.
- [replace_database_migration_numbers.py](../tools/replace_database_migration_numbers.py) runs at the end to reset timestamps, which keeps them out of the diff.

## Override, 2DA, TLK and haks

There are no haks and no custom TLK. `Mod_HakList` and `Mod_CustomTlk` in [module.ifo.json](../src/ifo/module.ifo.json) are both empty, so players don't download anything to join.

- 2DA changes go in [override/](../override), which is copied to the server's override folder. It also holds `.utp`, `.uti`, `.itp` and `.dlg` files in binary form.
- Players don't have these files. A 2DA the client reads for itself, such as feat names or icons, will still show the base game's version.
- Text changes are made at runtime with `SetTlkOverride` in [tlk_overrides.nss](../src/nss/tlk_overrides.nss).

`.gitignore` has `override/*`, so git ignores new files there. Add one with `git add -f`. The same goes for new `.ini` files in `presets/` and anything new in `server/`.

2DA rows are looked up by number. Add new rows at the end and don't renumber.

## GitHub workflow

[build.yml](../.github/workflows/build.yml) runs on pushes and pull requests to `master`. It doesn't build or deploy a module. Deploying is someone running the live server script on the host.

| Job | Checks |
|---|---|
| `data` | The Python data tests and a full compile |
| `engine` | Boots a server in Docker and runs the in-game suites |

Both are described in [testing.md](testing.md).

The Linux nwnsc won't create folders, and it adds the source path to the output path. `-b out src/nss/x.nss` writes to `out/src/nss/x.ncs`. So make the folder first, then run it from `src/nss` with bare file names.

## Known problems in the scripts

| Script | Problem |
|---|---|
| `linux_stop_server_dev.sh`, `linux_stop_server_dev_seed.sh` | They run Compose from the repo root, but the start scripts run it from `.build`. Compose names projects after the folder, so the stop scripts look for a different project and leave the server running. Run them from `.build` instead |

## Windows notes

- With `core.autocrlf=true`, files are CRLF on disk and LF in git. See [data-format.md](data-format.md#line-endings-and-encoding).
- nwnsc can't take all 2264 scripts on one command line, because Windows limits the length. Let nasher do it, or pass a few hundred at a time.
- `win_moonglow.bat` uses PowerShell to download the release the first time. It only downloads again when you run it with `update`.
