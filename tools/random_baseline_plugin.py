"""Benchmark-only truly uniform legal-option control; never used by the default AI."""

from cptcg.agents.base import Agent, register


@register
class RandomUnbiasedAgent(Agent):
    name = "random-unbiased"

    def act(self, s, choice):
        return self.rng.below(len(choice.options))
