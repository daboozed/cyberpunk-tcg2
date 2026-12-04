"""Expert-style whole-turn search built on the planner and information-set model.

The planner proposes complete turn lines and re-scores a shortlist across sampled
hidden-information worlds. Each retained action is checked against the live menu;
a changed position invalidates the old line and triggers a fresh plan.
"""
from __future__ import annotations

from cptcg.agents.base import register
from cptcg.agents.search.plan import PlanAgent
from cptcg.core.actions import Choice
from cptcg.core.state import GameState


@register
class ExpertAgent(PlanAgent):
    """Whole-turn candidate search with multi-world plan scoring."""

    name = "expert"
    iterations = 48
    candidates = 5
    worlds = 12
    max_depth = 14
    lookahead = 1
    max_seconds = 0.0

    def __init__(self, seed: int = 0) -> None:
        super().__init__(seed)
        self.last_plan_candidates = 0

    def new_game(self, seed: int, me: int) -> None:
        super().new_game(seed, me)
        self.last_plan_candidates = 0

    def _plan_turn_from(self, s: GameState, choice: Choice) -> list:
        proposed = self._propose(s)
        self.last_plan_candidates = len(proposed)
        if not proposed:
            return []
        lines = [line for _, line in proposed]
        if self.worlds <= 1 or len(lines) == 1:
            return lines[0]
        return self._best_across_worlds(s, lines)


@register
class ExpertLite(ExpertAgent):
    """Faster preset with the same algorithm and a smaller search budget."""

    name = "expert-lite"
    iterations = 16
    candidates = 3
    worlds = 6
