"""Every check in checks.py, run on every resource it applies to."""
import pytest

import checks
import tfn

CASES = [pytest.param(name, p.name, id=f"{name}-{p.name.removesuffix('.json')}")
         for name, (kinds, _) in checks.CHECKS.items() for kind in kinds for p in tfn.files(kind)]


@pytest.mark.parametrize("check, name", CASES)
def test_resource(check, name, problems, baseline):
    baseline(check, name, problems[check, name])


def test_no_two_resources_share_a_blueprint_type_and_name():
    for kind in tfn.JSON_KINDS:
        found = [tfn.resref(p).lower() for p in tfn.files(kind)]
        assert len(found) == len(set(found)), kind


def test_every_area_has_all_its_files(facts, baseline):
    are, git, gic = (tfn.names(k) for k in ("are", "git", "gic"))
    listed = set(facts["module.ifo.json"]["areas"])
    found = [f"{a}: no .git" for a in are - git] + [f"{a}: no .gic" for a in are - gic]
    found += [f"{a}: .git without .are" for a in git - are] + [f"{a}: .gic without .are" for a in gic - are]
    found += [f"{a}: not in module.ifo" for a in are - listed] + [f"{a}: in module.ifo only" for a in listed - are]
    baseline("area_files", "module", found)


def test_every_variable_is_read_by_a_script(facts, baseline):
    """Catches typos like quest3_xp_tier and heartbeatr_script."""
    import re
    literals = set()
    for folder in (tfn.NSS, tfn.BASE_NSS):
        for p in folder.glob("*.nss"):
            literals |= set(re.findall(r'"([^"\n]*)"', tfn.script(p)))
    where = {}
    for name, fact in facts.items():
        for var in fact["vars"]:
            parts = [x for x in re.split(r"\d+", var) if x]
            if var not in literals and not (re.search(r"\d", var) and all(x in literals for x in parts)):
                where.setdefault(re.sub(r"\d+", "#", var), set()).add(name)
    for var in sorted(set(where) | set(__import__("conftest").read(tfn.BASELINES / "unread_variables.json"))):
        baseline("unread_variables", var, where.get(var, ()))
