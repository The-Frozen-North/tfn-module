"""Checks tools/lookup.py, the search helper the docs tell AI sessions to use."""
import importlib.util
import struct

import pytest

import tfn

spec = importlib.util.spec_from_file_location("lookup", tfn.ROOT / "tools" / "lookup.py")
lookup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lookup)


def run(capsys, *argv):
    lookup.main(list(argv))
    return capsys.readouterr().out


def test_dlg_prints_lines_and_conditions(capsys):
    out = run(capsys, "dlg", "ferryman")
    assert "E0 NPC: I can take you to any district" in out
    assert "if dlg_ferry_curchk(target=FERRY_CORE):" in out
    assert "[does dlg_ferry_tele(target=FERRY_CORE)]" in out
    assert "(shown above)" in out


def test_dlg_from_one_node(capsys):
    out = run(capsys, "dlg", "ferryman", "--start", "E15", "--depth", "1")
    assert "\nE15 NPC: Sure. The trip will cost you" in out
    assert "links below" in out


def test_var_finds_setters_and_readers(capsys):
    out = run(capsys, "var", "cost")
    assert "src/git/core.git.json on creature" in out
    assert "src/nss/dlg_ferry_init.nss" in out


def test_var_warns_when_nothing_reads_it(capsys):
    out = run(capsys, "var", "heartbeatr_script")
    assert "src/git/core.git.json" in out
    assert "No script reads it" in out


def test_script(capsys):
    out = run(capsys, "script", "dlg_ferry_chkc")
    assert "condition" in out
    assert "src/dlg/ferryman.dlg.json" in out
    assert "doesn't exist" in run(capsys, "script", "no_such_script1").lower()


def test_func(capsys):
    out = run(capsys, "func", "CharismaDiscountedGold")
    assert "src/nss/inc_gold.nss" in out
    assert "dlg_ferry_tele.nss" in out


def test_includes(capsys):
    out = run(capsys, "includes", "inc_gold")
    assert "inc_ctoken" in out
    assert "dlg_ferry_init" in out


def test_quest(capsys):
    out = run(capsys, "quest", "q_mirror")
    assert "nwood_setara" in out
    assert "(completes the quest)" in out


def test_res_and_text_and_area(capsys):
    assert "src/dlg/ferryman.dlg.json" in run(capsys, "res", "ferry")
    assert "ferryman.dlg.json" in run(capsys, "text", "hire a ferry")
    out = run(capsys, "area", "core")
    assert "heartbeatr_script" in out and "In the module area list: yes" in out


def test_2da_from_override(capsys):
    out = run(capsys, "2da", "baseitems", "0")
    assert "override/baseitems.2da" in out
    assert "label: shortsword" in out


def _fake_game(root):
    """A tiny install: one KEY, one BIF holding spells.2da, and a dialog.tlk."""
    two_da = b"2DA V2.0\n\n   Label   SpellDesc\n0  Acid    1001\n1  Bless   1002\n"
    data = root / "data"
    data.mkdir(parents=True)
    bif = b"BIFFV1  " + struct.pack("<III", 1, 0, 20) + struct.pack("<IIII", 0, 36, len(two_da), 2017) + two_da
    (data / "base_2da.bif").write_bytes(bif)
    name = b"data\\base_2da.bif\0"
    file_table, name_off = 64, 64 + 12
    key_off = name_off + len(name)
    key = (b"KEY V1  " + struct.pack("<IIII", 1, 1, file_table, key_off) + bytes(64 - 24)
           + struct.pack("<IIHH", len(bif), name_off, len(name), 1) + name
           + struct.pack("<16sHI", b"spells", 2017, 0))
    (data / "nwn_base.key").write_bytes(key)
    texts = [b"", b"Bless lets allies fight better."]
    entries_off = 20 + 40 * len(texts)
    table, blob = b"", b""
    for t in texts:
        table += struct.pack("<I16sIIIIf", 1 if t else 0, b"", 0, 0, len(blob), len(t), 0.0)
        blob += t
    tlk = root / "lang" / "en" / "data"
    tlk.mkdir(parents=True)
    (tlk / "dialog.tlk").write_bytes(b"TLK V3.0" + struct.pack("<III", 0, len(texts), entries_off) + table + blob)


def test_2da_and_tlk_from_the_game(capsys, tmp_path, monkeypatch):
    _fake_game(tmp_path)
    monkeypatch.setenv("NWN_ROOT", str(tmp_path))
    out = run(capsys, "2da", "spells", "1")
    assert "SpellDesc: 1002" in out and "game data (base_2da.bif)" in out
    assert run(capsys, "tlk", "1").strip() == "Bless lets allies fight better."


def test_nothing_needs_the_game_by_default(capsys, monkeypatch):
    monkeypatch.delenv("NWN_ROOT", raising=False)
    monkeypatch.setattr(lookup, "nwn_root", lambda: None)
    with pytest.raises(SystemExit) as e:
        run(capsys, "2da", "spells", "1")
    assert "NWN_ROOT" in str(e.value)
