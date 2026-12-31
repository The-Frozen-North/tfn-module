"""Resumable review files and isolated background import/export jobs."""

from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import threading
import time

from .module_import import analyse, validate_review
from .module_limits import MAX_STORED_PROFILES
from .module_export import export_bundle, compile_bundle, zip_bundle

UPLOAD_LIMIT = 1024 * 1024 * 1024


def write_json(path, value):
    path = Path(path)
    temporary = path.with_name(path.name + "." + secrets.token_hex(6) + ".tmp")
    try:
        temporary.write_text(
            json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        for attempt in range(8):
            try:
                os.replace(temporary, path)
                return
            except PermissionError:
                if attempt == 7:
                    raise
                time.sleep(0.025 * (attempt + 1))
    finally:
        temporary.unlink(missing_ok=True)


class ModuleImports:
    def __init__(self, app):
        self.app = app
        self.root = app.directory / "module-imports"
        self.root.mkdir(exist_ok=True)
        self.lock = threading.RLock()
        self.pool = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="module-import"
        )
        self.future = None
        self.stop = threading.Event()
        from .module_policy import registry

        self.registry = registry(app.setting("module_import_registry", {}))
        for path in self.root.glob("*/status.json"):
            status = json.loads(path.read_text(encoding="utf-8"))
            if status.get("state") in ("working", "uploading"):
                status.update(
                    state="interrupted",
                    message="Service restarted. Retry analysis or export; saved reviews remain available.",
                )
                write_json(path, status)

    def close(self):
        self.stop.set()
        self.pool.shutdown(wait=True, cancel_futures=True)

    def folder(self, ident):
        if not isinstance(ident, str) or not re.fullmatch(r"[0-9a-f]{24}", ident):
            raise ValueError("Invalid import identity")
        path = self.root / ident
        if not path.is_dir():
            raise ValueError("Import was not found")
        return path

    def read(self, ident, name):
        data = json.loads((self.folder(ident) / name).read_text(encoding="utf-8"))
        if name == "review.json" and "npc_filter" not in data:
            self._respect_legacy_exclusions(data)
        return data

    def _respect_legacy_exclusions(self, review):
        """A pre-filter pilot must not silently undo a later filtered conversion."""
        registry = self.registry
        for row in review["npcs"]:
            policy = registry.get(row["id"])
            if (
                policy
                and not policy["enabled"]
                and policy["build"] == review["module_sha256"]
            ):
                row.update(
                    enabled=False,
                    mode="original",
                    eligibility=dict(
                        eligible=False,
                        reasons=[
                            "Excluded by the current conversion. Import again to review this selection."
                        ],
                    ),
                )

    def excluded(self, npc):
        """Recognize retained profiles even after a spawned instance disconnects."""
        parent = self.app.states.get(npc, {}).get("import_profile") or npc
        if parent == npc and re.fullmatch(r"mi_[0-9a-f]{8}_[0-9]{1,10}", npc):
            parent = npc.rsplit("_", 1)[0]
        policy = self.registry.get(parent)
        return bool(policy and not policy["enabled"])

    def status(self, ident):
        with self.lock:
            return self.read(ident, "status.json")

    def list(self):
        with self.lock:
            return sorted(
                [
                    json.loads(p.read_text(encoding="utf-8"))
                    for p in self.root.glob("*/status.json")
                ],
                key=lambda r: r["created"],
                reverse=True,
            )

    def update(self, ident, **fields):
        with self.lock:
            status = self.read(ident, "status.json")
            status.update(fields, updated=time.time())
            write_json(self.folder(ident) / "status.json", status)
            return status

    def create(self, name, chunks, config=None):
        if not isinstance(name, str) or not name.lower().endswith(".mod"):
            raise ValueError("Choose an extracted NWN .mod file")
        with self.lock:
            if self.future and not self.future.done():
                raise ValueError(
                    "An import/export is already running. Wait for it to finish."
                )
            ident = secrets.token_hex(12)
            folder = self.root / ident
            folder.mkdir()
            now = time.time()
            write_json(
                folder / "status.json",
                dict(
                    id=ident,
                    name=Path(name).name[:120],
                    state="uploading",
                    message="Receiving module",
                    created=now,
                    updated=now,
                ),
            )
            total = 0
            try:
                with (folder / "source.mod").open("xb") as out:
                    for chunk in chunks:
                        total += len(chunk)
                        if total > UPLOAD_LIMIT:
                            raise ValueError(
                                "This milestone accepts modules up to 1 GB"
                            )
                        out.write(chunk)
                from .module_reader.analysis_formats import Archive

                Archive(folder / "source.mod")
                settings = dict(self.app.config.get("module_conversion", {}))
                settings.update(config or {})
                settings = {
                    key: str(settings[key])
                    for key in (
                        "game_root",
                        "user_dir",
                        "content_root",
                        "source_dir",
                        "analysis_bundle_root",
                        "area_scope",
                        "blueprint_scope",
                        "npc_filter",
                    )
                    if settings.get(key)
                }
                write_json(folder / "inputs.json", settings)
                self.run(ident, "analyse")
            except Exception as exc:
                self.update(ident, state="failed", message=str(exc))
                raise
            return self.status(ident)

    def import_path(self, body):
        source = Path(body.get("path", "")).expanduser()
        if (
            not source.is_file()
            or source.is_symlink()
            or source.suffix.lower() != ".mod"
        ):
            raise ValueError("Choose a .mod path accessible to the Server Addon")
        config = {
            key: body[key]
            for key in (
                "game_root",
                "user_dir",
                "content_root",
                "source_dir",
                "analysis_bundle_root",
                "area_scope",
                "blueprint_scope",
                "npc_filter",
            )
            if isinstance(body.get(key), str) and body[key]
        }
        with source.open("rb") as incoming:
            return self.create(
                source.name, iter(lambda: incoming.read(1024 * 1024), b""), config
            )

    def run(self, ident, operation):
        with self.lock:
            if operation not in ("analyse", "export"):
                raise ValueError("Choose analysis or export")
            if self.future and not self.future.done():
                raise ValueError("An import/export is already running")
            if operation == "analyse" and (self.folder(ident) / "review.json").exists():
                raise ValueError(
                    "Analysis already completed. Import again for new evidence; existing edits are retained."
                )
            self.update(
                ident,
                state="working",
                message="Starting " + operation,
                operation=operation,
            )
            self.future = self.pool.submit(self.work, ident, operation)
            return self.status(ident)

    def work(self, ident, operation):
        folder = self.folder(ident)
        last_progress = 0

        def progress(text):
            nonlocal last_progress
            if self.stop.is_set():
                raise InterruptedError("Service stopped; saved review retained")
            now = time.monotonic()
            if now - last_progress >= 0.2:
                self.update(ident, message=text)
                last_progress = now

        try:
            config = self.read(ident, "inputs.json")
            if operation == "analyse":
                report, review, details = analyse(
                    folder / "source.mod", config, progress
                )
                write_json(folder / "report.json", report)
                write_json(folder / "review.json", review)
                # Disassembly is kept outside the overview response.
                write_json(folder / "scripts.json", details)
                self.update(
                    ident,
                    state="complete",
                    message="Review ready. No live profiles or original resources changed.",
                    module_name=report["module"]["name"],
                )
            else:
                with self.lock:
                    review = copy.deepcopy(self.read(ident, "review.json"))
                target = folder / ("export-" + secrets.token_hex(6))
                manifest = export_bundle(
                    folder / "source.mod", review, config, target, progress
                )
                instruction = (
                    Path(__file__).resolve().parents[1] / "docs/MODULE-CONVERSION.md"
                )
                shutil.copyfile(instruction, target / "INSTALL.md")
                shutil.copyfile(
                    instruction.with_name("NPC-CAPACITY.md"), target / "NPC-CAPACITY.md"
                )
                # Include the new bridge include for installation alongside the
                # updated Addon, not as a replacement for world-specific settings.
                shutil.copyfile(
                    Path(__file__).resolve().parents[1] / "bridge/rw_import.nss",
                    target / "scripts/rw_import.nss",
                )
                shutil.copyfile(
                    Path(__file__).resolve().parents[1] / "bridge/rw_slots.nss",
                    target / "scripts/rw_slots.nss",
                )
                compiler = self.app.config.get("module_conversion", {})
                if all(compiler.get(k) for k in ("compiler", "runtime", "includes")):
                    manifest = compile_bundle(
                        target,
                        compiler["compiler"],
                        compiler["runtime"],
                        compiler["includes"],
                        progress,
                    )
                archive = target.with_suffix(".zip")
                zip_bundle(target, archive)
                self.update(
                    ident,
                    state="complete",
                    message=(
                        "AI-enabled module compiled."
                        if manifest["compiled"]
                        else "Review bundle ready. Compile it on the server before play; see INSTALL.md."
                    ),
                    export=archive.name,
                    compiled=manifest["compiled"],
                    exported_revision=review["revision"],
                )
        except InterruptedError as exc:
            self.update(ident, state="interrupted", message=str(exc))
        except Exception as exc:
            self.update(ident, state="failed", message=str(exc)[:2000])

    def save(self, ident, value):
        with self.lock:
            if self.status(ident)["state"] == "working":
                raise ValueError("Wait for the current operation before saving")
            review = validate_review(value, self.read(ident, "review.json"))
            write_json(self.folder(ident) / "review.json", review)
            return review

    def apply(self, ident, revision):
        # Do not hold the import lock while waiting on the live service lock.
        with self.lock:
            review = self.read(ident, "review.json")
            if revision != review["revision"]:
                raise ValueError("Review changed; reload before applying")
            validate_review(review, review)
        with self.app.lock:
            if self.app.restoring:
                raise ValueError("Wait for database recovery before applying profiles")
            if "npc_filter" not in review:
                # The active conversion may have changed while the review loaded.
                self._respect_legacy_exclusions(review)
            registry = copy.deepcopy(self.registry)
            existing_profiles = {p["id"]: p for p in self.app.store.list_npcs()}
            prepared = []
            if (
                len(
                    set(existing_profiles)
                    | {r["id"] for r in review["npcs"] if r["enabled"]}
                )
                > MAX_STORED_PROFILES
            ):
                raise ValueError(
                    f"At most {MAX_STORED_PROFILES:,} stored profiles are supported, including spawned instances"
                )
            for row in review["npcs"]:
                mode = (
                    review["default_mode"] if row["mode"] == "inherit" else row["mode"]
                )
                previous = registry.get(row["id"])
                # Keep a disabled policy for previously converted characters,
                # but do not fill the runtime registry with untouched monsters.
                if not row["enabled"] and not previous:
                    continue
                if previous and previous["build"] != review["module_sha256"]:
                    raise ValueError("Profile identity belongs to another module")
                if row["enabled"]:
                    existing = existing_profiles.get(row["id"])
                    if existing and not previous:
                        raise ValueError("Existing unrelated profile: " + row["id"])
                    prepared.append(
                        self.app.store.validate_profile(
                            dict(
                                row["profile"],
                                mode=existing["mode"] if existing else "paused",
                            )
                        )
                    )
                registry[row["id"]] = dict(
                    build=review["module_sha256"],
                    mode=mode if row["enabled"] else "original",
                    enabled=row["enabled"],
                    safe=not row["ai_only_blockers"],
                    revision=secrets.token_hex(12),
                    conversation=row["conversation"],
                    template=row["kind"] == "blueprint"
                    or row.get("spawn_instances", False)
                    or bool(not row["enabled"] and previous and previous["template"]),
                    merchant=row.get("merchant", {}).get("settings"),
                    areas=(
                        [
                            dict(
                                resref=row["source"].split(".")[0],
                                name=row.get("area", "")[:200],
                            )
                        ]
                        if row["kind"] == "placed"
                        else [
                            dict(resref=area, name=area)
                            for area in row.get("area_scope", [])
                        ]
                    ),
                )
            from .module_policy import registry as validate_registry

            registry = validate_registry(registry)
            with self.app.store.lock, self.app.store.db:
                self.app.store.db.executemany(
                    "INSERT OR REPLACE INTO npcs VALUES (?,?)",
                    [(p["id"], json.dumps(p)) for p in prepared],
                )
                self.app.store.db.execute(
                    "INSERT OR REPLACE INTO backup_settings VALUES (?,?)",
                    ("module_import_registry", json.dumps(registry)),
                )
            for profile in prepared:
                npc = profile["id"]
                self.app.generations[npc] = self.app.generations.get(npc, 0) + 1
            self.registry = registry
            for npc, state in self.app.states.items():
                parent = state.get("import_profile")
                if parent in registry:
                    self.app.generations[npc] = self.app.generations.get(npc, 0) + 1
                    if npc != parent and registry[parent]["enabled"]:
                        profile = dict(self.app.store.get(parent), id=npc)
                        self.app.save_profile(profile)
                    state["import_sent"] = 0
                    try:
                        self.app.command(
                            npc,
                            "import_mode",
                            dialogue_mode=registry[parent]["mode"],
                            import_revision=registry[parent]["revision"],
                            native_merchant=self.merchant_wire(registry[parent]),
                        )
                        state["import_sent"] = time.monotonic()
                    except (ValueError, OSError):
                        pass  # Saved policy is retried on the next valid state event.
            return dict(
                applied_revision=revision,
                profiles=sum(r["enabled"] for r in review["npcs"]),
                message="Profiles and conversation policy saved. Native bridge confirmation follows when characters are bound. Quest scripts remain in control.",
            )

    def state(self, event):
        parent, npc = event.get("import_profile"), event.get("npc")
        policy = self.registry.get(parent)
        if (
            not policy
            or event.get("import_build") != policy["build"]
            or event.get("world")
            != self.app.config.get("world_id", "roleweaver_development")
        ):
            return False
        if event.get("import_protocol") != 1:
            return False
        if npc != parent and not (
            policy["template"]
            and isinstance(npc, str)
            and re.fullmatch(re.escape(parent) + r"_[0-9]{1,10}", npc)
        ):
            return False
        if policy["enabled"] and npc != parent:
            try:
                self.app.store.get(npc)
            except ValueError:
                if len(self.app.store.list_npcs()) >= MAX_STORED_PROFILES:
                    return False
                self.app.save_profile(dict(self.app.store.get(parent), id=npc))
        return True

    def sync(self, npc, event):
        state = self.app.states[npc]
        state.update(import_profile=event.get("import_profile"), import_verified=False)
        if not self.state(event):
            return
        state["import_verified"] = True
        parent = event["import_profile"]
        policy = self.registry[parent]
        state.update(
            import_profile=parent,
            import_revision=event.get("import_revision", ""),
            import_mode=event.get("dialogue_mode"),
            native_merchant_protocol=event.get("native_merchant_protocol", 0),
        )
        if (
            state["import_revision"] == policy["revision"]
            and state["import_mode"] == policy["mode"]
        ):
            return
        now = time.monotonic()
        if now - state.get("import_sent", 0) < 2:
            return
        self.app.command(
            npc,
            "import_mode",
            dialogue_mode=policy["mode"],
            import_revision=policy["revision"],
            native_merchant=self.merchant_wire(policy),
        )
        state["import_sent"] = now

    @staticmethod
    def merchant_wire(policy):
        from .module_merchants import config

        value = config(policy.get("merchant"))
        return dict(
            value,
            enabled=int(
                value["enabled"] and policy["enabled"] and policy["mode"] != "original"
            ),
        )

    def merchant(self, npc):
        state = self.app.states.get(npc, {})
        policy = self.registry.get(state.get("import_profile"), {})
        value = policy.get("merchant", {})
        if (
            state.get("native_merchant_protocol") == 1
            and self.allows(npc)
            and value.get("enabled")
        ):
            return value
        return {}

    def allows(self, npc):
        state = self.app.states.get(npc, {})
        parent = state.get("import_profile")
        if not parent:
            return not self.excluded(npc)
        policy = self.registry.get(parent)
        return bool(
            state.get("import_verified")
            and policy
            and policy["enabled"]
            and policy["mode"] != "original"
            and state.get("import_revision") == policy["revision"]
        )

    def native_memory(self, event):
        with self.app.lock:
            npc = event.get("npc")
            state = self.app.states.get(npc, {})
            policy = self.registry.get(state.get("import_profile"))
            if (
                not policy
                or not policy["enabled"]
                or event.get("world")
                != self.app.config.get("world_id", "roleweaver_development")
            ):
                return
            if any(event.get(k) != state.get(k) for k in ("session", "epoch")):
                return
            if event.get("import_build") != policy["build"] or event.get(
                "import_profile"
            ) != state.get("import_profile"):
                return
            player, spoken, node = (
                event.get("player"),
                event.get("text"),
                event.get("node"),
            )
            if (
                not isinstance(player, str)
                or not player
                or len(player) > 256
                or not isinstance(spoken, str)
                or not 0 < len(spoken) <= 1600
            ):
                return
            if not isinstance(node, str) or not re.fullmatch(
                re.escape(policy["conversation"]) + r":(?:EntryList|ReplyList):[0-9]+",
                node,
            ):
                return
            speaker = event.get("speaker")
            if speaker not in ("npc", "player") or not isinstance(
                event.get("event_id"), str
            ):
                return
            if not self.app.store.once("native:" + event["event_id"][:256]):
                return
            identity = hashlib.sha256((self.app.salt + player).encode()).hexdigest()[
                :24
            ]
            from . import safeguards

            spoken, _ = safeguards.scrub(spoken, self.app.safeguard_policy)
            self.app.store.message(npc, identity, speaker, spoken)
