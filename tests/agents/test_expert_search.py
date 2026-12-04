"""Contract tests for Expert-style planner presets."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from cptcg.agents.base import make_agent  # noqa: E402
from cptcg.agents.search.expert import ExpertAgent  # noqa: E402


def test_expert_registers_as_separate_agent():
    a = make_agent("expert", 7)
    assert isinstance(a, ExpertAgent)
    assert a.name == "expert"


def test_expert_budget_and_lite_preset():
    a = make_agent("expert:24", 7)
    assert a.iterations == 24
    assert a.worlds == ExpertAgent.worlds
    lite = make_agent("expert-lite", 7)
    assert lite.iterations == 16
    assert lite.worlds == 6


def test_existing_agent_presets_are_unchanged():
    assert make_agent("ismcts").iterations == 200
    assert make_agent("plan").iterations == 200
