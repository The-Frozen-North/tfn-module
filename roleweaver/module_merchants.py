"""Conservative, compiled-evidence mapping to existing world-owned stores.

Only simple store openers and an unconditional dialogue path are automatic.
The bounded symbolic walk below calls no game functions and executes no module
code. Source text, arbitrary tags and ambiguous/custom access scripts grant no
permission to bypass native dialogue.
"""

from collections import Counter
from .module_reader.analysis_formats import gff
from .module_reader.script_analysis import analyse

EMPTY = dict(enabled=False, tag="", buy_adjust=0, sell_adjust=0)
# Stable NWN 1 engine action IDs, also usable without nwscript.nss/source files.
CALLS = {238: 0, 200: 2, 217: 1, 42: 1, 378: 4}


def config(value=None):
    value = EMPTY if value is None else value
    if not isinstance(value, dict) or set(value) != set(EMPTY):
        raise ValueError("Invalid imported merchant settings")
    if type(value["enabled"]) is not bool or not isinstance(value["tag"], str):
        raise ValueError("Invalid imported merchant settings")
    if len(value["tag"]) > 64 or any(ord(c) < 32 for c in value["tag"]):
        raise ValueError("Invalid native store tag")
    if value["enabled"] and not value["tag"]:
        raise ValueError("A verified native store is required")
    for key in ("buy_adjust", "sell_adjust"):
        if type(value[key]) is not int or not -100 <= value[key] <= 100:
            raise ValueError("Invalid native store price adjustment")
    return dict(value)


def stores(resources):
    rows = []
    for name, kind in resources.module.index:
        if kind != 2023:
            continue
        for store in gff(resources.module.get(name, kind)).get("StoreList", []):
            rows.append(
                dict(
                    tag=store.get("Tag", ""),
                    area=name,
                    name=resources.text(store.get("LocName")),
                )
            )
    counts = Counter(row["tag"] for row in rows)
    return rows, {tag for tag, count in counts.items() if tag and count == 1}


def opener(raw, store_tags):
    """Resolve only a pure OpenStore call on the actual player/unique placed tag."""
    result = analyse(raw, include_instructions=True)
    code = result["bytecode"]
    if result["warnings"] or len(code) > 500:
        raise ValueError("Incomplete or complex shop script")
    for ins in code:
        if ins["op"] == "ACTION" and ins["operand"][0] not in CALLS:
            raise ValueError("Shop script has custom logic or side effects")
    index = {ins["offset"]: i for i, ins in enumerate(code)}
    stack, returns, opened = [], [], []
    pc, steps = 0, 0
    while pc < len(code):
        steps += 1
        if steps > 1000 or len(stack) > 128 or len(returns) > 16:
            raise ValueError("Shop script exceeds simple-opener limits")
        ins = code[pc]
        pc += 1
        op, arg = ins["op"], ins["operand"]
        if op == "CONST":
            if ins["aux"] not in (3, 5):
                raise ValueError("Unsupported shop constant")
            stack.append(arg)
        elif op == "RSADD":
            stack.append(None)
        elif op in ("CPTOPSP", "CPDOWNSP"):
            offset, size = arg
            if size != 4 or offset % 4 or not -len(stack) <= offset // 4 < 0:
                raise ValueError("Unsupported stack reference")
            target = len(stack) + offset // 4
            if op == "CPTOPSP":
                stack.append(stack[target])
            else:
                stack[target] = stack[-1]
        elif op == "MOVSP":
            if arg > 0 or arg % 4 or -arg // 4 > len(stack):
                raise ValueError("Unsupported stack adjustment")
            if arg:
                del stack[arg // 4 :]
        elif op == "ACTION":
            action, count = arg
            if count != CALLS[action] or len(stack) < count:
                raise ValueError("Invalid shop call")
            args = [stack.pop() for _ in range(count)]
            if action == 238:
                stack.append(("pc",))
            elif action == 200:
                if args[0] not in store_tags or args[1] != 0:
                    raise ValueError("Store tag is missing, ambiguous or dynamic")
                stack.append(("store", args[0]))
            elif action in (217, 42):
                if not isinstance(args[0], tuple):
                    raise ValueError("Unresolved shop access check")
                stack.append(int(action == 42 or args[0] == ("pc",)))
            elif action == 378:
                if (
                    not isinstance(args[0], tuple)
                    or args[0][0] != "store"
                    or args[1] != ("pc",)
                ):
                    raise ValueError("Unresolved shop or customer")
                opened.append(
                    config(
                        dict(
                            enabled=True,
                            tag=args[0][1],
                            buy_adjust=args[2],
                            sell_adjust=args[3],
                        )
                    )
                )
        elif op in ("LOGAND", "LOGOR", "NOT"):
            a = stack.pop()
            if type(a) is not int:
                raise ValueError("Unresolved condition")
            if op == "NOT":
                stack.append(int(not a))
            else:
                b = stack.pop()
                if type(b) is not int:
                    raise ValueError("Unresolved condition")
                stack.append(int(bool(a and b) if op == "LOGAND" else bool(a or b)))
        elif op in ("JMP", "JSR", "JZ", "JNZ"):
            jump = True
            if op in ("JZ", "JNZ"):
                condition = stack.pop()
                if type(condition) is not int:
                    raise ValueError("Unresolved condition")
                jump = bool(condition) == (op == "JNZ")
            if jump:
                if op == "JSR":
                    returns.append(pc)
                pc = index[ins["target"]]
        elif op == "RETN":
            if not returns:
                break
            pc = returns.pop()
        elif op != "NOP":
            raise ValueError("Unsupported custom shop logic")
    if len(opened) != 1:
        raise ValueError("No single native store open operation")
    return opened[0]


def detect(document, original_handler, resources, store_tags):
    findings, verified = [], []
    scripts = {
        node.get("Script")
        for group in ("EntryList", "ReplyList")
        for node in document.get(group, [])
        if node.get("Script")
    }
    for script in sorted(scripts):
        try:
            raw, _ = resources.get(script, 2010)
            decoded = analyse(raw, include_instructions=True)
            if not any(
                i["op"] == "ACTION" and i["operand"][0] == 378
                for i in decoded["bytecode"]
            ):
                continue
            findings.append(script)
            mapping = opener(raw, store_tags)
        except (KeyError, ValueError, IndexError, TypeError):
            continue
        # At least one fully unconditional path must reach the opener without
        # executing any other action. Do not flatten native quest/access gates.
        pending = [
            ("EntryList", e.get("Index"), frozenset())
            for e in document.get("StartingList", [])
            if not e.get("Active")
        ]
        walked = 0
        while pending and walked < 2000:
            group, index, seen = pending.pop()
            walked += 1
            if (
                (group, index) in seen
                or type(index) is not int
                or not 0 <= index < len(document.get(group, []))
            ):
                continue
            node = document[group][index]
            if node.get("Quest") or node.get("Speaker"):
                continue
            action = node.get("Script", "")
            if action == script:
                # Do not bypass actions/conditions that normally follow a shop
                # opening (for example a toll or quest update on a later node).
                if not node.get("EntriesList") and not node.get("RepliesList"):
                    verified.append((script, mapping))
                    break
                continue
            if action:
                continue
            other, links = (
                ("ReplyList", "RepliesList")
                if group == "EntryList"
                else ("EntryList", "EntriesList")
            )
            pending.extend(
                (other, e.get("Index"), seen | {(group, index)})
                for e in node.get(links, [])
                if not e.get("Active")
            )
    unique = {tuple(sorted(m.items())) for _, m in verified}
    safe = (
        len(unique) == 1
        and original_handler in ("", "nw_c2_default4")
        and not any(document.get(k) for k in ("EndConversation", "EndConverAbort"))
    )
    return dict(
        settings=verified[0][1] if safe else dict(EMPTY),
        verified=bool(safe),
        scripts=findings,
        note=(
            "Uses the existing native store; stock and transactions remain module-owned."
            if safe
            else (
                "Custom, conditional, ambiguous or unresolved store access: use the original shop dialogue; manual integration is required."
                if findings
                else "No verified native merchant detected."
            )
        ),
    )
