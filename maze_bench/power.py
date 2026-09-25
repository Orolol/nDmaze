"""Simulated power of the preregistered decision rule (CI95 lower > 0 and p <= .05).

Usage: python -m maze_bench.power [--seeds 12,16,100] [--repeats 2] [--effects 0.1,0.2,0.3]

Each seed contributes the mean of `repeats` Bernoulli outcomes per arm; seeds
are independent, arms are independent within a seed. At fixed marginal variances,
positive between-arm covariance reduces the variance of the paired difference.
Within-arm correlation between repeats is a separate source of uncertainty.
These simulations are conditional scenarios, not a bound on actual power.
"""

import argparse
import random

from .analysis import paired_statistics


def simulate_power(n_seeds: int, repeats: int, reference_rate: float, effect: float, *,
                   simulations: int = 400, bootstrap_samples: int = 300, seed: int = 1) -> float:
    """Fraction of simulated experiments where the decision rule fires."""
    if type(n_seeds) is not int or n_seeds < 1 or type(repeats) is not int or repeats < 1:
        raise ValueError("Seeds and repeats must be positive integers")
    if not 0 <= reference_rate <= 1 or not 0 <= reference_rate - effect <= 1:
        raise ValueError("Rates must stay within [0,1]")
    rng = random.Random(seed)
    treatment_rate = reference_rate - effect
    hits = 0
    for index in range(simulations):
        differences = []
        for _ in range(n_seeds):
            reference = sum(rng.random() < reference_rate for _ in range(repeats)) / repeats
            treatment = sum(rng.random() < treatment_rate for _ in range(repeats)) / repeats
            differences.append(reference - treatment)
        statistics = paired_statistics(differences, samples=bootstrap_samples, seed=index)
        hits += statistics["ci95"][0] > 0 and statistics["p_one_sided"] <= .05
    return hits / simulations


def csv_values(kind):
    def convert(value: str):
        try:
            return tuple(kind(item) for item in value.split(","))
        except ValueError:
            raise argparse.ArgumentTypeError(f"Expected comma-separated {kind.__name__}s") from None
    return convert


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=csv_values(int), default=(8, 12, 16, 50, 100))
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--reference-rate", type=float, default=.65)
    parser.add_argument("--effects", type=csv_values(float), default=(.10, .15, .20, .30))
    parser.add_argument("--simulations", type=int, default=400)
    args = parser.parse_args(argv)
    print(f"Reference rate {args.reference_rate:.2f}, {args.repeats} repeat(s) per seed and arm, "
          f"{args.simulations} simulations per cell. Rule: CI95 lower > 0 and one-sided p <= .05.")
    print("| Seeds | " + " | ".join(f"effect {effect:.2f}" for effect in args.effects) + " |")
    print("|---:|" + "---:|" * len(args.effects))
    for n_seeds in args.seeds:
        row = [f"{simulate_power(n_seeds, args.repeats, args.reference_rate, effect, simulations=args.simulations):.2f}"
               for effect in args.effects]
        print(f"| {n_seeds} | " + " | ".join(row) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
