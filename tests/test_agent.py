import pytest

from nyayagent.agent import NyayAgent


def test_agent_plan_and_memory():
    agent = NyayAgent()
    out = agent.run("my employer has not paid my salary for 3 months")
    assert out["plan"] == ["classify_issue", "eligibility_check",
                           "document_checklist", "next_steps"]
    assert out["category"] == "labour"
    assert out["results"]["document_checklist"]["documents"]
    assert out["results"]["next_steps"]["steps"]
    assert "Action Plan" in out["action_plan"]
    assert out["memory_turns"] == 1
    agent.run("online order me kharab product aaya, refund nahi mil raha")
    assert len(agent.memory) == 2


def test_agent_women_child_eligibility_hint():
    agent = NyayAgent()
    out = agent.run("my husband beats me daily and I need protection order")
    assert out["category"] == "women_child"
    assert out["results"]["eligibility_check"]["eligible"] is True


def test_agent_groups_must_be_a_list_not_a_bare_string():
    agent = NyayAgent()
    with pytest.raises(ValueError, match="groups must be a list"):
        agent.run("my employer has not paid my salary", groups="industrial_workman")


def test_agent_accepts_groups_as_tuple():
    agent = NyayAgent()
    out = agent.run("my employer has not paid my salary",
                    groups=("industrial_workman",))
    assert out["results"]["eligibility_check"]["eligible"] is True
