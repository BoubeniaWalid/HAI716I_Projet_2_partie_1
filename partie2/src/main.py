"""Point d'entrée prévu pour lancer les expériences depuis la ligne de commande."""

import argparse
from collections.abc import Callable

from .experiments import run_repeated_experiment
from .models import Color, SimulationResult
from .rules import (
    CumulativeRewardRule,
    MajorityByTypeRule,
    SimpleMajorityRule,
    SuccessCommunicationRule,
    UpdateRule,
    WinStayLoseShiftRule,
    AnnealedMajorityRule,
)


def _summarize(
    name: str,
    results: list[SimulationResult],
    runs: int,
) -> None:
    converged_results = [result for result in results if result.converged]
    red_wins = sum(result.final_color is Color.RED for result in converged_results)
    blue_wins = sum(result.final_color is Color.BLUE for result in converged_results)
    mean_rounds = (
        sum(result.rounds_played for result in converged_results)
        / len(converged_results)
        if converged_results
        else None
    )
    mean_label = f"{mean_rounds:.2f}" if mean_rounds is not None else "n/a"
    round_range = (
        f"{min(result.rounds_played for result in converged_results)}"
        f"-{max(result.rounds_played for result in converged_results)}"
        if converged_results
        else "n/a"
    )
    print(
        f"{name}: convergence "
        f"{len(converged_results)}/{runs}; "
        f"tours moyens avant convergence={mean_label}; "
        f"min-max tours={round_range}; "
        f"victoires rouge={red_wins}, bleu={blue_wins}; "
        f"non-convergences={runs - len(converged_results)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simule le jeu du tee-shirt (étape 1, sujet B)."
    )
    parser.add_argument("--population", type=int, default=100)
    parser.add_argument("--max-rounds", type=int, default=1000)
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--types", type=int, default=2)
    args = parser.parse_args()

    rules: dict[str, Callable[[], UpdateRule]] = {
        "majorite-simple": SimpleMajorityRule,
        "majorite-par-type": MajorityByTypeRule,
        "communication-succes": SuccessCommunicationRule,
        "recompense-cumulee": CumulativeRewardRule,
        "gagnant-reste-perdant-change": WinStayLoseShiftRule,
        "majorite-exploration-decrescente": AnnealedMajorityRule,
    }
    for name, rule_factory in rules.items():
        results = run_repeated_experiment(
            rule_factory,
            population_size=args.population,
            max_rounds=args.max_rounds,
            runs=args.runs,
            base_seed=args.seed,
            type_count=args.types,
        )
        _summarize(name, results, args.runs)


if __name__ == "__main__":
    main()
