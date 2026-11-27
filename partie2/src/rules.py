"""Interfaces pour les règles de mise à jour des agents."""

from typing import Protocol

from .models import Agent, Color


class UpdateRule(Protocol):
    """Choisit la couleur suivante à partir de l'état local de l'agent."""

    def choose_next_color(self, agent: Agent) -> Color:
        """Retourne la couleur que l'agent portera au prochain tour."""
        ...


class SimpleMajorityRule:
    """Choisit la couleur de partenaire observée le plus souvent."""

    def choose_next_color(self, agent: Agent) -> Color:
        red_count = agent.partner_color_counts[Color.RED]
        blue_count = agent.partner_color_counts[Color.BLUE]
        if red_count == blue_count:
            return agent.color
        return Color.RED if red_count > blue_count else Color.BLUE


class CumulativeRewardRule:
    """Choisit la couleur qui a rapporté le plus de récompenses cumulées."""

    def choose_next_color(self, agent: Agent) -> Color:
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

    def choose_next_color(self, agent: Agent) -> Color:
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

    def choose_next_color(self, agent: Agent) -> Color:
        successes = agent.type_memory.successful_color_counts
        if successes[Color.RED] == successes[Color.BLUE]:
            return agent.color
        return (
            Color.RED
            if successes[Color.RED] > successes[Color.BLUE]
            else Color.BLUE
        )


