"""Offline checks. Run with the same Add-on source used for the build."""

import argparse
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import build
import seed
import stage

HERE = Path(__file__).resolve().parent


class IntegrationTests(unittest.TestCase):
    def test_scratch_header_overlay(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            src = repo / "src/nss"
            src.mkdir(parents=True)
            (repo / "nwn-base-scripts").mkdir()
            (repo / "nasher.cfg").write_text("demo")
            (src / "nwnx_core.nss").write_text("stock")
            inc = base / "headers"
            inc.mkdir()
            (inc / "nwnx_core.nss").write_text("new")
            (inc / "nwscript.nss").touch()
            (inc / "unrelated.nss").touch()
            out = base / "scratch"
            stage.stage(repo, inc, out)
            self.assertEqual((src / "nwnx_core.nss").read_text(), "stock")
            self.assertEqual((out / "src/nss/nwnx_core.nss").read_text(), "new")
            self.assertFalse((out / "src/nss/unrelated.nss").exists())
            with self.assertRaises(FileExistsError):
                stage.stage(repo, inc, out)

    def test_bridge_changes_are_optional_and_confined(self):
        for crew, legacy in [(False, False), (True, False), (True, True)]:
            with self.subTest(
                crew=crew, legacy=legacy
            ), tempfile.TemporaryDirectory() as tmp:
                scratch = Path(tmp) / "bridge"
                shutil.copytree(ADDON / "bridge", scratch)
                tick = (scratch / "rw_tick.nss").read_bytes()
                build.patch_bridge(scratch, crew, legacy)
                self.assertEqual(
                    (scratch / "rw_init.nss").read_text().count("rw_party_use_"), 3
                )
                self.assertEqual((scratch / "wl_arrival.nss").exists(), crew)
                self.assertEqual(
                    (scratch / "rw_tick.nss")
                    .read_text()
                    .count('ExecuteScript("wl_arrival"'),
                    2 if crew else 0,
                )
                self.assertEqual(
                    "WLRestoreHome" in (scratch / "rw_tick.nss").read_text(), legacy
                )
                if not crew:
                    self.assertEqual((scratch / "rw_tick.nss").read_bytes(), tick)
                with self.assertRaises(ValueError):
                    build.patch_bridge(scratch, crew, legacy)

    def test_profiles_and_actions(self):
        from roleweaver import actions
        from roleweaver.store import Store, placement_home

        crew, academy = seed.residents(True, True)
        self.assertEqual(len(crew["profiles"]), 6)
        self.assertEqual(len(academy["profiles"]), 2)
        for group in (crew, academy):
            ids = {p["id"] for p in group["profiles"]}
            self.assertSetEqual(ids, set(group["locations"]))
            self.assertTrue(group["policies"].keys() <= ids)
            for row in group["profiles"]:
                npc = Store.validate_profile(row)
                self.assertEqual(npc["mode"], "auto")
                self.assertEqual(
                    placement_home(group["locations"][npc["id"]])["area"], "acad_lobby"
                )
                if group is crew:
                    self.assertTrue(npc["recruitable"])
                    self.assertEqual(int(npc["level"]), 3)
            for policy in group["policies"].values():
                actions.policy(policy, {})
        self.assertFalse(seed.residents(False, False))
        actions.settings(
            dict(
                destinations={}, npcs={}, village_areas=seed.load(HERE / "village.json")
            )
        )

    def test_output(self):
        if not OUTPUT:
            self.skipTest(
                "Use --build to inspect an actual module and seed a disposable instance"
            )
        from roleweaver.module_reader.analysis_formats import Archive

        summary = seed.load(OUTPUT / "build.json")
        folder = OUTPUT / "conversion"
        module = OUTPUT / "TFN-RoleWeaver.mod"
        self.assertEqual(build.sha(module), summary["module_sha256"])
        if summary["historical_dialogues"]:
            for k, v in seed.load(HERE / "reference.json").items():
                self.assertEqual(summary[k], v)
        base = Archive(folder / "conversion/original.mod")
        final = Archive(module)
        self.assertTrue(base.index.keys() <= final.index.keys())
        self.assertEqual(len(final.index), summary["resources"])
        for name, kind in base.index:
            if kind in (2009, 2010, 2025, 2051, 2056):
                self.assertEqual(base.get(name, kind), final.get(name, kind), name)
        for n in (
            "rw_tfn_chat",
            "rw_tfn_load",
            "rw_tfn_shop",
            "rw_tfn_story",
            "rw_party_death",
            "rw_orders",
            "rw_tick",
        ):
            self.assertTrue(final.get(n, 2010).startswith(b"NCS V1.0"))
        for n in ("wl_verse", "wl_arrival"):
            self.assertEqual((n, 2010) in final.index, summary["lanterns"])
        review = seed.load(folder / "review.json")
        self.assertEqual(build.sha(folder / "review.json"), summary["review_sha256"])
        self.assertTrue(
            all(
                r["mode"] in ("both", "inherit") for r in review["npcs"] if r["enabled"]
            )
        )
        with tempfile.TemporaryDirectory() as d:
            info = seed.seed(Path(d), folder, summary, True, summary["dm_spawns"])
            self.assertEqual(info["imported"], summary["profiles"])
            self.assertEqual(
                info["placements"], info["additional"] if summary["dm_spawns"] else 0
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--addon", required=True, type=Path)
    parser.add_argument("--build", type=Path)
    params = parser.parse_args()
    ADDON = params.addon.resolve()
    OUTPUT = params.build
    sys.path.insert(0, str(ADDON))
    unittest.main(argv=[sys.argv[0]], verbosity=2)
