"""Hybrid Super AI: ISMCTS with whole-turn plan candidate guidance.

This agent combines the existing fitted neural value/prior, hidden-information sampling,
PUCT search and whole-turn plan candidates. It is a configurable starting point for
empirical iteration; the defaults are intentionally moderate for interactive play.
"""
from cptcg.agents.base import register
from cptcg.agents.search.ismcts import IsmctsAgent


@register
class SuperAgent(IsmctsAgent):
    name = "super"

    # A deeper, higher-budget search than the lightweight default.
    iterations = 384
    max_depth = 40
    c_puct = 1.35

    # Feed whole-turn candidate first moves into the root search so multi-step
    # setups receive attention without replacing the sampled ISMCTS decision.
    plan_candidates = 6
    plan_budget = 24
    plan_mass = 0.35

