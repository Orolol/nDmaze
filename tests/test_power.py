import unittest

from maze_bench.power import main, simulate_power


class PowerTests(unittest.TestCase):
    def test_power_grows_with_seeds_and_effect_and_is_reproducible(self):
        small = simulate_power(8, 1, .75, .20, simulations=60, bootstrap_samples=100)
        large = simulate_power(100, 2, .75, .20, simulations=60, bootstrap_samples=100)
        self.assertLess(small, .25)
        self.assertGreater(large, .9)
        self.assertEqual(small, simulate_power(8, 1, .75, .20, simulations=60, bootstrap_samples=100))
        null = simulate_power(16, 2, .75, 0, simulations=60, bootstrap_samples=100)
        self.assertLessEqual(null, .15)

    def test_rates_are_validated_and_cli_prints_a_table(self):
        with self.assertRaises(ValueError):
            simulate_power(8, 1, .5, .8)
        with self.assertRaises(ValueError):
            simulate_power(0, 1, .5, .1)
        self.assertEqual(main(["--seeds", "8", "--effects", "0.4", "--simulations", "5"]), 0)
