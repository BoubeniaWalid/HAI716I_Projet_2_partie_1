import random
import unittest

from partie2.src.engine import create_population, play_round, simulate
from partie2.src.experiments import run_repeated_experiment
from partie2.src.models import Agent, Color
from partie2.src.rules import (
    AnnealedMajorityRule,
    RuleContext,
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
    def choose_next_color(self, _context):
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


if __name__ == "__main__":
    unittest.main()
