import unittest

from maze_bench.corridors import Corridor, OrientationMode, Twist, face, traverse
from maze_bench.geometry import (AXES, ORIENTATIONS, X, Y, Z, Orientation, Pose,
                                 Primitive, Rotation, integrate, neg)
from maze_bench.renderer import parse, render


class RotationTests(unittest.TestCase):
    def test_group_of_24(self):
        self.assertEqual(len(set(ORIENTATIONS)), 24)
        for orientation in ORIENTATIONS:
            self.assertEqual(orientation.compose(orientation.inverse()), Orientation())
            self.assertEqual(orientation.inverse().compose(orientation), Orientation())
            for other in ORIENTATIONS:
                self.assertIn(orientation.compose(other), ORIENTATIONS)
            for rotation in Rotation:
                result = orientation
                for _ in range(4):
                    result = result.rotate(rotation)
                self.assertEqual(result, orientation)
                self.assertEqual(orientation.rotate(rotation).rotate(rotation.inverse()), orientation)

    def test_conventions_independently(self):
        initial = Orientation()
        self.assertEqual(initial.right, (0, -1, 0))
        self.assertEqual(initial.rotate(Rotation.YAW_LEFT).forward, Y)
        self.assertEqual(initial.rotate(Rotation.PITCH_UP), Orientation(Z, neg(X)))
        self.assertEqual(initial.rotate(Rotation.ROLL_CW).up, (0, -1, 0))

    def test_departures(self):
        for orientation in ORIENTATIONS:
            for axis in AXES:
                after, turns = face(orientation, axis, OrientationMode.FULL_24)
                self.assertEqual(after.forward, axis)
                self.assertFalse(any(p.kind.startswith("roll") for p in turns))
                self.assertEqual(integrate(Pose(orientation=orientation), turns).orientation, after)

    def test_exact_renderer(self):
        primitives = tuple(Primitive(rotation) for rotation in Rotation) + (
            Primitive("forward", 1), Primitive("forward", 3), Primitive("forward", 12))
        self.assertEqual(parse(render(primitives)), primitives)
        self.assertEqual(parse(render(())), ())
        for invalid in ("You travel forward for approximately 3 units.",
                        "You travel forward for 1 units.", "You travel forward for 0 units."):
            with self.assertRaises(ValueError):
                parse(invalid)


class CorridorTests(unittest.TestCase):
    CASES = (
        Corridor(((0, 0, 0), (1, 0, 0), (2, 0, 0)), (Twist(0, 1),)),
        Corridor(((0, 0, 0), (1, 0, 0), (1, 0, 1), (1, 1, 1), (2, 1, 1)),
                 (Twist(0, 1), Twist(1, -1), Twist(1, 1), Twist(3, -1))),
        Corridor(((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0), (-1, 1, 0)),
                 (Twist(0, -1), Twist(2, -1))),
    )

    def assert_reversible(self, corridor, orientation):
        initial = Pose(corridor.cells[0], orientation)
        first = traverse(corridor, initial)
        back = traverse(corridor, first.pose, reverse=True)
        again = traverse(corridor, back.pose)
        self.assertEqual(back.pose.position, initial.position, "I1")
        self.assertEqual(back.pose.orientation.forward, neg(corridor.exit_direction()), "I2")
        self.assertEqual(first.pose, again.pose, "I3")
        entered = integrate(initial, first.departure).orientation
        returned = entered.rotate(Rotation.YAW_RIGHT).rotate(Rotation.YAW_RIGHT)
        self.assertEqual(back.pose.orientation, returned, "I4: return frame = entered frame * U")
        # If P and Q exclude departure turns, U Q = P^-1 U, i.e. Q = U P^-1 U.
        p = integrate(Pose(), first.passage).orientation
        q = integrate(Pose(), back.passage).orientation
        u = Orientation().rotate(Rotation.YAW_RIGHT).rotate(Rotation.YAW_RIGHT)
        self.assertEqual(q, u.compose(p.inverse()).compose(u), "I4: Q = U P^-1 U")
        self.assertEqual(integrate(initial, parse(render(first.primitives))), first.pose)
        self.assertEqual(first.pose.orientation.forward, neg(corridor.exit_direction(True)))

    def test_inverse_for_every_orientation(self):
        for corridor in self.CASES:
            for orientation in ORIENTATIONS:
                with self.subTest(cells=corridor.cells, orientation=orientation):
                    self.assert_reversible(corridor, orientation)

    def test_reverse_twist_is_before_segment_and_has_same_local_sign(self):
        corridor = self.CASES[0]
        first = traverse(corridor, Pose())
        back = traverse(corridor, first.pose, reverse=True)
        self.assertEqual(back.passage, (Primitive("forward", 1),
                                       Primitive(Rotation.ROLL_CW), Primitive("forward", 1)))

    def test_roll_changes_bend_description(self):
        corridor = Corridor(((0, 0, 0), (1, 0, 0), (1, 0, 1)))
        upright = traverse(corridor, Pose())
        rolled = traverse(corridor, Pose(orientation=Orientation().rotate(Rotation.ROLL_CW)))
        self.assertIn(Primitive(Rotation.PITCH_UP), upright.passage)
        self.assertIn(Primitive(Rotation.YAW_LEFT), rolled.passage)
        self.assertEqual(upright.pose.position, rolled.pose.position)

    def test_global_up_requires_correction_without_twists(self):
        corridor = Corridor(((0, 0, 0), (1, 0, 0), (1, 0, 1), (1, 1, 1)))
        free = traverse(corridor, Pose())
        stable = traverse(corridor, Pose(), mode=OrientationMode.GLOBAL_UP)
        self.assertEqual(free.pose.orientation.up, neg(X))
        self.assertEqual(stable.pose.orientation.up, Z)
        self.assertTrue(any(p.kind.startswith("roll") for p in stable.passage))

    def test_global_up_vertical_inheritance_including_uturn(self):
        for horizontal in (X, neg(X), Y, neg(Y)):
            for vertical in (Z, neg(Z)):
                entered, _ = face(Orientation(horizontal, Z), vertical, OrientationMode.GLOBAL_UP)
                expected = neg(horizontal) if vertical == Z else horizontal
                self.assertEqual(entered.up, expected)
                back, _ = face(entered, neg(vertical), OrientationMode.GLOBAL_UP)
                self.assertEqual(back.up, neg(expected))
                horizontal_again, _ = face(back, horizontal, OrientationMode.GLOBAL_UP)
                self.assertEqual(horizontal_again.up, Z)

    def test_global_up_has_twelve_frames_and_reports_all_corrections(self):
        frames = set()
        for horizontal in (X, neg(X), Y, neg(Y)):
            for direction in AXES:
                frame, _ = face(Orientation(horizontal, Z), direction, OrientationMode.GLOBAL_UP)
                frames.add(frame)
        self.assertEqual(len(frames), 12)
        for corridor in self.CASES:
            for frame in frames:
                first = traverse(corridor, Pose(corridor.cells[0], frame), mode=OrientationMode.GLOBAL_UP)
                without_twists = traverse(Corridor(corridor.cells), Pose(corridor.cells[0], frame),
                                          mode=OrientationMode.GLOBAL_UP)
                self.assertEqual(first, without_twists)
                pose = Pose(corridor.cells[0], frame)
                for primitive in parse(render(first.primitives)):
                    pose = integrate(pose, (primitive,))
                    if primitive.kind == "forward":
                        self.assertIn(pose.orientation, frames)
                back = traverse(corridor, first.pose, reverse=True, mode=OrientationMode.GLOBAL_UP)
                again = traverse(corridor, back.pose, mode=OrientationMode.GLOBAL_UP)
                self.assertEqual(first.pose, again.pose)

    def test_planar_rejects_vertical_and_twists(self):
        for corridor in self.CASES:
            with self.assertRaises(ValueError):
                traverse(corridor, Pose(), mode=OrientationMode.PLANAR)

    def test_bad_geometry(self):
        for cells in (((0, 0, 0),), ((0, 0, 0), (2, 0, 0)),
                      ((0, 0, 0), (1, 0, 0), (0, 0, 0))):
            with self.assertRaises(ValueError):
                Corridor(cells)


if __name__ == "__main__":
    unittest.main()
