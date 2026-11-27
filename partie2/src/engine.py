"""Mécanique des rencontres et boucle de simulation."""

import random
from math import isqrt
from collections.abc import Sequence

from .models import (
    Agent,
    AgentTypeMemory,
    Color,
    EnvironmentModifications,
    Observation,
    SimulationResult,
)
from .rules import RuleContext, UpdateRule


def create_population(
    size: int,
    rng: random.Random,
    *,
    type_count: int = 2,
    modifications: EnvironmentModifications = EnvironmentModifications(),
    stubborn_rng: random.Random | None = None,
) -> list[Agent]:
    """Crée les agents et attribue leur couleur initiale au hasard."""
    if size < 2:
        raise ValueError("La population doit contenir au moins deux agents.")
    if type_count < 1 or type_count > size:
        raise ValueError("type_count doit être compris entre 1 et size.")
    if modifications.neighborhood and isqrt(size) ** 2 != size:
        raise ValueError("Le voisinage en grille exige une population carrée.")
    if stubborn_rng is None:
        stubborn_rng = rng
    stubborn_count = round(size * modifications.stubborn_fraction)
    stubborn_ids = set(stubborn_rng.sample(range(size), stubborn_count))
    colors = tuple(Color)
    type_memories = [AgentTypeMemory() for _ in range(type_count)]
    return [
        Agent(
            agent_id=agent_id,
            color=rng.choice(colors),
            type_id=agent_id % type_count,
            type_memory=type_memories[agent_id % type_count],
            stubborn=agent_id in stubborn_ids,
            preferred_color=(
                (Color.RED if agent_id % 2 == 0 else Color.BLUE)
                if modifications.asymmetric_payoffs
                else None
            ),
        )
        for agent_id in range(size)
    ]


def form_pairs(
    agents: Sequence[Agent],
    rng: random.Random,
    *,
    neighborhood: bool = False,
) -> list[tuple[int, int]]:
    """Retourne des paires d'indices sans réutiliser un agent dans le tour."""
    order = list(range(len(agents)))
    rng.shuffle(order)
    if not neighborhood:
        return [
            (order[index], order[index + 1])
            for index in range(0, len(order) - 1, 2)
        ]

    side = isqrt(len(agents))
    if side * side != len(agents):
        raise ValueError("Le voisinage en grille exige une population carrée.")

    neighbors: list[list[int]] = [[] for _ in agents]
    for index in range(len(agents)):
        row, column = divmod(index, side)
        if row > 0:
            neighbors[index].append(index - side)
        if row < side - 1:
            neighbors[index].append(index + side)
        if column > 0:
            neighbors[index].append(index - 1)
        if column < side - 1:
            neighbors[index].append(index + 1)

    unpaired = set(range(len(agents)))
    pairs: list[tuple[int, int]] = []
    for index in order:
        if index not in unpaired:
            continue
        available_neighbors = [
            neighbor for neighbor in neighbors[index] if neighbor in unpaired
        ]
        if available_neighbors:
            partner = rng.choice(available_neighbors)
            unpaired.remove(partner)
            pairs.append((index, partner))
        unpaired.remove(index)
    return pairs


def play_round(
    agents: Sequence[Agent],
    rule: UpdateRule,
    rng: random.Random,
    *,
    neighborhood: bool = False,
) -> None:
    """Forme les paires, enregistre les observations puis met à jour les agents."""
    new_observations: list[list[Observation]] = [[] for _ in agents]

    for first_index, second_index in form_pairs(
        agents,
        rng,
        neighborhood=neighborhood,
    ):
        first = agents[first_index]
        second = agents[second_index]
        new_observations[first_index].append(
            Observation(
                first.color,
                second.color,
                _reward(first, second.color),
            )
        )
        new_observations[second_index].append(
            Observation(
                second.color,
                first.color,
                _reward(second, first.color),
            )
        )

    for agent, observations in zip(agents, new_observations):
        agent.rounds_elapsed += 1
        agent.observed_this_round = bool(observations)
        for observation in observations:
            agent.record_observation(observation)
            if observation.own_color is observation.partner_color:
                agent.record_success()

    next_colors = [
        rule.choose_next_color(RuleContext(agent, rng))
        if not agent.stubborn
        and (not neighborhood or agent.observed_this_round)
        else agent.color
        for agent in agents
    ]
    for agent, next_color in zip(agents, next_colors):
        if not agent.stubborn:
            agent.color = next_color


def _reward(agent: Agent, partner_color: Color) -> int:
    if agent.color is not partner_color:
        return -1
    if agent.preferred_color is None:
        return 1
    return 2 if agent.color is agent.preferred_color else 1


def simulate(
    population_size: int,
    rule: UpdateRule,
    *,
    max_rounds: int,
    seed: int,
    type_count: int = 2,
    modifications: EnvironmentModifications = EnvironmentModifications(),
) -> SimulationResult:
    """Simule une population jusqu'à convergence ou jusqu'à max_rounds."""
    if max_rounds < 0:
        raise ValueError("max_rounds doit être positif ou nul.")

    rng = random.Random(seed)
    stubborn_rng = random.Random(seed ^ 0x9E3779B9)
    agents = create_population(
        population_size,
        rng,
        type_count=type_count,
        modifications=modifications,
        stubborn_rng=stubborn_rng,
    )
    counts_by_round = [_count_colors(agents)]

    if _has_converged(agents):
        return _result(seed, 0, agents, counts_by_round)

    for round_number in range(1, max_rounds + 1):
        if (
            modifications.memory_reset_interval is not None
            and round_number % modifications.memory_reset_interval == 0
        ):
            _reset_memories(agents)
        play_round(
            agents,
            rule,
            rng,
            neighborhood=modifications.neighborhood,
        )
        counts_by_round.append(_count_colors(agents))
        if _has_converged(agents):
            break

    return _result(
        seed,
        len(counts_by_round) - 1,
        agents,
        counts_by_round,
    )


def _reset_memories(agents: Sequence[Agent]) -> None:
    type_memories: dict[int, AgentTypeMemory] = {}
    for agent in agents:
        agent.reset_memory()
        type_memories[agent.type_id] = agent.type_memory
    for type_memory in type_memories.values():
        type_memory.reset()


def _count_colors(agents: Sequence[Agent]) -> tuple[int, int]:
    red_count = sum(agent.color is Color.RED for agent in agents)
    return red_count, len(agents) - red_count


def _has_converged(agents: Sequence[Agent]) -> bool:
    return all(agent.color is agents[0].color for agent in agents)


def _result(
    seed: int,
    rounds_played: int,
    agents: Sequence[Agent],
    counts_by_round: Sequence[tuple[int, int]],
) -> SimulationResult:
    converged = _has_converged(agents)
    final_color = agents[0].color if converged else None
    return SimulationResult(
        seed=seed,
        rounds_played=rounds_played,
        converged=converged,
        final_color=final_color,
        color_counts_by_round=tuple(counts_by_round),
    )
