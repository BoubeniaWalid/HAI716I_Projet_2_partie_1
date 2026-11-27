"""Interfaces pour les règles de mise à jour des agents."""

import random
from dataclasses import dataclass
from typing import Protocol

from .models import Agent, Color


@dataclass(frozen=True)
class RuleContext:
    agent: Agent
    rng: random.Random


class UpdateRule(Protocol):
    """Choisit la couleur suivante à partir de l'état local de l'agent."""

    def choose_next_color(self, context: RuleContext) -> Color:
        """Retourne la couleur que l'agent portera au prochain tour."""
        ...


class SimpleMajorityRule:
    """Choisit la couleur de partenaire observée le plus souvent."""

    def choose_next_color(self, context: RuleContext) -> Color:
        agent = context.agent
        red_count = agent.partner_color_counts[Color.RED]
        blue_count = agent.partner_color_counts[Color.BLUE]
        if red_count == blue_count:
            return agent.color
        return Color.RED if red_count > blue_count else Color.BLUE


class CumulativeRewardRule:
    """Choisit la couleur qui a rapporté le plus de récompenses cumulées."""

    def choose_next_color(self, context: RuleContext) -> Color:
        agent = context.agent
        rewards = agent.cumulative_reward_by_color
        if rewards[Color.RED] == rewards[Color.BLUE]:
            return agent.color
        return (
            Color.RED
            if rewards[Color.RED] > rewards[Color.BLUE]
            else Color.BLUE
        )


class MajorityByTypeRule:
    """Choisit la couleur la plus observée par les agents de son type."""

    def choose_next_color(self, context: RuleContext) -> Color:
        agent = context.agent
        counts = agent.type_memory.partner_color_counts
        if counts[Color.RED] == counts[Color.BLUE]:
            return agent.color
        return (
            Color.RED
            if counts[Color.RED] > counts[Color.BLUE]
            else Color.BLUE
        )


class SuccessCommunicationRule:
    """Choisit la couleur la plus souvent signalée comme un succès par son type."""

    def choose_next_color(self, context: RuleContext) -> Color:
        agent = context.agent
        successes = agent.type_memory.successful_color_counts
        if successes[Color.RED] == successes[Color.BLUE]:
            return agent.color
        return (
            Color.RED
            if successes[Color.RED] > successes[Color.BLUE]
            else Color.BLUE
        )


class WinStayLoseShiftRule:
    """Garde la couleur après un succès et la change après un échec."""

    def choose_next_color(self, context: RuleContext) -> Color:
        agent = context.agent
        if not agent.observed_this_round or not agent.memory:
            return agent.color
        if agent.memory[-1].reward > 0:
            return agent.color
        return Color.BLUE if agent.color is Color.RED else Color.RED


class AnnealedMajorityRule:
    """Suit la majorité, avec une exploration aléatoire qui décroît jusqu'à zéro."""

    def __init__(
        self,
        initial_exploration: float = 0.2,
        cooling_rounds: int = 50,
    ) -> None:
        if not 0.0 <= initial_exploration <= 1.0:
            raise ValueError("initial_exploration doit être entre 0 et 1.")
        if cooling_rounds < 1:
            raise ValueError("cooling_rounds doit être supérieur ou égal à 1.")
        self.initial_exploration = initial_exploration
        self.cooling_rounds = cooling_rounds

    def choose_next_color(self, context: RuleContext) -> Color:
        agent = context.agent
        elapsed = max(agent.rounds_elapsed - 1, 0)
        exploration_probability = self.initial_exploration * max(
            0.0,
            1.0 - elapsed / self.cooling_rounds,
        )
        if (
            exploration_probability > 0.0
            and context.rng.random() < exploration_probability
        ):
            return context.rng.choice(tuple(Color))
        return SimpleMajorityRule().choose_next_color(context)

