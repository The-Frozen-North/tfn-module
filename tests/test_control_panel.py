"""The control panel's own code. Docker isn't needed: what it would say is faked.

Set TFN_TEST_BUILD=1 to also build the real module with this system's tools.
"""
import os
import re
import shutil
import struct
import sys
import time

import pytest

import tfn

sys.path[:0] = [str(tfn.ROOT / "tools" / "control_panel"), str(tfn.ROOT / "tools")]
import config  # noqa: E402
import core  # noqa: E402

COMPOSE = tfn.ROOT / "server" / "docker-compose-template.yml"
LIVE = {"name": "The Frozen North", "public": True, "player_password": "", "dm_password": "snow-bear", "admin_name": "Some One",
        "admin_key": "ABCD1234", "admin2_name": "", "admin2_key": "", "webhook": "", "bug_webhook": ""}


@pytest.fixture
def root(tmp_path):
    """A repo with only the settings files in it."""
    for name in (".env.sample", "docker-compose-dev.yml", "docker-compose-dev-seed.yml", "config/common.env",
                 "server/docker-compose-template.yml", "templates/env.2da"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        shutil.copyfile(tfn.ROOT / name, tmp_path / name)
    return tmp_path


def changed_lines(old, new):
    return sorted(set(new.splitlines()) - set(old.splitlines()))


# Settings

def test_game_rules_change_only_their_own_lines(root):
    path = root / "config" / "common.env"
    before = config.read(path)
    config.save_rules(root, config.rules(root))
    assert config.read(path) == before
    config.save_rules(root, {**config.rules(root), "NWN_MAXCLIENTS": "20"})
    assert changed_lines(before, config.read(path)) == ["NWN_MAXCLIENTS=20"]


@pytest.mark.parametrize("change", [{"NWN_MAXCLIENTS": "lots"}, {"NWN_MAXLEVEL": "41"}, {"NWN_MINLEVEL": "13"}])
def test_bad_game_rules_are_refused(root, change):
    with pytest.raises(ValueError):
        config.save_rules(root, {**config.rules(root), **change})


def test_windows_line_endings_survive(root):
    path = root / "config" / "common.env"
    path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    config.save_rules(root, {**config.rules(root), "NWN_MAXCLIENTS": "20"})
    assert path.read_bytes().count(b"\n") == path.read_bytes().count(b"\r\n")
    compose = "    - NWN_PORT=5134\r\n    ports:\r\n"
    assert config.set_compose(compose, "NWN_DMPASSWORD", "x") == \
        "    - NWN_PORT=5134\r\n    - NWN_DMPASSWORD=x\r\n    ports:\r\n"


def test_dev_settings_keep_the_rest_of_env(root):
    (root / ".env").write_text("NWN_ROOT=C:\\Games\\NWN\n")
    config.save_dev_settings(root, {"decoration": True, "dm_password": "abc"})
    assert (root / ".env").read_text().startswith("NWN_ROOT=C:\\Games\\NWN\n")
    assert config.dev_settings(root) == {"decoration": True, "dm_password": "abc"}


def test_theme_is_kept_in_env(root):
    assert config.theme(root) == "auto"
    config.save_theme(root, "dark")
    assert config.theme(root) == "dark" and (root / ".env").read_text() == "TFN_PANEL_THEME=dark\n"


def test_live_settings_round_trip(root):
    config.save_live_settings(root, {**LIVE, "webhook": "https://discord.com/api/webhooks/123/ab-C_d"})
    assert config.live_settings(root) == {**LIVE, "webhook": "/api/webhooks/123/ab-C_d/slack"}
    text = config.read(root / "server" / "docker-compose.yml")
    assert '- NWN_SERVERNAME="The Frozen North"' in text and "- NWN_PORT=5134" in text
    # Emptying a password takes the line out again.
    config.save_live_settings(root, {**LIVE, "player_password": "secret"})
    config.save_live_settings(root, LIVE)
    assert config.read(root / "server" / "docker-compose.yml") == text


def test_live_settings_leave_unusual_values_alone(root):
    config.save_live_settings(root, LIVE)
    path = root / "server" / "docker-compose.yml"
    config.write(path, config.read(path).replace("NWN_DMPASSWORD=snow-bear", "NWN_DMPASSWORD=has%odd&signs"))
    config.save_live_settings(root, {**config.live_settings(root), "name": "Frozen"})
    assert "NWN_DMPASSWORD=has%odd&signs" in config.read(path)


@pytest.mark.parametrize("change", [
    {"name": "TFN DEV"}, {"name": "SEED"}, {"name": ""}, {"dm_password": ""}, {"dm_password": "a b"}, {"admin_key": ""},
    {"webhook": "https://example.com/api/webhooks/1/a"}])
def test_bad_live_settings_are_refused(root, change):
    with pytest.raises(ValueError):
        config.save_live_settings(root, {**LIVE, **change})
    assert not config.live_is_set_up(root)


@pytest.mark.parametrize("name", ["Frozen: North #1", "Zoë's place", "50$ North"])
def test_awkward_server_names_are_still_valid_yaml(name):
    yaml = pytest.importorskip("yaml")
    text = config.set_compose(config.read(COMPOSE), "NWN_SERVERNAME", name)
    env = yaml.safe_load(text)["services"]["tfn-server"]["environment"]
    # Compose turns $$ into $, and the quotes have always been part of the value.
    assert f'NWN_SERVERNAME="{name}"'.replace("$", "$$") in env
    assert config.get_compose(text, "NWN_SERVERNAME") == name


# What the panel relies on in the module and the compose files

def test_seeding_matches_the_module():
    text = config.read(tfn.ROOT / "src" / "nss" / "on_mod_load.nss")
    assert set(re.findall(r"const int (SEED_\w+) = \d;", text)) == set(core.STAGES)
    assert {p.stem for p in core.DUMPS.glob("*.txt")} == set(core.STAGES.values())
    assert core.SEEDED in text
    assert core.READY in config.read(tfn.ROOT / "src" / "nss" / "mod_check_init.nss")


def test_dev_start_changes_only_its_two_settings(monkeypatch, root):
    (root / "override").mkdir()
    (root / "override" / "a.2da").write_text("2DA")
    (root / "movies").mkdir()
    (root / "movies" / "prelude.wbm").write_text("")
    config.save_dev_settings(root, {"decoration": True, "dm_password": "abc"})
    build = root / ".build"
    (build / "database").mkdir(parents=True)
    for name in core.STAGES.values():
        (build / "database" / f"{name}.sqlite3").write_text("kept")
    monkeypatch.setattr(core, "ROOT", root)
    monkeypatch.setattr(core, "BUILD", build)
    core.prepare_dev(core.Job(lambda line: None))
    old, new = config.read(root / "docker-compose-dev.yml"), config.read(build / "docker-compose-dev.yml")
    assert [line.strip() for line in changed_lines(old, new)] == ["- NWN_DMPASSWORD=abc", "- TFN_SKIP_PRETTIFY=0"]
    assert (build / "override" / "a.2da").exists()
    assert (build / "database" / "spawns.sqlite3").read_text() == "kept"


# Builds and seeding

def small_module(path, resources):
    keys = b"".join(name.encode().ljust(16, b"\0") + struct.pack("<IHH", i, kind, 0) for i, (name, kind) in enumerate(resources))
    head = b"MOD V1.0" + struct.pack("<IIIIII", 0, 0, len(resources), 160, 160, 160 + len(keys))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(head.ljust(160, b"\0") + keys)


def test_module_state(monkeypatch, tmp_path):
    src, module = tmp_path / "src", tmp_path / "modules" / "TFN.mod"
    for name in ("are/core.are.json", "are/dock.are.json", "nss/a.nss"):
        (src / name).parent.mkdir(parents=True, exist_ok=True)
        (src / name).write_text("{}")
        os.utime(src / name, (1000, 1000))
    monkeypatch.setattr(core, "SRC", src)
    monkeypatch.setattr(core, "MODULE", module)
    assert core.module_state() is None
    small_module(module, [("core", 2012), ("core", 2023), ("a", 2010)])
    os.utime(module, (1000, 1000))
    state = core.module_state()
    assert (state.areas, state.total, state.full, state.current) == (1, 2, False, True)
    os.utime(src / "are/dock.are.json", (2000, 2000))    # not in this module, so it doesn't matter
    assert core.module_state().current
    os.utime(src / "nss/a.nss", (2000, 2000))
    assert not core.module_state().current


def test_a_failed_build_keeps_the_last_module(monkeypatch, tmp_path):
    monkeypatch.setattr(core, "MODULE", tmp_path / "TFN.mod")
    core.MODULE.write_text("good")
    with pytest.raises(core.Problem):
        with core.keep_old_module():
            core.MODULE.write_text("half")
            raise core.Problem("no")
    assert core.MODULE.read_text() == "good"
    with core.keep_old_module():
        core.MODULE.write_text("new")
    assert [p.name for p in tmp_path.iterdir()] == ["TFN.mod"] and core.MODULE.read_text() == "new"


def test_build_output_finds_script_errors():
    log = []
    output = core.BuildOutput(core.Job(log.append))
    for line in ("Compiling a.nss", "Error: zz_bad.nss(12)", "... NSC1002", "... Type mismatch", "Compiling b.nss",
                 "Success: done"):
        output(line)
    output.finish()
    assert output.errors == ["zz_bad.nss(12): Type mismatch"]
    assert output.counts["scripts"] == 2 and log == ["zz_bad.nss(12): Type mismatch", "Success: done"]


def test_an_error_nasher_missed_is_still_shown(monkeypatch, tmp_path):
    """nasher can quit reading before the compiler's last lines, and then only says which scripts failed."""
    monkeypatch.setattr(core, "MODULE", tmp_path / "TFN.mod")
    monkeypatch.setattr(core, "BUILD", tmp_path)

    class FakeJob(core.Job):
        def run(self, cmd, each=None, **more):
            if cmd == ["nasher"]:
                lines = ["Warning: Compiled only 0 of 1 scripts. The following executable scripts do not have",
                         "... matching .ncs:", "... zz_bad.nss"]
            else:
                lines = ["zz_bad.nss(1): Error: NSC1002: Type mismatch"]
            for line in lines:
                each(line)
            return 1

    with pytest.raises(core.Problem, match=r"1 script doesn't compile[^$]*zz_bad\.nss\(1\): Type mismatch"):
        core.run_build(FakeJob(lambda line: None), ["nasher"])


def test_server_log_lines_are_readable():
    line = "\x1b[37mI [2026-12-30 04:57:43] [NWNX_ServerLogRedirector] [ServerLogRedirector.cpp:36] (Server) Loading\x1b[0m\x1b[39m"
    assert core.plain(line) == "04:57:43  Loading"
    assert core.plain("Server: Loading") == "Server: Loading"


@pytest.mark.parametrize("log, saved", [(["working"], False), (["working", core.SEEDED], True)])
def test_seeding_saves_only_a_finished_run(monkeypatch, tmp_path, log, saved):
    calls = []
    monkeypatch.setattr(core, "BUILD", tmp_path)
    monkeypatch.setattr(core, "module_state", lambda: core.Module(2, 2, True))
    monkeypatch.setattr(core, "need_docker", lambda: core.Status("ok"))
    monkeypatch.setattr(core, "docker", lambda: "docker")
    monkeypatch.setattr(core, "container", lambda folder, file: "abc")
    for name in ("stop_dev", "prepare_dev", "load_databases", "clear_sent_scripts", "compile_stages", "compose"):
        monkeypatch.setattr(core, name, lambda *a, _name=name: calls.append(_name))
    monkeypatch.setattr(core, "save_dumps", lambda job, names: calls.append("save_dumps") or names)

    class FakeJob(core.Job):
        def run(self, cmd, each=None, **more):
            [each(line) for line in log]
            return 0

    if saved:
        assert "treasures" in core.seed(FakeJob(calls.append), ["SEED_TREASURES"])
    else:
        with pytest.raises(core.Problem):
            core.seed(FakeJob(calls.append), ["SEED_TREASURES"])
        assert calls[-1] == "load_databases"    # the dev server gets good data back
    assert ("save_dumps" in calls) == saved


def test_seeding_refuses_a_partial_or_old_module(monkeypatch):
    for state in (None, core.Module(13, 504, True), core.Module(504, 504, False)):
        monkeypatch.setattr(core, "module_state", lambda: state)
        with pytest.raises(core.Problem, match="full module"):
            core.seed(core.Job(), ["SEED_SPAWNS"])


def test_which_scripts_can_be_compiled():
    assert core.has_main("on_mod_load") and not core.has_main("inc_debug")
    assert core.script_name(" On_Mod_Load.nss ") == "on_mod_load"
    for bad in ("", "../x", "no_such_script"):
        with pytest.raises(core.Problem):
            core.script_name(bad)


# The window and the real tools

def every_widget(widget):
    yield widget
    for child in widget.winfo_children():
        yield from every_widget(child)


def test_themes_have_the_same_roles_and_no_twins():
    widgets = pytest.importorskip("widgets", exc_type=ImportError)
    assert widgets.LIGHT.keys() == widgets.DARK.keys()
    for theme in (widgets.LIGHT, widgets.DARK):
        assert len(set(theme.values())) == len(theme)


def contrast(a, b):
    def light(color):
        parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        parts = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]
    high, low = sorted((light(a), light(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def test_text_is_readable_in_both_themes():
    widgets = pytest.importorskip("widgets", exc_type=ImportError)
    for theme in (widgets.LIGHT, widgets.DARK):
        pairs = [(t, b) for t in ("text", "soft") for b in ("paper", "side")]
        pairs += [(t, "paper") for t in ("link", "green", "amber", "red")] + [("pale_text", "pale")]
        pairs += [("text", b) for b in ("amber_pale", "red_pale", "green_pale", "pale")]
        for text, back in pairs:
            assert contrast(theme[text], theme[back]) >= 4.5, (text, back)
        for fill in ("blue", "danger"):
            assert contrast(widgets.ON_FILL, theme[fill]) >= 4.5, fill


def test_every_page_opens_and_fits(monkeypatch):
    tk = pytest.importorskip("tkinter")
    import tkinter.ttk  # noqa: F401
    import app
    import widgets
    monkeypatch.setattr(core, "docker", lambda: None)
    monkeypatch.setattr(core, "sent_scripts", lambda: ["on_mod_load"])
    # The real one runs git status, which can take longer than the theme check below waits.
    monkeypatch.setattr(core, "source_version", lambda: ("master", "abc123", 0))
    try:
        panel = app.Panel()
    except tk.TclError as error:
        pytest.skip(f"no screen: {error}")
    def fits(what):
        """Nothing is cut off at the window's smallest size, and there's still a log to read."""
        panel.update()
        space, page = panel.pages_area.winfo_width(), panel.page.winfo_reqwidth()
        log = panel.logs["Activity"][1].winfo_height()
        print(f"{what}: {page} of {space} wide, log {log} high")
        assert page <= space and log > 80, what

    try:
        panel.geometry("{}x{}".format(*panel.minsize()))
        for name in panel.pages:
            panel.open_page(name)
            fits(name)
        panel.open_page("Settings")
        for name in panel.page.forms:
            panel.page.show(name)
            fits(name)
        panel.open_page("Tools")
        panel.sent = core.sent_scripts()
        panel.render()
        fits("Sent scripts")
        assert panel.page.sent_row.winfo_ismapped()
        panel.now = core.Status("missing")
        panel.render()
        fits("Docker message")
        # The last two: auto, while the system goes from light to dark.
        for choice, system, dark in (("dark", False, True), ("light", True, False), ("auto", False, False), ("auto", True, True)):
            monkeypatch.setattr(app, "system_is_dark", lambda: system)
            if panel.theme != choice:
                panel.system_dark = system
                panel.set_theme(choice)
            limit = time.time() + 10
            while panel.system_dark != system and time.time() < limit:
                panel.look_again.set()
                panel.update()
                time.sleep(0.02)
            assert panel.theme == choice and panel.system_dark == system
            theme = set((widgets.DARK if dark else widgets.LIGHT).values())
            for w in every_widget(panel):
                if not isinstance(w, tk.ttk.Widget):
                    used = {str(w[o]) for o in ("background", "foreground") if o in w.keys() and w.winfo_class() != "Canvas"}
                    assert used <= theme, (w, used - theme)
        fits("Dark mode")
        assert "install Docker Desktop" in panel.docker_text["text"] and panel.docker_bar.winfo_ismapped()
    finally:
        panel.destroy()


@pytest.mark.skipif(not os.environ.get("TFN_TEST_BUILD"), reason="slow, set TFN_TEST_BUILD=1")
def test_real_build():
    job = core.Job()
    core.build_full(job)
    state = core.module_state()
    assert state.full and state.current
    assert not core.missing_databases(core.BUILD / "database")
    assert core.check_script(job, "on_mod_load") == "on_mod_load compiles."
    bad = core.SRC / "nss" / "zz_bad.nss"
    bad.write_text("void main() { PrintString(5); }\n")
    try:
        with pytest.raises(core.Problem, match=r"zz_bad\.nss\(1\)"):
            core.build_full(job)
        with pytest.raises(core.Problem, match="doesn't compile"):
            core.check_script(job, "zz_bad")
        bad.write_text('void main() { PrintString("a") }\n')
        with pytest.raises(core.Problem):
            core.check_script(job, "zz_bad")
    finally:
        bad.unlink()
    assert core.module_state().full
