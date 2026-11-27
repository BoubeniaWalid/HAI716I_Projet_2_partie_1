"""Mécanique des rencontres et boucle de simulation."""

import random
from collections.abc import Sequence

from .models import Agent, SimulationResult
from .rules import UpdateRule


def create_population(size: int, rng: random.Random) -> list[Agent]:
    """Crée les agents et attribue leur couleur initiale au hasard."""
    
    raise NotImplementedError


def play_round(
    agents: Sequence[Agent],
    rule: UpdateRule,
    rng: random.Random,
) -> None:
    """Forme les paires, enregistre les observations puis met à jour les agents."""
   
    raise NotImplementedError


def simulate(
    population_size: int,
    rule: UpdateRule,
    *,
    max_rounds: int,
    seed: int,
) -> SimulationResult:
    """Simule une population jusqu'à convergence ou jusqu'à max_rounds."""
   
    raise NotImplementedError
