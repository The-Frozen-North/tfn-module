import json

import pytest

import tfn


def pytest_addoption(parser):
    parser.addoption("--update-baselines", action="store_true",
                     help="accept the current problems as the known ones")
    parser.addoption("--update-golden", action="store_true",
                     help="accept the current module data as correct")


@pytest.fixture(scope="session")
def scan():
    return tfn.scan()


@pytest.fixture(scope="session")
def problems(scan):
    return scan[0]


@pytest.fixture(scope="session")
def facts(scan):
    return scan[1]


def write(path, data):
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                    encoding="utf-8", newline="\n")


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


@pytest.fixture(scope="session")
def baseline(request):
    """compare(check, file, problems): fail on new problems, and on fixed ones still listed."""
    update = request.config.getoption("--update-baselines")
    known, changed = {}, set()

    def compare(check, name, found):
        if check not in known:
            known[check] = read(tfn.BASELINES / f"{check}.json")
        old, new = known[check].get(name, []), sorted(found)
        if update:
            if old != new:
                known[check][name] = new
                changed.add(check)
            return
        added, gone = sorted(set(new) - set(old)), sorted(set(old) - set(new))
        text = "".join(f"\n  new problem: {p}" for p in added)
        text += "".join(f"\n  fixed, so remove it with --update-baselines: {p}" for p in gone)
        assert not text, f"{check} in {name}:{text}"

    yield compare
    for check in changed:
        write(tfn.BASELINES / f"{check}.json", {k: v for k, v in known[check].items() if v})


@pytest.fixture
def golden(request):
    def compare(name, data):
        path = tfn.GOLDEN / f"{name}.json"
        data = json.loads(json.dumps(data))
        if request.config.getoption("--update-golden"):
            write(path, data)
            return
        old = read(path)
        diff = [k for k in sorted(set(old) | set(data)) if old.get(k) != data.get(k)]
        text = "".join(f"\n  {k}:\n    was {json.dumps(old.get(k))[:600]}\n    now {json.dumps(data.get(k))[:600]}"
                       for k in diff[:10])
        assert not diff, (f"{len(diff)} entries in {name} changed. If you meant to, run with --update-golden "
                          f"and commit the diff.{text}")
    return compare
