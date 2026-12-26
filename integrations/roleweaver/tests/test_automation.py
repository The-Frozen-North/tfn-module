"""Offline launcher tests. No game, Add-on, GitHub or server required."""

import contextlib
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

# TFN's own test workers import a different top-level checks.py. Keep
# the integration directory off their search path during test collection.
with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1]), *sys.path]):
    import automate
    import stage


class LauncherTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.game = self.root / "Neverwinter Nights"
        self.output = self.root / "new build"

    def parse(self, *flags):
        argv = [
            "automate.py",
            "--runtime",
            str(self.game),
            "--includes",
            str(self.root / "headers"),
            "--output",
            str(self.output),
            *flags,
        ]
        with patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()):
            return automate.options()

    def test_refuse_existing_output_or_unsafe_options(self):
        for flags in (
            ("--world", "bad/id"),
            ("--place", "--academy"),
            ("--place", "--dm-spawns"),
            ("--output", str(self.game / "data" / "out")),
            ("--output", str(automate.ROOT / "src" / "out")),
        ):
            with self.subTest(flags=flags), self.assertRaises(SystemExit):
                self.parse(*flags)
        self.output.mkdir()
        sentinel = self.output / "existing.txt"
        sentinel.write_text("keep")
        with self.assertRaises(SystemExit):
            self.parse()
        self.assertEqual(sentinel.read_text(), "keep")

    def test_tool_paths_are_platform_specific(self):
        with patch.object(stage.os, "name", "posix"), patch.object(
            stage.sys, "platform", "linux"
        ):
            nasher, compiler, utilities = stage.tool_paths(self.root)
            self.assertEqual(nasher, self.root / "tools/linux/nasher/nasher")
            self.assertEqual(compiler, self.root / "tools/linux/nwnsc/nwnsc")
            self.assertEqual(
                utilities["erf"], self.root / "tools/linux/neverwinter/nwn_erf"
            )
        with patch.object(stage.os, "name", "nt"):
            self.assertEqual(
                stage.tool_paths(self.root)[1], self.root / "tools/win/nwnsc/nwnsc.exe"
            )
        with patch.object(stage.os, "name", "posix"), patch.object(
            stage.sys, "platform", "darwin"
        ):
            with self.assertRaisesRegex(ValueError, "stage-only"):
                stage.tool_paths(self.root)

    def test_incomplete_game_would_lose_dialogue(self):
        data = self.game / "data"
        data.mkdir(parents=True)
        for name in ("nwn_base.key", "nwn_retail.key"):
            (data / name).write_bytes(b"KEY V1  ")
        with self.assertRaisesRegex(ValueError, "dialog.tlk"):
            automate.check_runtime(self.game)
        table = self.game / "lang/en/data/dialog.tlk"
        table.parent.mkdir(parents=True)
        table.write_bytes(b"TLK V3.0" + struct.pack("<III", 0, 1, 60))
        with self.assertRaisesRegex(ValueError, "Invalid game dialogue"):
            automate.check_runtime(self.game)
        table.write_bytes(table.read_bytes() + bytes(40))
        automate.check_runtime(self.game)

    def test_check_never_starts_a_build(self):
        with patch.object(
            automate, "options", return_value=self.parse("--check")
        ), patch.object(automate, "preflight") as inspect, patch.object(
            automate, "run"
        ) as run, patch.dict(
            automate.os.environ
        ):
            automate.main()
            inspect.assert_called_once()
            run.assert_not_called()
            self.assertFalse(self.output.exists())

    def test_failed_validation_stops_before_seed(self):
        with patch.object(automate, "checkout"), patch.object(
            automate, "task", side_effect=[None, None, ValueError("bad module")]
        ) as task:
            with self.assertRaisesRegex(ValueError, "bad module"):
                automate.run(self.parse(), Path("compiler"))
            self.assertEqual(
                [c.args[0] for c in task.call_args_list],
                ["stage.py", "build.py", "checks.py"],
            )
            self.assertNotIn("--dm-spawns", task.call_args_list[1].args)
            self.assertFalse((self.output / "instance").exists())

    def test_options_reach_build_and_seed(self):
        args = self.parse(
            "--academy",
            "--place",
            "--lanterns",
            "--translate",
            "--dm-spawns",
            "--jobs",
            "2",
        )
        with patch.object(automate, "checkout"), patch.object(
            automate, "task"
        ) as task, patch.object(automate, "configure"):
            automate.run(args, Path("compiler"))
        stage, build, checks, seed = [c.args for c in task.call_args_list]
        self.assertEqual(
            [c[0] for c in (stage, build, checks, seed)],
            ["stage.py", "build.py", "checks.py", "seed.py"],
        )
        self.assertEqual(build[build.index("--jobs") + 1], 2)
        for opt in ("--lanterns", "--translate", "--dm-spawns"):
            self.assertIn(opt, build)
            self.assertNotIn(opt, seed)
        for opt in ("--academy", "--place"):
            self.assertIn(opt, seed)
            self.assertNotIn(opt, build)
        self.assertEqual(seed[seed.index("--data") + 1], self.output / "instance/data")

    def test_private_configuration_uses_matching_build_and_starts_offline(self):
        (self.root / "build.json").write_text(
            json.dumps(
                dict(
                    world="demo",
                    redis_prefix="roleweaver:demo",
                    dm_spawns=False,
                    areas=1,
                    profiles=2,
                    merchants=1,
                )
            )
        )
        (self.root / "config.example.json").write_text(
            '{"provider":"test","web_port":8743}'
        )
        self.output.mkdir()
        automate.configure(self.root, self.root, self.output)
        cfg = json.loads((self.output / "config.json").read_bytes())
        self.assertEqual(cfg["world_id"], "demo")
        self.assertEqual(cfg["redis_prefix"], "roleweaver:demo")
        self.assertEqual(cfg["web_port"], 8743)
        self.assertEqual(cfg["provider"], "offline")
        self.assertFalse(cfg["allow_persistent_spawn"] or cfg["allow_dm_spawn"])
        with self.assertRaises(FileExistsError):
            automate.configure(self.root, self.root, self.output)


if __name__ == "__main__":
    unittest.main()
