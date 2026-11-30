"""Plumbing checks for the registered hybrid Super agent."""
from cptcg.agents.base import AGENTS, make_agent
from cptcg.agents.search.ismcts import IsmctsAgent


def test_super_is_registered_and_builds():
    agent = make_agent("super", 11)
    assert agent.name == "super"
    assert isinstance(agent, IsmctsAgent)
    assert "super" in AGENTS


def test_super_uses_hybrid_search_configuration():
    agent = make_agent("super", 11)
    assert agent.iterations == 384
    assert agent.max_depth == 40
    assert agent.plan_candidates == 6
    assert agent.plan_budget == 24
    assert agent.plan_mass == 0.35
