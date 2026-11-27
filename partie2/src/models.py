"""Types partagés par le jeu du tee-shirt."""

from dataclasses import dataclass, field
from enum import Enum


class Color(Enum):
    RED = "red"
    BLUE = "blue"


@dataclass(frozen=True)
class Observation:
    """Observation privée faite par un agent lors d'une rencontre."""

    own_color: Color
    partner_color: Color
    reward: int


@dataclass
class Agent:
    """État local d'un agent."""

    agent_id: int
    color: Color
    memory: list[Observation] = field(default_factory=list)


@dataclass(frozen=True)
class SimulationResult:
    """Mesures finales d'une simulation."""

    rounds_played: int
    converged: bool
    color_counts_by_round: tuple[tuple[int, int], ...]
