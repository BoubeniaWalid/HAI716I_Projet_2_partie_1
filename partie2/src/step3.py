"""Compare les quatre modifications d'environnement du sujet B."""

import argparse
from collections.abc import Callable

from .experiments import run_repeated_experiment
from .models import Color, EnvironmentModifications, SimulationResult
from .rules import CumulativeRewardRule, SimpleMajorityRule, UpdateRule


def _format_results(results: list[SimulationResult]) -> str:
    converged = [result for result in results if result.converged]
    rounds = [result.rounds_played for result in converged]
    if rounds:
        mean_rounds = f"{sum(rounds) / len(rounds):.2f}"
        round_range = f"{min(rounds)}-{max(rounds)}"
    else:
        mean_rounds = "n/a"
        round_range = "n/a"
    red_count = sum(result.final_color is Color.RED for result in converged)
    blue_count = sum(result.final_color is Color.BLUE for result in converged)
    return (
        f"convergence={len(converged)}/{len(results)}, "
        f"rouge/bleu={red_count}/{blue_count}, "
        f"tours_moyens={mean_rounds}, min-max={round_range}"
    )


def compare_modification(
    name: str,
    rule_factory: Callable[[], UpdateRule],
    modifications: EnvironmentModifications,
    *,
    population_size: int,
    max_rounds: int,
    runs: int,
    seed: int,
    type_count: int,
) -> None:
    baseline = run_repeated_experiment(
        rule_factory,
        population_size=population_size,
        max_rounds=max_rounds,
        runs=runs,
        base_seed=seed,
        type_count=type_count,
    )
    modified = run_repeated_experiment(
        rule_factory,
        population_size=population_size,
        max_rounds=max_rounds,
        runs=runs,
        base_seed=seed,
        type_count=type_count,
        modifications=modifications,
    )
    print(f"{name}:")
    print(f"  baseline: {_format_results(baseline)}")
    print(f"  modifié:  {_format_results(modified)}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare les quatre modifications du sujet B."
    )
    parser.add_argument("--population", type=int, default=100)
    parser.add_argument("--max-rounds", type=int, default=500)
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--types", type=int, default=2)
    args = parser.parse_args()

    comparisons = (
        (
            "Têtus (10 %, majorité simple)",
            SimpleMajorityRule,
            EnvironmentModifications(stubborn_fraction=0.1),
        ),
        (
            "Mémoire réinitialisée tous les 20 tours (majorité simple)",
            SimpleMajorityRule,
            EnvironmentModifications(memory_reset_interval=20),
        ),
        (
            "Voisinage orthogonal sur grille carrée (majorité simple)",
            SimpleMajorityRule,
            EnvironmentModifications(neighborhood=True),
        ),
        (
            "Gains asymétriques (récompense cumulée)",
            CumulativeRewardRule,
            EnvironmentModifications(asymmetric_payoffs=True),
        ),
    )
    for name, rule_factory, modifications in comparisons:
        compare_modification(
            name,
            rule_factory,
            modifications,
            population_size=args.population,
            max_rounds=args.max_rounds,
            runs=args.runs,
            seed=args.seed,
            type_count=args.types,
        )


if __name__ == "__main__":
    main()
