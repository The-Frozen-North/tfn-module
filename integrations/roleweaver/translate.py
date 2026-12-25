"""Add per-viewer translation to known dialogue conditions only."""

from concurrent.futures import ThreadPoolExecutor
import struct
import subprocess


def known_scripts(runtime, archive):
    # Keep conditions referenced by the module but supplied only at runtime
    # (e.g. a HAK or server override) completely native.
    scripts = {n for n, kind in archive.index if kind == 2010}
    for path in (runtime / "data").rglob("*.key"):
        data = path.read_bytes()
        if data[:8] != b"KEY V1  ":
            continue
        count, _, start = struct.unpack_from("<III", data, 12)
        entries = data[start : start + 22 * count]
        for raw, kind, _ in struct.iter_unpack("<16sHI", entries):
            if kind == 2010:
                scripts.add(raw.rstrip(b"\0").decode("ascii", "ignore").lower())
    return scripts


def links(root):
    fields = root[1][1]
    for _, edge in fields.get("StartingList", (15, []))[1]:
        yield edge
    for group, children in (("EntryList", "RepliesList"), ("ReplyList", "EntriesList")):
        for _, node in fields[group][1]:
            for _, edge in node.get(children, (15, []))[1]:
                yield edge


def eligible(raw, proposed, item, known):
    from tools.gff import read, write

    before = read(raw)
    after = read(proposed)
    wrappers = []
    untouched = 0
    for a, b, rule in zip(links(before), links(after), item["conditions"], strict=True):
        if rule["original"] and rule["original"] not in known:
            b["Active"] = a["Active"]
            rule["native_only"] = True
            untouched += 1
        else:
            if b["Active"] != (11, rule["wrapper"].encode("ascii")):
                raise ValueError("Unexpected dialogue condition in " + item["resource"])
            wrappers.append(rule["wrapper"])
    revised = write(*after)
    check = read(revised)
    # Reversing just Active and the three metadata fields must recover
    # the exact dialogue graph, including native actions and parameters.
    for a, b in zip(links(before), links(check), strict=True):
        if "Active" in a:
            b["Active"] = a["Active"]
        else:
            b.pop("Active", None)
    for key in ("RWTrVersion", "RWTrTokenBase", "RWTrTokenCount"):
        check[1][1].pop(key)
    if before != check:
        raise ValueError("Dialogue content changed in " + item["resource"])
    return revised, wrappers, untouched


def compile_scripts(args, folder, names):
    if not names:
        return {}
    includes = ";".join(
        str(p)
        for p in (
            folder,
            args.output / "conversion/bridge",
            args.includes,
            args.repo / "src/nss",
            args.repo / "nwn-base-scripts",
        )
    )
    command = [
        str(args.compiler),
        "-n",
        str(args.runtime),
        "-i",
        includes,
        "-b",
        str(folder),
    ]

    def batch(group):
        proc = subprocess.run(
            command + [n + ".nss" for n in group],
            cwd=folder,
            capture_output=True,
            timeout=240,
        )
        if proc.returncode:
            raise ValueError(
                (proc.stdout + proc.stderr).decode(errors="replace")[-1500:]
            )
        result = {}
        for name in group:
            raw = (folder / (name + ".ncs")).read_bytes()
            if not raw.startswith(b"NCS V1.0") or int.from_bytes(
                raw[9:13], "big"
            ) != len(raw):
                raise ValueError("Invalid NWScript output for " + name)
            result[name, 2010] = raw
        return result

    result = {}
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        groups = [names[i : i + 40] for i in range(0, len(names), 40)]
        for group in pool.map(batch, groups):
            result.update(group)
            if len(result) % 1000 == 0 or len(result) == len(names):
                print(
                    f"Compiled {len(result)}/{len(names)} supplemental scripts",
                    flush=True,
                )
    return result


def translate(args, module, archive):
    from tools.prepare_dialogues import prepare
    import json

    base = args.output / "translation"
    print("Checking original dialogue conditions", flush=True)
    manifest = prepare(module, [], base)
    known = known_scripts(args.runtime, archive)
    changes = {}
    needed = set()
    native = prepared = 0
    for item in manifest["dialogues"]:
        name = item["resource"]
        raw = archive.get(name, 2029)
        blob, wrappers, count = eligible(
            raw, (base / "override" / (name + ".dlg")).read_bytes(), item, known
        )
        native += count
        if not wrappers:
            continue
        prepared += len(wrappers)
        needed.update(wrappers)
        changes[name, 2029] = blob
    if needed & known:
        raise ValueError("Wrapper name conflicts with existing NWScript")
    totals = dict(
        dialogues=len(changes),
        native_links=native,
        prepared_links=prepared,
        wrappers=len(needed),
    )
    print("Translation coverage", totals, flush=True)
    changes.update(compile_scripts(args, base / "scripts", sorted(needed)))
    # This is the installation manifest. The upstream scratch override
    # directory includes unreviewed links and must never be deployed.
    manifest["dialogues"] = [
        item for item in manifest["dialogues"] if (item["resource"], 2029) in changes
    ]
    manifest["compiled"] = True
    (args.output / "dialogues.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf8"
    )
    return changes, totals
