"""
Unit Tests for Milestone 3 Occupancy Agent.
Verifies recommendation generation, priority scoring, and deterministic Q&A responses.
"""

import pytest
from modules.occupancy_agent import OccupancyAgent
from modules.occupancy_data_loader import generate_campus_occupancy_data


@pytest.fixture
def mock_occupancy_df():
    return generate_campus_occupancy_data(days=5, interval_hours=1, seed=42)


def test_occupancy_agent_recommendations(mock_occupancy_df):
    agent = OccupancyAgent(mock_occupancy_df)
    recs = agent.generate_recommendations()
    assert len(recs) > 0
    for r in recs:
        assert "title" in r
        assert "category" in r
        assert r["priority"] in ["High", "Medium", "Low"]
        assert "recommendation" in r
        assert "estimated_impact" in r


def test_occupancy_agent_qa_overcrowding(mock_occupancy_df):
    agent = OccupancyAgent(mock_occupancy_df)
    ans = agent.answer_question("Which zones are overcrowded?")
    assert "Capacity" in ans or "All campus zones" in ans


def test_occupancy_agent_qa_underutilized(mock_occupancy_df):
    agent = OccupancyAgent(mock_occupancy_df)
    ans = agent.answer_question("Which floors are underutilized?")
    assert "Underutilized" in ans or "healthy" in ans


def test_occupancy_agent_qa_peaks(mock_occupancy_df):
    agent = OccupancyAgent(mock_occupancy_df)
    ans = agent.answer_question("What are peak occupancy hours?")
    assert "Peak" in ans
    assert "weekday" in ans.lower()
