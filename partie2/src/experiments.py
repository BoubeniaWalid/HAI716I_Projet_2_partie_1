"""Expériences reproductibles et comparaison des règles."""

from collections.abc import Callable

from .models import SimulationResult
from .rules import UpdateRule


def run_repeated_experiment(
    rule_factory: Callable[[], UpdateRule],
    *,
    population_size: int,
    max_rounds: int,
    runs: int,
    base_seed: int,
) -> list[SimulationResult]:
    """Lance plusieurs simulations avec des graines reproductibles."""
    
    raise NotImplementedError
