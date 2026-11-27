"""Types partagés par le jeu du tee-shirt."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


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
class AgentTypeMemory:
    """Informations mises en commun par les agents d'un même type."""

    partner_color_counts: dict[Color, int] = field(
        default_factory=lambda: {Color.RED: 0, Color.BLUE: 0}
    )
    successful_color_counts: dict[Color, int] = field(
        default_factory=lambda: {Color.RED: 0, Color.BLUE: 0}
    )

    def reset(self) -> None:
        for color in Color:
            self.partner_color_counts[color] = 0
            self.successful_color_counts[color] = 0


@dataclass
class Agent:
    """État local d'un agent."""

    agent_id: int
    color: Color
    type_id: int = 0
    memory: list[Observation] = field(default_factory=list)
    rounds_elapsed: int = 0
    observed_this_round: bool = False
    type_memory: AgentTypeMemory = field(default_factory=AgentTypeMemory)
    partner_color_counts: dict[Color, int] = field(
        default_factory=lambda: {Color.RED: 0, Color.BLUE: 0}
    )
    cumulative_reward_by_color: dict[Color, int] = field(
        default_factory=lambda: {Color.RED: 0, Color.BLUE: 0}
    )
    stubborn: bool = False
    preferred_color: Optional[Color] = None

    def record_observation(self, observation: Observation) -> None:
        self.memory.append(observation)
        self.partner_color_counts[observation.partner_color] += 1
        self.type_memory.partner_color_counts[observation.partner_color] += 1
        self.cumulative_reward_by_color[observation.own_color] += (
            observation.reward
        )

    def record_success(self) -> None:
        self.type_memory.successful_color_counts[self.color] += 1

    def reset_memory(self) -> None:
        self.memory.clear()
        for color in Color:
            self.partner_color_counts[color] = 0
            self.cumulative_reward_by_color[color] = 0
        self.observed_this_round = False


@dataclass(frozen=True)
class EnvironmentModifications:
    stubborn_fraction: float = 0.0
    memory_reset_interval: Optional[int] = None
    neighborhood: bool = False
    asymmetric_payoffs: bool = False

    def __post_init__(self) -> None:
        if not 0.0 <= self.stubborn_fraction <= 1.0:
            raise ValueError("stubborn_fraction doit être compris entre 0 et 1.")
        if (
            self.memory_reset_interval is not None
            and self.memory_reset_interval < 1
        ):
            raise ValueError("memory_reset_interval doit être positif.")


@dataclass(frozen=True)
class SimulationResult:
    """Mesures finales d'une simulation."""

    seed: int
    rounds_played: int
    converged: bool
    final_color: Optional[Color]
    color_counts_by_round: tuple[tuple[int, int], ...]
