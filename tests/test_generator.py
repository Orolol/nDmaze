from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from maze_bench.__main__ import main as engine_main
from maze_bench.corridors import OrientationMode
from maze_bench.generate import main
from maze_bench.generator import (GENERATOR_VERSION, GeneratorConfig, baseline_check,
                                  generate_world, select_seeds, world_record)
from maze_bench.micro import micro_world

D3 = GeneratorConfig(dimension=3)


class GeneratorTests(unittest.TestCase):
    def test_deterministic_and_recorded(self):
        first, second = generate_world(7, D3), generate_world(7, D3)
        self.assertEqual(first.record, second.record)
        self.assertEqual(world_record(first.world), world_record(second.world))
        self.assertEqual(first.record["generator_version"], GENERATOR_VERSION)
        self.assertNotEqual(first.geometry_hash, generate_world(8, D3).geometry_hash)
        self.assertEqual(first.world.name, f"{GENERATOR_VERSION}-s7")

    def test_many_seeds_satisfy_engine_validation_and_spec_bounds(self):
        config = D3
        three_dimensional = 0
        for seed in range(40):
            with self.subTest(seed=seed):
                generated = generate_world(seed, config)  # World() already validates the graph.
                world = generated.world
                stats = world.corridor_stats()
                self.assertEqual(len(world.rooms), config.rooms)
                self.assertEqual(len(world.edges), config.rooms - 1 + config.loops)
                self.assertLessEqual(stats["mean"], config.max_mean_length)
                self.assertLessEqual(stats["max"], config.max_corridor_length)
                self.assertEqual(len({room.landmark for room in world.rooms.values()}), config.rooms)
                self.assertEqual(world.chest_count, config.chests)
                self.assertTrue(all(abs(n) <= config.extent for room in world.rooms.values() for n in room.position))
                key_room = next(room for room in world.rooms.values() if room.first_key)
                self.assertNotEqual(key_room.id, world.start)
                self.assertIsNone(key_room.chest)
                self.assertIsNone(world.rooms[world.start].chest)
                three_dimensional += any(cell[2] for edge in world.edges.values() for cell in edge.corridor.cells)
        self.assertGreater(three_dimensional, 30)

    def test_options_and_explicit_failure(self):
        tree = generate_world(3, GeneratorConfig(loops=0, twist_probability=0, dimension=3)).world
        self.assertEqual(len(tree.edges), 9)
        self.assertFalse(any(edge.corridor.twists for edge in tree.edges.values()))
        with self.assertRaises(ValueError):
            GeneratorConfig(chests=9)
        with self.assertRaises(ValueError):
            generate_world(-1)
        with self.assertRaisesRegex(ValueError, "failed all 2 attempts"):
            generate_world(0, GeneratorConfig(rooms=30, extent=1, max_attempts=2, dimension=3))

    def test_baseline_solves_generated_worlds_identically_under_both_orientations(self):
        for seed in (0, 1, 2):
            checks = {mode: baseline_check(generate_world(seed, D3).world, mode)
                      for mode in (OrientationMode.FULL_24, OrientationMode.GLOBAL_UP)}
            self.assertEqual({check["outcome"] for check in checks.values()}, {"success"})
            self.assertEqual(checks[OrientationMode.FULL_24]["moves"], checks[OrientationMode.GLOBAL_UP]["moves"])
        self.assertGreaterEqual(baseline_check(micro_world())["recall_events"], 1)

    def test_selection_is_auditable_and_uses_no_model_score(self):
        selection = select_seeds(100, 3, D3, max_scan=12)
        self.assertTrue(selection["complete"])
        self.assertEqual(len(selection["accepted"]), 3)
        self.assertEqual(selection["scanned"], len(selection["accepted"]) + len(selection["rejected"]))
        self.assertEqual(selection, select_seeds(100, 3, D3, max_scan=12))
        for entry in selection["accepted"]:
            self.assertGreaterEqual(entry["baseline"]["full-24"]["recall_events"], 1)
        impossible = select_seeds(100, 2, D3, min_recall_events=99, max_scan=3)
        self.assertFalse(impossible["complete"])
        self.assertEqual({entry["reason"] for entry in impossible["rejected"]}, {"too_few_recall_events"})

    def test_cli_show_select_and_engine_seed_option(self):
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["show", "--seed", "5", "--dimension", "3"]), 0)
        shown = json.loads(output.getvalue())
        self.assertEqual(shown["seed"], 5)
        self.assertEqual(shown["baseline"]["global-up"]["outcome"], "success")
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "seeds.json"
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                self.assertEqual(main(["select", "--seed-start", "200", "--count", "2", "--dimension", "3", "--output", str(path)]), 0)
                self.assertEqual(main(["select", "--seed-start", "200", "--count", "2", "--dimension", "3", "--output", str(path)]), 2)
            self.assertEqual(json.loads(path.read_text())["requested"], 2)
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(engine_main(["baseline", "--seed", "5", "--dimension", "3", "--orientation", "global-up"]), 0)
        self.assertEqual(json.loads(output.getvalue())["report"]["scenario"], f"{GENERATOR_VERSION}-s5")
        with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
            engine_main(["demo", "--seed", "5"])


if __name__ == "__main__":
    unittest.main()
