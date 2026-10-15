from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from maze_bench.__main__ import main as engine_main
from maze_bench.baseline import ExactMapAgent
from maze_bench.corridors import Corridor, Twist, traverse, traverse_nd
from maze_bench.environment import EnvironmentConfig, MazeEnvironment
from maze_bench.generate import main as generate_main
from maze_bench.generator import (ND_GENERATOR_VERSION, GeneratorConfig, baseline_check, generate_world,
                                  select_seeds, world_record)
from maze_bench.geometry import ORIENTATIONS, Pose
from maze_bench.llm_runner import quest_instructions, replay_quest, run_llm_episode
from maze_bench.memory import system_prompt
from maze_bench.micro import micro_world
from maze_bench.ndgeometry import (ROTATION_TURNS, Frame, NdPose, NdPrimitive, Turn,
                                   frame_from_orientation)
from maze_bench.providers import Completion
from maze_bench.renderer import nd_parse

D3 = GeneratorConfig(dimension=3)


def roll_as_plane(corridor: Corridor) -> tuple[Twist, ...]:
    """A 3D roll twist as the equivalent world-plane twist: clockwise looking
    along +e_k is the right-hand rotation sending e_a toward e_b, (k, a, b) cyclic."""
    result = []
    for twist in corridor.twists:
        step = tuple(b - a for a, b in zip(corridor.cells[twist.segment], corridor.cells[twist.segment + 1]))
        k = next(i for i, x in enumerate(step) if x)
        a, b = (k + 1) % 3, (k + 2) % 3
        sign = twist.sign * step[k] * (1 if a < b else -1)
        result.append(Twist(twist.segment, sign, (min(a, b), max(a, b))))
    return tuple(result)


def as_nd(primitives) -> tuple[NdPrimitive, ...]:
    return tuple(NdPrimitive("forward", p.units) if p.kind == "forward"
                 else NdPrimitive(ROTATION_TURNS[p.kind].kind) for p in primitives)


class CrossCheckTests(unittest.TestCase):
    def test_nd_traversal_reproduces_the_3d_engine_on_every_generated_corridor(self):
        checked = 0
        for seed in range(6):
            world = generate_world(seed, D3).world
            for edge in world.edges.values():
                twists = roll_as_plane(edge.corridor)
                for reverse in (False, True):
                    start = edge.corridor.cells[-1] if reverse else edge.corridor.cells[0]
                    for orientation in ORIENTATIONS:
                        legacy = traverse(edge.corridor, Pose(start, orientation), reverse=reverse)
                        nd = traverse_nd(edge.corridor.cells, twists,
                                         NdPose(start, frame_from_orientation(orientation)), reverse=reverse)
                        self.assertEqual(nd.pose.position, legacy.pose.position)
                        self.assertEqual(nd.pose.frame, frame_from_orientation(legacy.pose.orientation))
                        self.assertEqual(nd.primitives, as_nd(legacy.primitives))
                        checked += 1
        self.assertGreater(checked, 3000)


class FourDimensionalWorldTests(unittest.TestCase):
    def test_generator_is_deterministic_four_dimensional_and_recorded(self):
        first, second = generate_world(7), generate_world(7)
        self.assertEqual(first.record, second.record)
        self.assertEqual(first.record["generator_version"], ND_GENERATOR_VERSION)
        self.assertEqual(first.world.name, f"{ND_GENERATOR_VERSION}-s7")
        self.assertEqual(first.world.dimension, 4)
        self.assertNotEqual(first.geometry_hash, generate_world(7, D3).geometry_hash)
        planes = [twist["plane"] for edge in first.record["edges"] for twist in edge["twists"]]
        self.assertTrue(planes)
        used_ana = 0
        for seed in range(20):
            world = generate_world(seed).world
            used_ana += any(cell[3] for edge in world.edges.values() for cell in edge.corridor.cells)
            for edge in world.edges.values():
                for twist in edge.corridor.twists:
                    step = [b - a for a, b in zip(edge.corridor.cells[twist.segment],
                                                  edge.corridor.cells[twist.segment + 1])]
                    self.assertFalse(any(step[axis] for axis in twist.plane))
        self.assertEqual(used_ana, 20)

    def test_validation_rejects_mixed_or_unplanned_four_dimensional_twists(self):
        cells = ((0, 0, 0, 0), (1, 0, 0, 0), (1, 1, 0, 0))
        Corridor(cells, (Twist(0, 1, (1, 3)),))
        for twists in ((Twist(0, 1),), (Twist(0, 1, (0, 2)),), (Twist(1, 1, (1, 2)),)):
            with self.assertRaises(ValueError):
                Corridor(cells, twists)
        with self.assertRaises(ValueError):
            Corridor(((0, 0, 0), (1, 0, 0)), (Twist(0, 1, (1, 2)),))
        with self.assertRaises(ValueError):
            Corridor(((0, 0, 0, 0), (1, 0, 0)))

    def test_twists_never_move_forward_and_reverse_undoes_them(self):
        cells = ((0, 0, 0, 0), (1, 0, 0, 0), (2, 0, 0, 0))
        twists = (Twist(0, 1, (1, 3)), Twist(1, -1, (2, 3)), Twist(1, 1, (1, 2)))
        corridor = Corridor(cells, twists)
        start = NdPose(cells[0], Frame.identity(4))
        there = traverse(corridor, start, mode="full-192")
        for primitive in there.passage:
            self.assertTrue(primitive.kind == "forward" or not primitive.turn.involves_forward)
        self.assertEqual(there.pose.frame.axes[0], (1, 0, 0, 0))
        # Turning around and walking back undoes the world-fixed twists.
        back = traverse(corridor, there.pose, reverse=True, mode="full-192")
        turned = Frame.identity(4).rotate(Turn(1, 0)).rotate(Turn(1, 0))
        self.assertEqual(back.pose.position, cells[0])
        self.assertEqual(back.pose.frame, turned)
        with self.assertRaises(ValueError):
            traverse(corridor, start, mode="full-24")

    def test_environment_baseline_and_modes(self):
        world = generate_world(5).world
        environment = MazeEnvironment(world, EnvironmentConfig("full-192"))
        names = set()
        agent = ExactMapAgent(4)
        observation = environment.observe()
        while not observation["done"]:
            names.update(exit_["direction"] for exit_ in observation["observation"]["exits"])
            if observation["traversal"]:
                nd_parse(observation["traversal"])
            observation = environment.step(agent.act(observation))
        self.assertEqual(environment.outcome, "success")
        self.assertTrue(names & {"ana", "kata"})
        self.assertEqual(environment.report()["renderer_version"], "exact-en-nd-v1")
        for mode in ("full-24", "global-up", "planar"):
            with self.assertRaises(ValueError):
                MazeEnvironment(world, EnvironmentConfig(mode))
        with self.assertRaises(ValueError):
            MazeEnvironment(micro_world(), EnvironmentConfig("full-192"))
        self.assertEqual(baseline_check(world)["outcome"], "success")

    def test_prompt_is_four_dimensional_and_three_dimensional_prompt_is_unchanged(self):
        prompt = system_prompt(EnvironmentConfig("full-192"))
        self.assertIn("ana", prompt)
        self.assertIn("Full-192", prompt)
        self.assertNotIn("yaw", prompt)
        self.assertIn("yaw", system_prompt(EnvironmentConfig()))
        topology = system_prompt(EnvironmentConfig("full-192", "topology-only"))
        self.assertIn("none of these rotations is reported", topology)
        self.assertNotIn("every such rotation is\nreported", topology)
        self.assertIn("every such rotation is\nreported", prompt)
        environment = MazeEnvironment(generate_world(5).world, EnvironmentConfig("full-192", "topology-only"))
        first_exit = environment.observe()["observation"]["exits"][0]["id"]
        self.assertIsNone(environment.step({"action": "move", "exit": first_exit})["traversal"])

    def test_selection_and_clis_default_to_four_dimensions(self):
        selection = select_seeds(100, 2, max_scan=8)
        self.assertTrue(selection["complete"])
        self.assertEqual(set(selection["accepted"][0]["baseline"]), {"full-192"})
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(generate_main(["show", "--seed", "5"]), 0)
        self.assertEqual(json.loads(output.getvalue())["generator_version"], ND_GENERATOR_VERSION)
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(engine_main(["baseline", "--seed", "5"]), 0)
        report = json.loads(output.getvalue())["report"]
        self.assertEqual((report["orientation"], report["outcome"]), ("full-192", "success"))
        with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
            engine_main(["baseline", "--seed", "5", "--orientation", "full-24"])
        with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
            engine_main(["baseline", "--orientation", "full-192"])


class LandmarkModeTests(unittest.TestCase):
    def test_sparse_and_start_only_mask_landmarks_on_identical_worlds(self):
        from maze_bench.generator import BARE_LANDMARK
        full = generate_world(4000)
        self.assertEqual(full.world.name, f"{ND_GENERATOR_VERSION}-s4000")
        for mode, kept in (("sparse", 3), ("start-only", 1)):
            for dimension in (3, 4):
                masked = generate_world(4000, GeneratorConfig(dimension=dimension, landmarks=mode))
                reference = generate_world(4000, GeneratorConfig(dimension=dimension))
                rooms = masked.world.rooms
                self.assertEqual(masked.geometry_hash, reference.geometry_hash)
                self.assertEqual(rooms["R0"].landmark, reference.world.rooms["R0"].landmark)
                self.assertEqual(sum(room.landmark != BARE_LANDMARK for room in rooms.values()), kept)
                for room_id, room in rooms.items():
                    original = reference.world.rooms[room_id]
                    self.assertIn(room.landmark, (original.landmark, BARE_LANDMARK))
                    self.assertEqual((room.chest, room.first_key), (original.chest, original.first_key))
                self.assertTrue(masked.world.name.endswith(mode))
                self.assertEqual(baseline_check(masked.world)["outcome"], "success")
        with self.assertRaises(ValueError):
            GeneratorConfig(landmarks="few")

    def test_none_mode_hides_every_landmark_and_opened_chests(self):
        from maze_bench.generator import BARE_LANDMARK
        generated = generate_world(4000, GeneratorConfig(landmarks="none"))
        world = generated.world
        self.assertTrue(all(room.landmark == BARE_LANDMARK for room in world.rooms.values()))
        self.assertEqual(generated.geometry_hash, generate_world(4000).geometry_hash)
        self.assertIs(generated.record["opened_chests_visible"], False)
        self.assertNotIn("opened_chests_visible", generate_world(4000).record)
        environment = MazeEnvironment(world, EnvironmentConfig("full-192"))
        agent, seen_open = ExactMapAgent(4), False
        observation = environment.observe()
        while not observation["done"]:
            seen_open |= any(o["state"] == "open" for o in observation["observation"]["objects"])
            observation = environment.step(agent.act(observation))
        self.assertEqual(environment.outcome, "success")
        self.assertFalse(seen_open)


class QualitativeOdometryTests(unittest.TestCase):
    def test_distances_are_announced_categories_and_rotations_stay_exact(self):
        from maze_bench.renderer import distance_text
        self.assertEqual([distance_text(n, True) for n in (1, 2, 3, 4, 5, 9)],
                         ["You travel forward a short distance."] * 2 + ["You travel forward some distance."] * 2
                         + ["You travel forward a long distance."] * 2)
        self.assertEqual(distance_text(3), "You travel forward for 3 units.")
        world = generate_world(7100, GeneratorConfig.for_size("M", landmarks="none")).world
        exact = MazeEnvironment(world, EnvironmentConfig("full-192", "exact"))
        fuzzy = MazeEnvironment(world, EnvironmentConfig("full-192", "qualitative"))
        for step in range(6):
            action = {"action": "move", "exit": 1}
            a, b = exact.step(action)["traversal"], fuzzy.step(action)["traversal"]
            rotations = lambda text: [line for line in text.split("\n") if "rotate" in line]
            self.assertEqual(rotations(a), rotations(b))
            self.assertFalse(any(ch.isdigit() for ch in b))
        self.assertEqual(fuzzy.report()["renderer_version"], "qualitative-en-nd-v1")
        prompt = system_prompt(EnvironmentConfig("full-192", "qualitative"))
        self.assertIn("a short distance is 1 or 2 units", prompt)
        self.assertNotIn("exact integral distance", prompt)
        self.assertIn("a long distance is 5 units", system_prompt(EnvironmentConfig("full-24", "qualitative")))


class StretchedLayoutTests(unittest.TestCase):
    def test_stretched_layout_keeps_rooms_and_lengthens_straight_runs(self):
        from collections import Counter
        compact = generate_world(7100, GeneratorConfig.for_size("M"))
        self.assertEqual(compact.record["world_hash"],
                         generate_world(7100, GeneratorConfig.for_size("M", "compact")).record["world_hash"])
        stretched = generate_world(7100, GeneratorConfig.for_size("M", "stretched", landmarks="none"))
        world = stretched.world
        self.assertEqual(world.name, "maze-gen-nd-v1-s7100-M-stretched-none")
        self.assertEqual(len(world.rooms), len(compact.world.rooms))
        self.assertGreater(world.corridor_stats()["mean"], 2 * compact.world.corridor_stats()["mean"])
        runs = Counter()
        for edge in world.edges.values():
            passage = traverse(edge.corridor, NdPose(edge.corridor.cells[0], Frame.identity(4)), mode="full-192").passage
            runs.update(min(p.units, 5) for p in passage if p.kind == "forward")
        self.assertTrue(runs[1] + runs[2] and runs[3] + runs[4] and runs[5])
        self.assertEqual(baseline_check(world, step_budget=200)["outcome"], "success")
        with self.assertRaises(ValueError):
            GeneratorConfig(layout="stretched")
        with self.assertRaises(ValueError):
            GeneratorConfig.for_size("M", "winding")


class QuestVariantTests(unittest.TestCase):
    def config(self, **kwargs):
        return GeneratorConfig.for_size("M", "stretched", landmarks="none", **kwargs)

    def test_defaults_unchanged_and_variants_recorded(self):
        chain = generate_world(7100, self.config())
        self.assertNotIn("chest_labels_visible", chain.record)
        self.assertTrue(all("key" not in room for room in chain.record["rooms"]))
        hard = generate_world(7100, self.config(quest="scattered", chest_labels="unlabeled"))
        self.assertEqual(hard.geometry_hash, chain.geometry_hash)
        self.assertTrue(hard.world.name.endswith("-none-scattered-unlabeled"))
        self.assertIs(hard.record["chest_labels_visible"], False)
        world = hard.world
        self.assertEqual(world.quest_mode, "scattered")
        self.assertEqual(sorted(world.key_rooms), list(range(1, world.chest_count + 1)))
        for number in world.key_rooms:
            self.assertNotEqual(world.key_rooms[number], world.chest_rooms[number])
            self.assertGreaterEqual(world.distance(world.key_rooms[number], world.chest_rooms[number]), 2)
        with self.assertRaises(ValueError):
            GeneratorConfig(quest="random")
        with self.assertRaises(ValueError):
            GeneratorConfig(chest_labels="hidden")

    def test_unlabeled_chests_scattered_keys_any_order_and_honest_errors(self):
        world = generate_world(7100, self.config(quest="scattered", chest_labels="unlabeled")).world
        environment = MazeEnvironment(world, EnvironmentConfig("full-192", "exact", step_budget=400))
        agent, labels, errors, opened = ExactMapAgent(4), set(), set(), []
        observation = environment.observe()
        while not observation["done"]:
            labels.update(o["label"] for o in observation["observation"]["objects"])
            errors.update(e for e in observation["observation"]["events"] if e.startswith("Invalid"))
            opened += [e for e in observation["observation"]["events"] if e.startswith("You open")]
            observation = environment.step(agent.act(observation))
        self.assertEqual(environment.outcome, "success")
        self.assertEqual(labels, {"Chest"})
        self.assertLessEqual(errors, {"Invalid action: you do not hold the matching key."})
        self.assertEqual(len(environment.opened_chests), world.chest_count)
        prompt = quest_instructions(EnvironmentConfig("full-192", "topology-only"), True, "v3", world)
        self.assertIn("Keys\nlie in chambers", prompt)
        self.assertIn("Chests are shown without their number", prompt)
        self.assertNotIn("Each opened chest contains", prompt)
        plain = generate_world(7100, self.config()).world
        self.assertEqual(quest_instructions(EnvironmentConfig("full-192"), True, "v3", plain),
                         quest_instructions(EnvironmentConfig("full-192"), True, "v3"))

    def test_variant_episode_replays(self):
        world = generate_world(7101, self.config(quest="scattered", chest_labels="unlabeled")).world
        environment = MazeEnvironment(world, EnvironmentConfig("full-192", step_budget=400))
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "variant"
            report = run_llm_episode(environment, ScriptedAgent(4), directory, prompt_version="v3")
            self.assertEqual(report["environment"]["outcome"], "success")
            self.assertEqual(replay_quest(directory)[4]["environment"], report["environment"])


class ResumeTests(unittest.TestCase):
    def test_interrupted_episode_resumes_in_a_new_directory_and_replays(self):
        from maze_bench.llm_runner import resume_episode
        from maze_bench.providers import BackendError

        class Policy(ScriptedAgent):
            """Stateless: move through the first exit, open whatever is there."""
            def __init__(self, fail_after=None):
                self.calls, self.fail_after = 0, fail_after

            def complete(self, system, user, schema):
                self.calls += 1
                if self.fail_after is not None and self.calls > self.fail_after:
                    raise BackendError("simulated provider outage")
                observation = json.loads(user)["current_observation"]
                objects = observation["observation"]["objects"]
                action = {"action": "open", "object": 1} if objects and objects[0]["state"] == "closed" \
                    else {"action": "move", "exit": 1}
                field = next(name for name in schema["properties"] if name != "action")
                return Completion(json.dumps({"action": action, field: "notes"}), "scripted", cost_usd=.001)

        world = generate_world(5).world
        with tempfile.TemporaryDirectory() as temporary:
            first, second = Path(temporary) / "first", Path(temporary) / "second"
            with self.assertRaises(BackendError):
                run_llm_episode(MazeEnvironment(world, EnvironmentConfig("full-192", step_budget=30)),
                                Policy(fail_after=12), first, prompt_version="v3")
            self.assertTrue((first / "abort.json").exists())
            report = resume_episode(first, Policy(), second)
            self.assertEqual(report["environment"]["steps"], 30)
            self.assertEqual(report["calls"], 18)
            replayed = replay_quest(second)[4]
            self.assertEqual(replayed["environment"], report["environment"])
            manifest = json.loads((second / "manifest.json").read_text())
            self.assertEqual((manifest["continuation"]["kind"], manifest["continuation"]["prefix_steps"]),
                             ("resume", 12))
            with self.assertRaises(ValueError):
                resume_episode(second, Policy(), Path(temporary) / "third")  # already finished

            class Other(Policy):
                def metadata(self):
                    return {"is_language_model": False, "backend": "other"}
            with self.assertRaises(ValueError):
                resume_episode(first, Other(), Path(temporary) / "fourth")


class PromptV4Tests(unittest.TestCase):
    def test_incremental_notes_semantics_and_validation(self):
        from maze_bench.llm_runner import apply_notes_update
        notes = apply_notes_update("", {"set": [{"key": "home", "text": "5 exits"}, {"key": "map", "text": "S-A"}],
                                        "delete": []})
        notes = apply_notes_update(notes, {"set": [{"key": "map", "text": "S-A-B"}], "delete": ["home", "absent"]})
        self.assertEqual(json.loads(notes), {"map": "S-A-B"})
        for bad in ({"set": []}, {"set": [{"key": "", "text": "x"}], "delete": []},
                    {"set": [{"key": "k"}], "delete": []}, {"set": [], "delete": [1]}, "text"):
            with self.assertRaises(ValueError):
                apply_notes_update(notes, bad)

    def test_schema_is_strict_and_context_is_compact(self):
        from maze_bench.llm_runner import action_schema, visible_context
        from maze_bench.memory import BoundedMemory
        schema = action_schema("v4")
        def strict(node):
            if isinstance(node, dict):
                if node.get("type") == "object":
                    self.assertIs(node["additionalProperties"], False)
                    self.assertEqual(sorted(node["required"]), sorted(node["properties"]))
                for value in node.values():
                    strict(value)
            elif isinstance(node, list):
                for value in node:
                    strict(value)
        strict(schema)
        world = generate_world(5).world
        environment = MazeEnvironment(world, EnvironmentConfig("full-192", "topology-only", step_budget=50))
        memory = BoundedMemory("", last_k=4, max_chars=4000)
        observation = environment.observe()
        for _ in range(5):
            action = {"action": "move", "exit": 1}
            observation = environment.step(action)
            memory.record(action, observation)
        compact = visible_context(memory, observation, None, "notes_update")
        self.assertEqual(set(compact), {"step", "inventory", "observation", "recent", "notes", "notes_limit_chars"})
        self.assertEqual(len(compact["recent"]), 4)
        text = json.dumps(compact, ensure_ascii=False, separators=(",", ":"))
        for absent in ('"done"', '"outcome"', '"current_observation"'):
            self.assertNotIn(absent, text)
        self.assertEqual(compact["observation"]["exits"]["1"], observation["observation"]["exits"][0]["direction"])
        legacy = json.dumps(visible_context(memory, observation, None, "navigation_notes"), ensure_ascii=False)
        # Topology-Only (the benchmark condition), no notes yet: about half the size.
        self.assertLess(len(text), 0.6 * len(legacy))

    def test_v4_episode_runs_and_replays(self):
        world = generate_world(5).world
        environment = MazeEnvironment(world, EnvironmentConfig("full-192", step_budget=200))
        agent = ScriptedAgent(4)
        agent.environment = environment
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "v4"
            report = run_llm_episode(environment, agent, directory, prompt_version="v4", purpose_statement=True)
            self.assertEqual(report["environment"]["outcome"], "success")
            first = json.loads((directory / "trials.jsonl").read_text().splitlines()[1])
            self.assertEqual(first["request"]["user"]["notes"], {"k": "notes"})
            self.assertEqual(replay_quest(directory)[4]["environment"], report["environment"])


class SizePresetTests(unittest.TestCase):
    def test_xs_is_the_default_and_larger_sizes_scale_and_solve(self):
        from maze_bench.generator import SIZES
        self.assertEqual(generate_world(4000, GeneratorConfig.for_size("XS")).record["world_hash"],
                         generate_world(4000).record["world_hash"])
        self.assertEqual((SIZES["XS"].step_budget, SIZES["XS"].scratchpad_chars), (80, 4000))
        previous = 0
        for size in ("S", "M", "L", "XL"):
            preset = SIZES[size]
            world = generate_world(11, GeneratorConfig.for_size(size)).world
            self.assertEqual((len(world.rooms), world.chest_count), (preset.rooms, preset.chests))
            self.assertTrue(world.name.endswith(f"-{size}"))
            check = baseline_check(world, step_budget=preset.step_budget)
            self.assertEqual(check["outcome"], "success")
            self.assertGreater(preset.step_budget, previous)
            previous = preset.step_budget
        with self.assertRaises(ValueError):
            GeneratorConfig(rooms=12, size="S")
        with self.assertRaises(ValueError):
            GeneratorConfig.for_size("XXL")


class ScriptedAgent:
    """Replays the exact-map baseline through the quest runner, as a stand-in model.
    With the compact v4 context it reads the full observation from the
    environment it is attached to (test harness only)."""

    def metadata(self):
        return {"is_language_model": False, "backend": "scripted"}

    def __init__(self, dimension):
        self.agent = ExactMapAgent(dimension)
        self.environment = None

    def complete(self, system, user, schema):
        context = json.loads(user)
        observation = context["current_observation"] if "current_observation" in context else self.environment.observe()
        field = next(name for name in schema["properties"] if name != "action")
        notes = {"set": [{"key": "k", "text": "notes"}], "delete": []} if field == "notes_update" else "notes"
        return Completion(json.dumps({"action": self.agent.act(observation), field: notes}),
                          "scripted", cost_usd=.001)


class FourDimensionalQuestRunnerTests(unittest.TestCase):
    def test_quest_runs_and_replays_in_four_dimensions(self):
        world = generate_world(5).world
        environment = MazeEnvironment(world, EnvironmentConfig("full-192", step_budget=200))
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "episode"
            report = run_llm_episode(environment, ScriptedAgent(4), directory)
            self.assertEqual(report["environment"]["outcome"], "success")
            manifest = json.loads((directory / "manifest.json").read_text())
            self.assertEqual(manifest["prompt"], quest_instructions(EnvironmentConfig("full-192", step_budget=200)))
            self.assertTrue(any("plane" in twist for edge in manifest["world"]["edges"] for twist in edge["twists"]))
            replayed = replay_quest(directory)[4]
            self.assertEqual(replayed["environment"], report["environment"])
        for version in ("v1", "v2", "v3"):
            config = EnvironmentConfig("full-192", step_budget=200)
            prompt = quest_instructions(config, prompt_version=version)
            self.assertEqual("Intermediate reasoning" in prompt, version == "v1")
            self.assertEqual("scratchpad" in prompt.lower(), version != "v3")
            self.assertEqual("reasoning" in prompt.lower(), version == "v1")
            if version == "v3":
                self.assertIn("brief summary of navigation facts", prompt)
                purpose = quest_instructions(config, True, version)
                self.assertNotIn("scratchpad", purpose.lower())
                self.assertIn("navigation_notes", json.dumps(__import__("maze_bench.llm_runner", fromlist=["x"]).action_schema(version)))
            environment = MazeEnvironment(generate_world(5).world, config)
            with tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary) / version
                report = run_llm_episode(environment, ScriptedAgent(4), directory, prompt_version=version,
                                         purpose_statement=version != "v1")
                manifest = json.loads((directory / "manifest.json").read_text())
                self.assertEqual(manifest.get("prompt_version", "v1"), version)
                self.assertEqual(manifest.get("purpose_statement", False), version != "v1")
                first = json.loads((directory / "trials.jsonl").read_text().splitlines()[0])
                self.assertEqual("navigation_notes" in first["request"]["user"], version == "v3")
                self.assertEqual("scratchpad" in first["request"]["user"], version != "v3")
                self.assertEqual(replay_quest(directory)[4]["environment"], report["environment"])
        with self.assertRaises(ValueError):
            quest_instructions(EnvironmentConfig(), prompt_version="v9")
        hidden = generate_world(5, GeneratorConfig(landmarks="none")).world
        environment = MazeEnvironment(hidden, EnvironmentConfig("full-192", step_budget=200))
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "hidden"
            report = run_llm_episode(environment, ScriptedAgent(4), directory)
            self.assertEqual(replay_quest(directory)[4]["environment"], report["environment"])
        self.assertEqual(world_record(world), world_record(generate_world(5).world))


if __name__ == "__main__":
    unittest.main()
