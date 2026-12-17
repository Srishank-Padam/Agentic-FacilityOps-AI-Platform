"""
Unit Tests for Milestone 3 Security Agent.
Verifies threat synthesis, responsible AI language, and deterministic Q&A responses.
"""

import pytest
import pandas as pd
from modules.security_agent import SecurityAgent
from modules.occupancy_data_loader import generate_campus_access_events, generate_campus_occupancy_data


@pytest.fixture
def mock_security_data():
    events_df = generate_campus_access_events(days=3, seed=42)
    occ_df = generate_campus_occupancy_data(days=3, interval_hours=1, seed=42)
    return events_df, occ_df


def test_security_agent_synthesize_findings(mock_security_data):
    events_df, occ_df = mock_security_data
    agent = SecurityAgent(events_df, occ_df)
    findings = agent.synthesize_security_findings()
    assert len(findings) > 0
    for f in findings:
        assert "title" in f
        assert f["severity"] in ["Critical", "High", "Medium", "Low"]
        assert "requires security investigation" in f["finding_label"] or "requires" in f["finding_label"]
        assert "rule_citation" in f
        assert "recommended_action" in f


def test_security_agent_qa_forced_doors(mock_security_data):
    events_df, occ_df = mock_security_data
    agent = SecurityAgent(events_df, occ_df)
    ans = agent.answer_security_question("Were there any forced door events?")
    assert "Door" in ans or "Perimeter" in ans


def test_security_agent_qa_credentials(mock_security_data):
    events_df, occ_df = mock_security_data
    agent = SecurityAgent(events_df, occ_df)
    ans = agent.answer_security_question("Which credentials had repeated denied access?")
    assert "Credential" in ans or "denied" in ans
