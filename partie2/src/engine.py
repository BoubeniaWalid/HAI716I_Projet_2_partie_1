"""Mécanique des rencontres et boucle de simulation."""

import random
from collections.abc import Sequence

from .models import Agent, AgentTypeMemory, Color, Observation, SimulationResult
from .rules import RuleContext, UpdateRule


def create_population(
    size: int,
    rng: random.Random,
    *,
    type_count: int = 2,
) -> list[Agent]:
    """Crée les agents et attribue leur couleur initiale au hasard."""
    if size < 2:
        raise ValueError("La population doit contenir au moins deux agents.")
    if type_count < 1 or type_count > size:
        raise ValueError("type_count doit être compris entre 1 et size.")
    colors = tuple(Color)
    type_memories = [AgentTypeMemory() for _ in range(type_count)]
    return [
        Agent(
            agent_id=agent_id,
            color=rng.choice(colors),
            type_id=agent_id % type_count,
            type_memory=type_memories[agent_id % type_count],
        )
        for agent_id in range(size)
    ]


def play_round(
    agents: Sequence[Agent],
    rule: UpdateRule,
    rng: random.Random,
) -> None:
    """Forme les paires, enregistre les observations puis met à jour les agents."""
    shuffled_indices = list(range(len(agents)))
    rng.shuffle(shuffled_indices)
    new_observations: list[list[Observation]] = [[] for _ in agents]

    for pair_start in range(0, len(shuffled_indices) - 1, 2):
        first_index = shuffled_indices[pair_start]
        second_index = shuffled_indices[pair_start + 1]
        first = agents[first_index]
        second = agents[second_index]
        reward = 1 if first.color is second.color else -1
        new_observations[first_index].append(
            Observation(first.color, second.color, reward)
        )
        new_observations[second_index].append(
            Observation(second.color, first.color, reward)
        )

    for agent, observations in zip(agents, new_observations):
        agent.rounds_elapsed += 1
        agent.observed_this_round = bool(observations)
        for observation in observations:
            agent.record_observation(observation)
            if observation.reward == 1:
                agent.record_success()

    next_colors = [
        rule.choose_next_color(RuleContext(agent, rng))
        for agent in agents
    ]
    for agent, next_color in zip(agents, next_colors):
        agent.color = next_color


def simulate(
    population_size: int,
    rule: UpdateRule,
    *,
    max_rounds: int,
    seed: int,
    type_count: int = 2,
) -> SimulationResult:
    """Simule une population jusqu'à convergence ou jusqu'à max_rounds."""
    if max_rounds < 0:
        raise ValueError("max_rounds doit être positif ou nul.")

    rng = random.Random(seed)
    agents = create_population(population_size, rng, type_count=type_count)
    counts_by_round = [_count_colors(agents)]

    if _has_converged(agents):
        return _result(seed, 0, agents, counts_by_round)

    for _ in range(max_rounds):
        play_round(agents, rule, rng)
        counts_by_round.append(_count_colors(agents))
        if _has_converged(agents):
            break

    return _result(
        seed,
        len(counts_by_round) - 1,
        agents,
        counts_by_round,
    )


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
