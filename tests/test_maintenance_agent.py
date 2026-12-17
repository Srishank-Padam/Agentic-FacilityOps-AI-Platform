"""Unit tests for Maintenance AI Agent recommendations and query engine."""
import pytest
from modules.maintenance_agent import run_maintenance_agent_analysis, ask_maintenance_agent


def test_maintenance_agent_analysis():
    recs = run_maintenance_agent_analysis()
    assert isinstance(recs, list)
    assert len(recs) >= 1

    top_rec = recs[0]
    assert "title" in top_rec
    assert "asset_id" in top_rec
    assert "priority" in top_rec
    assert top_rec["priority"] in ["Critical", "High", "Medium", "Low"]
    assert "urgency" in top_rec
    assert "sensor_evidence" in top_rec
    assert "suggested_action" in top_rec


def test_ask_maintenance_agent_urgent():
    res = ask_maintenance_agent("Which assets need immediate service?")
    assert "answer" in res
    assert "HVAC-002" in res["answer"] or "PUMP-002" in res["answer"] or "GEN-001" in res["answer"]


def test_ask_maintenance_agent_specific_asset():
    res = ask_maintenance_agent("What is the status of HVAC-002?")
    assert "HVAC-002" in res["answer"]
    assert "Health Score" in res["answer"]
    assert "Temperature" in res["answer"]


def test_ask_maintenance_agent_work_orders():
    res = ask_maintenance_agent("List active work orders")
    assert "work orders" in res["answer"].lower() or "WO-" in res["answer"]
