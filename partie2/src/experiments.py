"""Expériences reproductibles et comparaison des règles."""

from collections.abc import Callable

from .engine import simulate
from .models import EnvironmentModifications, SimulationResult
from .rules import UpdateRule


def run_repeated_experiment(
    rule_factory: Callable[[], UpdateRule],
    *,
    population_size: int,
    max_rounds: int,
    runs: int,
    base_seed: int,
    type_count: int = 2,
    modifications: EnvironmentModifications = EnvironmentModifications(),
) -> list[SimulationResult]:
    """Lance plusieurs simulations avec des graines reproductibles."""
    if runs < 1:
        raise ValueError("runs doit être supérieur ou égal à 1.")

    return [
        simulate(
            population_size,
            rule_factory(),
            max_rounds=max_rounds,
            seed=base_seed + run_index,
            type_count=type_count,
            modifications=modifications,
        )
        for run_index in range(runs)
    ]
