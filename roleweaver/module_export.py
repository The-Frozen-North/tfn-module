"""Copy-on-convert resources; no native quest script is replaced or recompiled."""

import copy
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import zipfile

from .module_import import RESREF, validate_review
from .module_reader.analysis import sha256, Resources
from .module_reader.analysis_formats import Archive, gff
from .module_reader.gff_writer import read, write


def literal(value):
    return (
        '"'
        + value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", "")
        .replace("\n", "\\n")
        + '"'
    )


def script_name(value):
    return "rwi_" + hashlib.sha256(value.encode()).hexdigest()[:12]


def text(value):
    raw = value.encode("cp1252", errors="replace")
    return struct.pack("<IIII", 0xFFFFFFFF, 1, 0, len(raw)) + raw


def set_local(fields, key, value, kind=3):
    entries = fields.setdefault("VarTable", (15, []))[1]
    entries[:] = [
        entry for entry in entries if entry[1].get("Name", (10, b""))[1] != key.encode()
    ]
    entries.append(
        (
            0,
            {
                "Name": (10, key.encode()),
                "Type": (4, kind),
                "Value": (10, value.encode()) if kind == 3 else (5, value),
            },
        )
    )


def prepare_dialogue(name, raw, resolver):
    gff(raw)  # Bound/cycle validation before the lossless writer reads it.
    signature, root = read(raw)
    original = copy.deepcopy(root)
    plain_document = gff(raw)
    fields, scripts, wrapped, added = root[1], {}, [], []
    entries = fields.get("EntryList", (15, []))[1]
    replies = fields.get("ReplyList", (15, []))[1]
    old_replies = len(replies)
    for group, role in (("EntryList", "npc"), ("ReplyList", "player")):
        for index, (_, node) in enumerate(fields.get(group, (15, []))[1]):
            plain = plain_document.get(group, [])[index]
            spoken = resolver.text(plain.get("Text"))
            # Tokens may be player-dependent. Do not pretend authored placeholders
            # were the displayed text; retain those nodes and their actions intact.
            if (
                not spoken
                or "<" in spoken
                or "[unresolved text " in spoken
                or plain.get("Speaker")
            ):
                continue
            old = node.get("Script", (11, b""))[1].decode("ascii").lower()
            if old and not RESREF.fullmatch(old):
                raise ValueError("Invalid dialogue action reference")
            params = []
            for _, parameter in node.get("ActionParams", (15, []))[1]:
                key = parameter.get("Key", (10, b""))[1].decode("utf-8")
                if not key or key in params:
                    raise ValueError("Unsupported dialogue action parameters")
                params.append(key)
            wrapper = script_name(name + ":" + group + ":" + str(index))
            body = [
                '#include "rw_import"',
                "void main(){",
                "RWImportRemember(GetPCSpeaker(),OBJECT_SELF,"
                + literal(name + ":" + group + ":" + str(index))
                + ","
                + literal(role)
                + ","
                + literal(spoken[:1600])
                + ");",
            ]
            if old:
                body += [
                    "SetScriptParam("
                    + literal(p)
                    + ",GetScriptParam("
                    + literal(p)
                    + "));"
                    for p in params
                ]
                body += ["ExecuteScript(" + literal(old) + ",OBJECT_SELF);"]
            body += ["}"]
            scripts[wrapper] = "\n".join(body) + "\n"
            wrapped.append(
                dict(group=group, index=index, original=old, wrapper=wrapper)
            )
            node["Script"] = (11, wrapper.encode())
    for index, (_, node) in enumerate(entries):
        links = node.get("RepliesList", (15, []))[1]
        terminal = (
            not links
            and not any(node.get(k, (11, b""))[1] for k in ("Quest", "Speaker"))
            and not original[1]["EntryList"][1][index][1].get("Script", (11, b""))[1]
        )
        safe_exit = any(
            not edge.get("Active", (11, b""))[1]
            and 0 <= edge.get("Index", (4, -1))[1] < old_replies
            and not any(
                replies[edge["Index"][1]][1].get(k, (11, b""))[1]
                for k in ("EntriesList", "Quest")
            )
            and not original[1]["ReplyList"][1][edge["Index"][1]][1].get(
                "Script", (11, b"")
            )[1]
            for _, edge in links
        )
        if not (terminal or safe_exit):
            continue
        for label, action, condition in [
            ("Talk freely with AI.", "rwi_ai_start", "rwi_can_chat")
        ] + ([("Farewell.", "", "rwi_can_chat")] if terminal else []):
            links.append(
                (
                    len(links),
                    {
                        "Index": (4, len(replies)),
                        "IsChild": (0, 0),
                        "Active": (11, condition.encode()),
                    },
                )
            )
            replies.append(
                (
                    len(replies),
                    {
                        "Text": (12, text(label)),
                        "Script": (11, action.encode()),
                        "Quest": (10, b""),
                        "QuestEntry": (4, 0),
                        # NWN requires Delay on replies too; omitting it can
                        # make BeginConversation reject the whole dialogue.
                        "Delay": (4, 0xFFFFFFFF),
                        "EntriesList": (15, []),
                    },
                )
            )
        node["RepliesList"] = (15, links)
        added.append(index)
    fields["ReplyList"] = (15, replies)
    # Restore only our declared edits and require the original graph/conditions/
    # journal fields/actions/parameters to compare equal before exporting.
    check = copy.deepcopy(root)
    for item in wrapped:
        before = original[1][item["group"]][1][item["index"]][1]
        target = check[1][item["group"]][1][item["index"]][1]
        if "Script" in before:
            target["Script"] = before["Script"]
        else:
            target.pop("Script", None)
    if "ReplyList" in original[1]:
        check[1]["ReplyList"][1][:] = check[1]["ReplyList"][1][:old_replies]
    else:
        check[1].pop("ReplyList", None)
    for index in added:
        before = original[1]["EntryList"][1][index][1]
        target = check[1]["EntryList"][1][index][1]
        if "RepliesList" in before:
            target["RepliesList"] = before["RepliesList"]
        else:
            target.pop("RepliesList", None)
    if check != original:
        raise ValueError("Dialogue preservation check failed: " + name)
    return (
        write(signature, root),
        scripts,
        dict(resource=name, memory_nodes=wrapped, ai_menu_entries=added),
    )


def pack(source, target, changes):
    """Stream unchanged resources, preserving localized module header text."""
    archive = Archive(source)
    keys = list(archive.index) + [key for key in changes if key not in archive.index]
    with Path(source).open("rb") as incoming, Path(target).open("xb") as out:
        header = bytearray(incoming.read(160))
        loc_size, loc_offset = struct.unpack_from("<I4xI", header, 12)
        if loc_size > 8_000_000 or loc_offset + loc_size > Path(source).stat().st_size:
            raise ValueError("Invalid module localized header")
        incoming.seek(loc_offset)
        localized = incoming.read(loc_size)
        key_offset = 160 + len(localized)
        resource_offset = key_offset + 24 * len(keys)
        data_offset = resource_offset + 8 * len(keys)
        struct.pack_into(
            "<IIII", header, 16, len(keys), 160, key_offset, resource_offset
        )
        out.write(header)
        out.write(localized)
        for i, (name, kind) in enumerate(keys):
            if not RESREF.fullmatch(name):
                raise ValueError("Unsupported resource name: " + name)
            out.write(struct.pack("<16sIHH", name.encode(), i, kind, 0))
        position = data_offset
        for key in keys:
            size = len(changes[key]) if key in changes else archive.index[key][1]
            out.write(struct.pack("<II", position, size))
            position += size
        for key in keys:
            if key in changes:
                out.write(changes[key])
            else:
                offset, remaining = archive.index[key]
                incoming.seek(offset)
                while remaining:
                    block = incoming.read(min(remaining, 1024 * 1024))
                    if not block:
                        raise ValueError("Source module changed during export")
                    out.write(block)
                    remaining -= len(block)


def export_bundle(source, review, config, output, progress=lambda text: None):
    validated = validate_review(review, review)
    if sha256(source) != review["module_sha256"]:
        raise ValueError("Source module changed; import it again")
    output = Path(output)
    if output.exists():
        raise ValueError("Choose a new export folder")
    output.mkdir(parents=True)
    (output / "scripts").mkdir()
    (output / "resources").mkdir()
    archive = Archive(source)
    res = Resources(source, config)
    changed, documents, scripts, dialogues, cast = {}, {}, {}, [], []
    for row in validated["npcs"]:
        if not row["enabled"]:
            continue
        if row["kind"] == "placed":
            import re

            match = re.fullmatch(r"([^.:]+)\.git/Creature List\[(\d+)\]", row["source"])
            key = (match[1], 2023)
            if key not in documents:
                raw = archive.get(*key)
                gff(raw)
                documents[key] = read(raw)
            fields = documents[key][1][1]["Creature List"][1][int(match[2])][1]
        else:
            key = (row["source"].removesuffix(".utc"), 2027)
            raw = archive.get(*key)
            gff(raw)
            documents[key] = read(raw)
            fields = documents[key][1][1]
        # Metadata keeps character identity separate. Identical native handlers
        # and conversations can share one wrapper across thousands of placements.
        wrapper = script_name(
            row["original_handler"] + ":" + row["conversation"] + ":talk"
        )
        scripts[wrapper] = (
            '#include "rw_import"\nvoid main(){RWImportConversation('
            + literal(row["original_handler"])
            + ","
            + literal(row["conversation"])
            + ");}\n"
        )
        fields["ScriptDialogue"] = (11, wrapper.encode())
        set_local(fields, "rw_import_wrapper", wrapper)
        set_local(fields, "rw_import_handler", row["original_handler"])
        if row.get("area_scope"):
            set_local(
                fields, "rw_import_scope", "," + ",".join(row["area_scope"]) + ","
            )
        mode = review["default_mode"] if row["mode"] == "inherit" else row["mode"]
        for name, value in (
            ("rw_import_profile", row["id"]),
            ("rw_import_build", review["module_sha256"]),
            ("rw_dialog_mode", mode),
        ):
            set_local(fields, name, value)
        set_local(fields, "rw_import_template", int(row["kind"] == "blueprint"), 1)
        set_local(fields, "rw_import_ai_safe", int(not row["ai_only_blockers"]), 1)
        if row.get("eligibility", {}).get("rule") == "dialogue_nonhostile":
            set_local(fields, "rw_import_social", 1, 1)
        merchant = row.get("merchant", {}).get("settings", {})
        if merchant.get("enabled"):
            set_local(fields, "rw_native_store", merchant["tag"])
            set_local(fields, "rw_native_buy", merchant["buy_adjust"], 1)
            set_local(fields, "rw_native_sell", merchant["sell_adjust"], 1)
            set_local(fields, "rw_native_shop", int(mode != "original"), 1)
        cast.append(row["id"])
    if not cast:
        raise ValueError("Select at least one character")
    for key, (signature, root) in documents.items():
        changed[key] = write(signature, root)
    for name in sorted(
        {
            r["conversation"]
            for r in validated["npcs"]
            if r["enabled"] and r["conversation"]
        }
    ):
        progress("Preparing dialogue: " + name)
        if (name, 2029) in archive.index:
            original_dialogue = archive.get(name, 2029)
        else:
            original_dialogue, origin = res.get(name, 2029)
            approved = config.get("reviewed_external_dialogues", {}).get(name)
            if (
                not approved
                or hashlib.sha256(original_dialogue).hexdigest() != approved
            ):
                raise ValueError(
                    "External dialogue requires a reviewed checksum: " + name
                )
        raw, wrappers, info = prepare_dialogue(name, original_dialogue, res)
        changed[name, 2029] = raw
        scripts.update(wrappers)
        dialogues.append(info)
    scripts["rwi_can_chat"] = (
        '#include "rw_import"\nint StartingConditional(){return RWImportCanChat(OBJECT_SELF);}\n'
    )
    scripts["rwi_ai_start"] = (
        '#include "rw_import"\nvoid main(){RWImportStartAI(GetPCSpeaker(),OBJECT_SELF);}\n'
    )
    for name, body in scripts.items():
        if any((name, kind) in archive.index for kind in (2009, 2010)):
            raise ValueError(
                "Generated script collision: "
                + name
                + "; start with the original module"
            )
        (output / "scripts" / (name + ".nss")).write_text(body, encoding="utf-8")
    for (name, kind), raw in changed.items():
        extension = {2023: "git", 2027: "utc", 2029: "dlg"}[kind]
        (output / "resources" / (name + "." + extension)).write_bytes(raw)
    shutil.copyfile(source, output / "original.mod")
    manifest = dict(
        version=1,
        source_sha256=review["module_sha256"],
        profiles=cast,
        dialogues=dialogues,
        compiled=False,
        native_quests="unchanged",
        changed_resources=[
            dict(
                name=n,
                type=k,
                original_sha256=(
                    hashlib.sha256(archive.get(n, k)).hexdigest()
                    if (n, k) in archive.index
                    else None
                ),
                external_sha256=(
                    config.get("reviewed_external_dialogues", {}).get(n)
                    if (n, k) not in archive.index
                    else None
                ),
                sha256=hashlib.sha256(v).hexdigest(),
            )
            for (n, k), v in changed.items()
        ],
        source_scripts="All original NSS and NCS resources retained byte-for-byte; only generated wrappers compile",
        wrapper_sha256={
            name: hashlib.sha256(
                (output / "scripts" / (name + ".nss")).read_bytes()
            ).hexdigest()
            for name in scripts
        },
    )
    (output / "review.json").write_text(json.dumps(review, indent=2), encoding="utf-8")
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest


def compile_bundle(folder, compiler, runtime, includes, progress=lambda text: None):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    source = folder / "original.mod"
    if sha256(source) != manifest["source_sha256"]:
        raise ValueError("Bundle source checksum mismatch")
    original = Archive(source)
    changes = {}
    for file in (folder / "resources").iterdir():
        kind = {".git": 2023, ".utc": 2027, ".dlg": 2029}.get(file.suffix)
        if not kind or not RESREF.fullmatch(file.stem):
            raise ValueError("Unexpected prepared resource")
        changes[file.stem, kind] = file.read_bytes()
    declared = {
        (item["name"], item["type"]): item["sha256"]
        for item in manifest["changed_resources"]
    }
    if set(changes) != set(declared) or any(
        hashlib.sha256(raw).hexdigest() != declared[key] for key, raw in changes.items()
    ):
        raise ValueError("Prepared resources changed; export the saved review again")
    sources = sorted(
        p
        for p in (folder / "scripts").glob("*.nss")
        if p.stem not in ("rw_import", "rw_slots")
    )
    expected = manifest.get("wrapper_sha256", {})
    if {p.stem for p in sources} != set(expected) or any(
        hashlib.sha256(p.read_bytes()).hexdigest() != expected[p.stem] for p in sources
    ):
        raise ValueError("Generated wrappers changed; export the saved review again")
    for file in sources:
        if not RESREF.fullmatch(file.stem):
            raise ValueError("Invalid wrapper filename")
        if any((file.stem, kind) in original.index for kind in (2009, 2010)):
            raise ValueError("Wrapper would replace an original script: " + file.stem)

    def compile_one(file):
        # Each compiler writes only its own uniquely named wrapper. Includes and
        # original module resources are shared read-only.
        try:
            subprocess.run(
                [
                    str(compiler),
                    "-n",
                    str(runtime),
                    "-i",
                    str(folder / "scripts") + ";" + str(includes),
                    str(file),
                ],
                check=True,
                capture_output=True,
                timeout=60,
            )
        except subprocess.CalledProcessError as exc:
            diagnostic = ((exc.stdout or b"") + (exc.stderr or b"")).decode(
                "utf-8", errors="replace"
            )
            raise ValueError(
                "Wrapper compilation failed: " + diagnostic[-1800:]
            ) from exc
        compiled = file.with_suffix(".ncs").read_bytes()
        if not compiled.startswith(b"NCS V1.0"):
            raise ValueError("Compiler produced invalid bytecode")
        return file, file.read_bytes(), compiled

    # Bound both active compiler processes and queued work for large PW imports.
    # Collect on this thread so progress callbacks and archive writes stay serial.
    with ThreadPoolExecutor(max_workers=4) as pool:
        completed = 0
        for offset in range(0, len(sources), 16):
            for file, source_bytes, compiled in pool.map(
                compile_one, sources[offset : offset + 16]
            ):
                completed += 1
                changes[file.stem, 2009] = source_bytes
                changes[file.stem, 2010] = compiled
                progress(f"Compiled wrapper {completed}/{len(sources)}: {file.stem}")
    target = folder / "ai_world.mod"
    pack(source, target, changes)
    before, after = Archive(source), Archive(target)
    for key in before.index:
        if key not in changes and before.get(*key, limit=1_000_000_000) != after.get(
            *key, limit=1_000_000_000
        ):
            raise ValueError("Resource preservation failed: " + key[0])
    manifest.update(compiled=True, output_sha256=sha256(target))
    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest


def zip_bundle(folder, target):
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as out:
        for file in sorted(Path(folder).rglob("*")):
            if file.is_file():
                out.write(file, file.relative_to(folder))
