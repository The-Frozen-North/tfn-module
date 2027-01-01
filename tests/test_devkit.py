"""The dev server cheats in dev/ stay out of the module and the live server, and only work for listed CD keys."""
import re
import sys

import pytest

import tfn
from test_compile import compile_scripts

KIT = tfn.ROOT / "dev" / "nss"
COMPOSE = tfn.ROOT / "docker-compose-devkit.yml"
sys.path[:0] = [str(tfn.ROOT / "dev"), str(tfn.ROOT / "tools" / "control_panel")]
import kit  # noqa: E402


def text(name):
    return (KIT / f"{name}.nss").read_text(encoding="utf-8")


def body(name, function):
    """A function from its opening brace on."""
    return re.search(rf"^\w+ {function}\([^)]*\)\s*\{{(.*?)^\}}", text(name), re.M | re.S)[1].strip()


def test_the_devkit_compiles(tmp_path):
    scripts = [p for p in KIT.glob("*.nss") if "void main()" in p.read_text(encoding="utf-8")]
    assert not compile_scripts(scripts, tmp_path)
    assert {p.stem for p in tmp_path.glob("*.ncs")} == {"devkit_init", "devkit_chat", "devkit_tick"}


def test_the_module_has_no_trace_of_it():
    assert not [p.name for p in (tfn.ROOT / "src").rglob("devkit*")]
    assert not [p.name for p in tfn.files("nss") if "devkit" in tfn.script(p).lower()]


def test_only_its_own_compose_file_loads_it():
    others = [p for p in tfn.ROOT.glob("docker-compose*.yml") if p != COMPOSE]
    assert others and not [p.name for p in others if "devkit" in p.read_text(encoding="utf-8").lower()]


def test_nobody_is_allowed_by_default():
    assert re.search(r"^TFN_DEVKIT_CDKEYS=$", (tfn.ROOT / ".env.sample").read_text(encoding="utf-8"), re.M)
    assert re.search(r"TFN_DEVKIT_CDKEYS=$", COMPOSE.read_text(encoding="utf-8"), re.M)


def test_every_way_in_checks_the_cd_key_first():
    assert body("devkit_inc", "DevkitCommand").startswith("if (!DevkitAllowed(oPC)) return DEVKIT_LOCKED;")
    assert "!DevkitAllowed(GetPCChatSpeaker())" in text("devkit_chat")
    run = body("devkit_tick", "DevkitRun")
    assert run.index("DevkitPlayer()") < run.index("DEVKIT_LOCKED") < run.index("DevkitCommand(") < run.index("ExecuteScript(")
    start = text("devkit_init")
    assert start.index('DevkitKeys() == ""') < start.index("SetEventScript(")


@pytest.mark.parametrize("line", ["", "TFN_DEVKIT_CDKEYS=\n", "TFN_DEVKIT_CDKEYS=SHORT\n", "TFN_DEVKIT_CDKEYS=ABCD123;\n"])
def test_it_will_not_start_without_a_good_key(monkeypatch, tmp_path, line):
    monkeypatch.setattr(kit, "ROOT", tmp_path)
    (tmp_path / ".env").write_text(line, encoding="utf-8")
    with pytest.raises(kit.core.Problem, match="TFN_DEVKIT_CDKEYS"):
        kit.allowed_keys()


def test_it_takes_several_keys(monkeypatch, tmp_path):
    monkeypatch.setattr(kit, "ROOT", tmp_path)
    (tmp_path / ".env").write_text("TFN_DEVKIT_CDKEYS=abcd1234, EFGH5678\n", encoding="utf-8")
    assert kit.allowed_keys() == "ABCD1234,EFGH5678"
