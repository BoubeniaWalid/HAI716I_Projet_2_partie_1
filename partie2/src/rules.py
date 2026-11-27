"""Interfaces pour les règles de mise à jour des agents."""

from collections.abc import Sequence
from typing import Protocol

from .models import Color, Observation


class UpdateRule(Protocol):
    """Choisit la couleur suivante à partir de l'état local de l'agent."""

    def choose_next_color(
        self,
        current_color: Color,
        observations: Sequence[Observation],
    ) -> Color:
        """Retourne la couleur que l'agent portera au prochain tour."""
        ...



