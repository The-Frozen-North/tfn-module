"""Checks on the NWScript source that the compiler doesn't make."""
import re

import pytest

import tfn

ALL = tfn.files("nss")
OURS = [p for p in ALL if not tfn.VENDORED.match(p.stem)]
BASE = {p.stem.lower() for p in tfn.BASE_NSS.glob("*.nss")}
QUEST_CALL = re.compile(r'\b(?:Get|Set)QuestEntry\s*\(\s*[^,"]+,\s*"([^"]+)"\s*(?:,\s*(\d+))?')


@pytest.fixture(scope="module")
def ctx():
    return tfn.context()


def by_name(paths):
    return pytest.mark.parametrize("path", paths, ids=lambda p: p.stem)


@by_name(ALL)
def test_name(path):
    assert re.fullmatch(r"[a-z0-9_]{1,16}", path.stem), "script names are 1 to 16 of a-z, 0-9 and _"


@by_name(ALL)
def test_includes_exist(path):
    names = tfn.names("nss") | BASE if not hasattr(test_includes_exist, "names") else test_includes_exist.names
    test_includes_exist.names = names
    missing = [i for i in re.findall(r'^\s*#include\s+"([^"]+)"', tfn.script(path), re.M) if i.lower() not in names]
    assert not missing


@by_name(OURS)
def test_executed_scripts_exist(path, ctx, baseline):
    used = re.findall(r'\bExecuteScript\s*\(\s*"([^"]+)"\s*[,)]', tfn.script(path))
    baseline("executed_scripts", path.stem, {f"missing script {s}" for s in used if s.lower() not in ctx["scripts"]})


@by_name(OURS)
def test_created_resources_exist(path, ctx, baseline):
    text = tfn.script(path)
    found = {f"missing item {r}" for r in re.findall(r'\bCreateItemOnObject\s*\(\s*"([^"]+)"\s*[,)]', text)
             if r.lower() not in ctx["uti"]}
    found |= {f"missing creature {r}" for r in
              re.findall(r'\bCreateObject\s*\(\s*OBJECT_TYPE_CREATURE\s*,\s*"([^"]+)"\s*,', text)
              if r.lower() not in ctx["utc"]}
    baseline("created_resources", path.stem, found)


@by_name(OURS)
def test_quest_stages_in_scripts_exist(path, ctx, baseline):
    found = set()
    for tag, stage in QUEST_CALL.findall(tfn.script(path)):
        if tag not in ctx["journal"]:
            found.add(f"journal has no quest {tag}")
        elif stage and int(stage) and int(stage) not in ctx["journal"][tag]:
            found.add(f"journal quest {tag} has no stage {stage}")
    baseline("script_quest_stages", path.stem, found)
