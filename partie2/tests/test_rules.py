import unittest

import random

from partie2.src.engine import create_population
from partie2.src.models import Agent, Color, Observation
from partie2.src.rules import (
    CumulativeRewardRule,
    MajorityByTypeRule,
    SimpleMajorityRule,
    SuccessCommunicationRule,
)


class UpdateRuleTests(unittest.TestCase):
    def _agent_with_history(self, current_color, observations):
        agent = Agent(agent_id=0, color=current_color)
        for observation in observations:
            agent.record_observation(observation)
        return agent

    def test_simple_majority_uses_partner_colors_seen(self):
        observations = [
            Observation(Color.RED, Color.BLUE, 0),
            Observation(Color.RED, Color.BLUE, 0),
            Observation(Color.RED, Color.RED, 1),
        ]

        agent = self._agent_with_history(Color.RED, observations)
        result = SimpleMajorityRule().choose_next_color(agent)

        self.assertEqual(result, Color.BLUE)

    def test_simple_majority_keeps_current_color_on_tie(self):
        observations = [
            Observation(Color.RED, Color.BLUE, 0),
            Observation(Color.BLUE, Color.RED, 0),
        ]

        agent = self._agent_with_history(Color.BLUE, observations)
        result = SimpleMajorityRule().choose_next_color(agent)

        self.assertEqual(result, Color.BLUE)

    def test_cumulative_reward_chooses_color_with_higher_total(self):
        observations = [
            Observation(Color.RED, Color.RED, 1),
            Observation(Color.BLUE, Color.BLUE, 1),
            Observation(Color.BLUE, Color.RED, 1),
        ]

        agent = self._agent_with_history(Color.RED, observations)
        result = CumulativeRewardRule().choose_next_color(agent)

        self.assertEqual(result, Color.BLUE)

    def test_cumulative_reward_keeps_current_color_on_tie(self):
        observations = [
            Observation(Color.RED, Color.RED, 1),
            Observation(Color.BLUE, Color.BLUE, 1),
        ]

        agent = self._agent_with_history(Color.RED, observations)
        result = CumulativeRewardRule().choose_next_color(agent)

        self.assertEqual(result, Color.RED)

    def test_type_majority_uses_observations_shared_within_type(self):
        agents = create_population(4, random.Random(5), type_count=2)
        agents[0].record_observation(
            Observation(Color.RED, Color.BLUE, -1)
        )

        self.assertIs(agents[0].type_memory, agents[2].type_memory)
        self.assertEqual(
            MajorityByTypeRule().choose_next_color(agents[2]),
            Color.BLUE,
        )

    def test_success_communication_shares_success_within_type(self):
        agents = create_population(4, random.Random(5), type_count=2)
        agents[0].color = Color.BLUE
        agents[0].record_success()

        self.assertEqual(
            SuccessCommunicationRule().choose_next_color(agents[2]),
            Color.BLUE,
        )
        self.assertIsNot(
            agents[0].type_memory,
            agents[1].type_memory,
        )


if __name__ == "__main__":
    unittest.main()
