import pytest
from src.agent import OpenPathAgent, WebSource


def sample_search(_query: str):
    return [
        WebSource(
            title="Trusted Guide",
            url="https://docs.trusted.org/guide",
            snippet="Detailed step-by-step instructions with clear verification criteria.",
        ),
        WebSource(
            title="Low Trust Link",
            url="http://untrusted.example.com/x",
            snippet="Too short",
        ),
    ]


def test_agent_produces_verified_action_plan():
    agent = OpenPathAgent(search_fn=sample_search, min_reliability=0.65)
    result = agent.run("Complete a multi-step web task")

    assert len(result.sub_goals) == 3
    assert len(result.verified_sources) == 1
    assert result.verified_sources[0].url == "https://docs.trusted.org/guide"
    assert len(result.action_plan) == 3
    assert result.action_plan[0].step_number == 1


def test_empty_goal_raises_value_error():
    agent = OpenPathAgent(search_fn=sample_search)
    with pytest.raises(ValueError):
        agent.run("   ")
