import unittest
import random

from partie2.src.engine import create_population
from partie2.src.models import Agent, Color, Observation
from partie2.src.rules import (
    CumulativeRewardRule,
    MajorityByTypeRule,
    RuleContext,
    SimpleMajorityRule,
    SuccessCommunicationRule,
    WinStayLoseShiftRule,
    AnnealedMajorityRule,
)


class UpdateRuleTests(unittest.TestCase):
    def _agent_with_history(self, current_color, observations):
        agent = Agent(agent_id=0, color=current_color)
        for observation in observations:
            agent.record_observation(observation)
        return agent

    def _context(self, agent, seed=1):
        return RuleContext(agent, random.Random(seed))

    def test_simple_majority_uses_partner_colors_seen(self):
        observations = [
            Observation(Color.RED, Color.BLUE, 0),
            Observation(Color.RED, Color.BLUE, 0),
            Observation(Color.RED, Color.RED, 1),
        ]

        agent = self._agent_with_history(Color.RED, observations)
        result = SimpleMajorityRule().choose_next_color(self._context(agent))

        self.assertEqual(result, Color.BLUE)

    def test_simple_majority_keeps_current_color_on_tie(self):
        observations = [
            Observation(Color.RED, Color.BLUE, 0),
            Observation(Color.BLUE, Color.RED, 0),
        ]

        agent = self._agent_with_history(Color.BLUE, observations)
        result = SimpleMajorityRule().choose_next_color(self._context(agent))

        self.assertEqual(result, Color.BLUE)

    def test_cumulative_reward_chooses_color_with_higher_total(self):
        observations = [
            Observation(Color.RED, Color.RED, 1),
            Observation(Color.BLUE, Color.BLUE, 1),
            Observation(Color.BLUE, Color.RED, 1),
        ]

        agent = self._agent_with_history(Color.RED, observations)
        result = CumulativeRewardRule().choose_next_color(self._context(agent))

        self.assertEqual(result, Color.BLUE)

    def test_cumulative_reward_keeps_current_color_on_tie(self):
        observations = [
            Observation(Color.RED, Color.RED, 1),
            Observation(Color.BLUE, Color.BLUE, 1),
        ]

        agent = self._agent_with_history(Color.RED, observations)
        result = CumulativeRewardRule().choose_next_color(self._context(agent))

        self.assertEqual(result, Color.RED)

    def test_type_majority_uses_observations_shared_within_type(self):
        agents = create_population(4, random.Random(5), type_count=2)
        agents[0].record_observation(
            Observation(Color.RED, Color.BLUE, -1)
        )

        self.assertIs(agents[0].type_memory, agents[2].type_memory)
        self.assertEqual(
            MajorityByTypeRule().choose_next_color(self._context(agents[2])),
            Color.BLUE,
        )

    def test_success_communication_shares_success_within_type(self):
        agents = create_population(4, random.Random(5), type_count=2)
        agents[0].color = Color.BLUE
        agents[0].record_success()

        self.assertEqual(
            SuccessCommunicationRule().choose_next_color(
                self._context(agents[2]),
            ),
            Color.BLUE,
        )
        self.assertIsNot(
            agents[0].type_memory,
            agents[1].type_memory,
        )

    def test_win_stay_lose_shift_changes_only_after_a_loss(self):
        agent = self._agent_with_history(
            Color.RED,
            [Observation(Color.RED, Color.BLUE, -1)],
        )
        agent.observed_this_round = True
        rule = WinStayLoseShiftRule()

        self.assertEqual(
            rule.choose_next_color(self._context(agent)),
            Color.BLUE,
        )

        agent.memory[-1] = Observation(Color.RED, Color.RED, 1)
        self.assertEqual(
            rule.choose_next_color(self._context(agent)),
            Color.RED,
        )

    def test_win_stay_lose_shift_does_not_repeat_unobserved_loss(self):
        agent = self._agent_with_history(
            Color.RED,
            [Observation(Color.RED, Color.BLUE, -1)],
        )
        agent.observed_this_round = False

        self.assertEqual(
            WinStayLoseShiftRule().choose_next_color(self._context(agent)),
            Color.RED,
        )

    def test_annealed_majority_explores_then_returns_to_majority(self):
        agent = self._agent_with_history(
            Color.RED,
            [
                Observation(Color.RED, Color.BLUE, -1),
                Observation(Color.RED, Color.BLUE, -1),
                Observation(Color.RED, Color.RED, 1),
            ],
        )
        rule = AnnealedMajorityRule(initial_exploration=1.0, cooling_rounds=2)
        agent.rounds_elapsed = 1
        expected_rng = random.Random(9)
        actual_rng = random.Random(9)

        self.assertEqual(
            rule.choose_next_color(RuleContext(agent, actual_rng)),
            expected_rng.choice(tuple(Color)),
        )

        agent.rounds_elapsed = 3
        self.assertEqual(
            rule.choose_next_color(self._context(agent, seed=9)),
            Color.BLUE,
        )

    def test_annealed_majority_rejects_invalid_parameters(self):
        with self.assertRaises(ValueError):
            AnnealedMajorityRule(initial_exploration=1.1)
        with self.assertRaises(ValueError):
            AnnealedMajorityRule(cooling_rounds=0)


if __name__ == "__main__":
    unittest.main()
