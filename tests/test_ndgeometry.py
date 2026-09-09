import unittest

from maze_bench.geometry import ORIENTATIONS, Orientation, Pose, Primitive, Rotation, integrate
from maze_bench.ndgeometry import (ROTATION_TURNS, TURN_ROTATIONS, Frame, NdPose, NdPrimitive, Turn,
                                   determinant, frame_from_orientation, nd_integrate,
                                   orientation_from_frame, rotation_group, turns, unit)


class FrameTests(unittest.TestCase):
    def test_group_sizes_and_generator_orders(self):
        for dimension, size in ((2, 4), (3, 24), (4, 192)):
            group = rotation_group(dimension)
            self.assertEqual(len(set(group)), size)
            self.assertEqual(len(turns(dimension)), dimension * (dimension - 1))
            for frame in group:
                self.assertEqual(frame.compose(frame.inverse()), Frame.identity(dimension))
                self.assertEqual(frame.inverse().compose(frame), Frame.identity(dimension))
                for turn in turns(dimension):
                    result = frame
                    for _ in range(4):
                        result = result.rotate(turn)
                    self.assertEqual(result, frame)
                    self.assertEqual(frame.rotate(turn).rotate(turn.inverse()), frame)
                    self.assertNotEqual(frame.rotate(turn), frame)
            for frame in group[:12]:
                for other in group:
                    self.assertIn(frame.compose(other), group)

    def test_turn_semantics_and_names(self):
        frame = Frame.identity(4)
        turned = frame.rotate(Turn(0, 3))  # forward toward ana
        self.assertEqual(turned.axes[0], unit(4, 3))
        self.assertEqual(turned.axes[3], unit(4, 0, -1))
        self.assertEqual(turned.axes[1:3], frame.axes[1:3])
        self.assertEqual(turned.local_name(unit(4, 0)), "kata")
        self.assertEqual(turned.direction("ana"), unit(4, 0, -1))
        self.assertEqual(Turn.from_kind("turn_2_3"), Turn(2, 3))
        self.assertTrue(Turn(0, 3).involves_forward)
        self.assertFalse(Turn(1, 3).involves_forward)
        for bad in ((0, 0), (-1, 2)):
            with self.assertRaises(ValueError):
                Turn(*bad)
        with self.assertRaises(ValueError):
            Frame.identity(3).rotate(Turn(0, 3))

    def test_reflections_and_malformed_frames_are_rejected(self):
        with self.assertRaises(ValueError):
            Frame((unit(3, 0, -1), unit(3, 1), unit(3, 2)))
        with self.assertRaises(ValueError):
            Frame((unit(3, 0), unit(3, 0), unit(3, 2)))
        with self.assertRaises(ValueError):
            Frame(((1, 1, 0), unit(3, 1), unit(3, 2)))
        self.assertEqual(determinant((unit(3, 1), unit(3, 0), unit(3, 2))), -1)
        self.assertEqual(determinant((unit(3, 1), unit(3, 2), unit(3, 0))), 1)

    def test_three_dimensional_engine_is_reproduced_exactly(self):
        for orientation in ORIENTATIONS:
            frame = frame_from_orientation(orientation)
            self.assertEqual(orientation_from_frame(frame), orientation)
            self.assertEqual(frame_from_orientation(orientation.inverse()), frame.inverse())
            for rotation in Rotation:
                self.assertEqual(frame_from_orientation(orientation.rotate(rotation)),
                                 frame.rotate(ROTATION_TURNS[rotation]))
            for other in ORIENTATIONS:
                self.assertEqual(frame_from_orientation(orientation.compose(other)),
                                 frame.compose(frame_from_orientation(other)))
            for vector in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (2, -3, 5)):
                self.assertEqual(orientation.apply(vector), frame.apply(vector))
        self.assertEqual(len(rotation_group(3)), len({frame_from_orientation(o) for o in ORIENTATIONS}))
        self.assertEqual(set(TURN_ROTATIONS), set(turns(3)))

    def test_integration_matches_legacy_on_a_mixed_sequence(self):
        legacy = (Primitive(Rotation.ROLL_CW), Primitive("forward", 2), Primitive(Rotation.YAW_LEFT),
                  Primitive("forward", 1), Primitive(Rotation.PITCH_DOWN), Primitive("forward", 3),
                  Primitive(Rotation.ROLL_CCW), Primitive(Rotation.YAW_RIGHT), Primitive("forward", 1))
        modern = tuple(NdPrimitive("forward", p.units) if p.kind == "forward"
                       else NdPrimitive(ROTATION_TURNS[Rotation(p.kind)].kind) for p in legacy)
        expected = integrate(Pose(), legacy)
        result = nd_integrate(NdPose.initial(3), modern)
        self.assertEqual(result.position, expected.position)
        self.assertEqual(result.frame, frame_from_orientation(expected.orientation))
        with self.assertRaises(ValueError):
            NdPrimitive("forward", 0)
        with self.assertRaises(ValueError):
            NdPrimitive("turn_0_0")
        with self.assertRaises(ValueError):
            NdPrimitive("yaw_left")


if __name__ == "__main__":
    unittest.main()
