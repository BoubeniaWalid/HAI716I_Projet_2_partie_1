import random
import unittest

from partie2.src.engine import (
    _reset_memories,
    create_population,
    form_pairs,
    play_round,
    simulate,
)
from partie2.src.experiments import run_repeated_experiment
from partie2.src.models import Agent, Color, EnvironmentModifications, Observation
from partie2.src.rules import (
    AnnealedMajorityRule,
    SimpleMajorityRule,
    WinStayLoseShiftRule,
)


class KeepColorRule:
    def choose_next_color(self, context):
        agent = context.agent
        return agent.color


class FlipColorRule:
    def choose_next_color(self, context):
        agent = context.agent
        return Color.BLUE if agent.color is Color.RED else Color.RED


class AlwaysRedRule:
    def choose_next_color(self, context):
        if context.agent.agent_id < 0:
            raise ValueError("L'identifiant de l'agent doit être non négatif.")
        return Color.RED


class EngineTests(unittest.TestCase):
    def test_population_initialization_is_reproducible(self):
        first = create_population(8, random.Random(17))
        second = create_population(8, random.Random(17))

        self.assertEqual(
            [agent.color for agent in first],
            [agent.color for agent in second],
        )

    def test_round_records_reward_and_private_partner_color(self):
        agents = [
            Agent(agent_id=0, color=Color.RED),
            Agent(agent_id=1, color=Color.RED),
        ]

        play_round(agents, KeepColorRule(), random.Random(3))

        self.assertEqual(len(agents[0].memory), 1)
        self.assertEqual(agents[0].memory[0].partner_color, Color.RED)
        self.assertEqual(agents[0].memory[0].reward, 1)
        self.assertEqual(agents[1].memory[0].reward, 1)

    def test_mismatched_pair_receives_negative_reward(self):
        agents = [
            Agent(agent_id=0, color=Color.RED),
            Agent(agent_id=1, color=Color.BLUE),
        ]

        play_round(agents, KeepColorRule(), random.Random(3))

        self.assertEqual(agents[0].memory[0].reward, -1)
        self.assertEqual(agents[1].memory[0].reward, -1)

    def test_win_stay_lose_shift_preserves_color_counts(self):
        agents = [
            Agent(agent_id=0, color=Color.RED),
            Agent(agent_id=1, color=Color.BLUE),
        ]

        play_round(agents, WinStayLoseShiftRule(), random.Random(3))

        self.assertEqual(
            sum(agent.color is Color.RED for agent in agents),
            1,
        )

    def test_odd_population_leaves_one_agent_unpaired(self):
        agents = [
            Agent(agent_id=agent_id, color=Color.RED)
            for agent_id in range(3)
        ]

        play_round(agents, KeepColorRule(), random.Random(3))

        self.assertEqual(sum(len(agent.memory) for agent in agents), 2)
        self.assertEqual(sum(not agent.memory for agent in agents), 1)

    def test_simulation_stops_at_max_rounds_without_convergence(self):
        result = simulate(
            4,
            FlipColorRule(),
            max_rounds=3,
            seed=42,
        )

        self.assertFalse(result.converged)
        self.assertIsNone(result.final_color)
        self.assertEqual(result.rounds_played, 3)
        self.assertEqual(len(result.color_counts_by_round), 4)

    def test_simulation_records_convergence_and_final_color(self):
        result = simulate(
            20,
            AlwaysRedRule(),
            max_rounds=5,
            seed=42,
        )

        self.assertTrue(result.converged)
        self.assertEqual(result.final_color, Color.RED)
        self.assertEqual(result.rounds_played, 1)

    def test_repeated_experiment_is_reproducible(self):
        first = run_repeated_experiment(
            SimpleMajorityRule,
            population_size=10,
            max_rounds=20,
            runs=5,
            base_seed=101,
        )
        second = run_repeated_experiment(
            SimpleMajorityRule,
            population_size=10,
            max_rounds=20,
            runs=5,
            base_seed=101,
        )

        self.assertEqual(first, second)

    def test_annealed_exploration_is_reproducible(self):
        first = simulate(
            40,
            AnnealedMajorityRule(),
            max_rounds=100,
            seed=42,
        )
        second = simulate(
            40,
            AnnealedMajorityRule(),
            max_rounds=100,
            seed=42,
        )

        self.assertEqual(first, second)

    def test_invalid_population_and_round_limit_are_rejected(self):
        with self.assertRaises(ValueError):
            simulate(1, KeepColorRule(), max_rounds=5, seed=1)
        with self.assertRaises(ValueError):
            simulate(2, KeepColorRule(), max_rounds=-1, seed=1)
        with self.assertRaises(ValueError):
            simulate(2, KeepColorRule(), max_rounds=5, seed=1, type_count=3)

    def test_stubborn_agents_keep_their_initial_color(self):
        modifications = EnvironmentModifications(stubborn_fraction=0.5)
        agents = create_population(
            4,
            random.Random(17),
            modifications=modifications,
            stubborn_rng=random.Random(23),
        )
        initial_colors = {
            agent.agent_id: agent.color for agent in agents if agent.stubborn
        }

        play_round(agents, AlwaysRedRule(), random.Random(3))

        self.assertEqual(len(initial_colors), 2)
        for agent in agents:
            if agent.stubborn:
                self.assertEqual(agent.color, initial_colors[agent.agent_id])
            else:
                self.assertEqual(agent.color, Color.RED)

    def test_periodic_memory_reset_clears_personal_and_shared_counters(self):
        agents = create_population(4, random.Random(17), type_count=2)
        agents[0].record_observation(
            Observation(Color.RED, Color.BLUE, -1)
        )

        _reset_memories(agents)

        self.assertEqual(agents[0].memory, [])
        self.assertEqual(agents[0].partner_color_counts[Color.BLUE], 0)
        self.assertEqual(
            agents[2].type_memory.partner_color_counts[Color.BLUE],
            0,
        )

    def test_neighborhood_pairs_use_only_free_orthogonal_neighbors(self):
        agents = create_population(9, random.Random(17))

        pairs = form_pairs(agents, random.Random(11), neighborhood=True)
        paired = [agent for pair in pairs for agent in pair]

        self.assertEqual(len(paired), len(set(paired)))
        for first, second in pairs:
            first_row, first_column = divmod(first, 3)
            second_row, second_column = divmod(second, 3)
            self.assertEqual(
                abs(first_row - second_row) + abs(first_column - second_column),
                1,
            )

    def test_unmatched_neighborhood_agents_do_not_update(self):
        agents = create_population(9, random.Random(17))
        for agent in agents:
            agent.color = Color.BLUE
        pairs = form_pairs(agents, random.Random(11), neighborhood=True)
        unmatched = set(range(len(agents))) - {
            index for pair in pairs for index in pair
        }

        play_round(
            agents,
            AlwaysRedRule(),
            random.Random(11),
            neighborhood=True,
        )

        self.assertTrue(unmatched)
        for index in unmatched:
            self.assertEqual(agents[index].color, Color.BLUE)

    def test_asymmetric_payoffs_depend_on_agent_preference(self):
        agents = create_population(
            2,
            random.Random(17),
            modifications=EnvironmentModifications(asymmetric_payoffs=True),
        )
        for agent in agents:
            agent.color = Color.RED

        play_round(agents, KeepColorRule(), random.Random(3))

        self.assertEqual(agents[0].memory[0].reward, 2)
        self.assertEqual(agents[1].memory[0].reward, 1)


if __name__ == "__main__":
    unittest.main()
