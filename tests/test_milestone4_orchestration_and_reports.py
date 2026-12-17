"""
Integration & Unit Tests for Milestone 4 Cross-Agent Orchestration,
Agent Failure Isolation, Cross-Domain Scenarios, and 7 Facility PDF Reports.
"""

import pytest
from modules.energy_agent import EnergyAgent, load_energy_dataset
from modules.cross_agent_orchestrator import CrossAgentOrchestrator, get_orchestration_history
from reports.report_generator import (
    REPORT_TYPES,
    generate_facility_intelligence_pdf,
    get_report_history,
    get_csv_export_bytes
)


def test_energy_agent_reusable_service():
    df = load_energy_dataset()
    assert not df.empty
    res = EnergyAgent(df).run_analysis()
    assert res["status"] == "success"
    assert res["metrics"]["total_kwh"] > 0
    assert len(res["recommendations"]) > 0


def test_cross_agent_orchestration_all_5_agents():
    orch = CrossAgentOrchestrator()
    res = orch.run_unified_analysis(persist=True)

    assert res["overall_status"] == "Success"
    assert len(res["agent_statuses"]) == 5
    agent_names = {s["agent"] for s in res["agent_statuses"]}
    assert agent_names == {
        "Energy Agent",
        "Maintenance Agent",
        "Occupancy Agent",
        "Security Agent",
        "Cost Optimization Agent",
    }
    assert all(s["status"] == "Success" for s in res["agent_statuses"])
    assert res["total_findings"] > 0
    assert res["cross_domain_count"] >= 4

    # Verify history persisted
    hist = get_orchestration_history(limit=5)
    assert not hist.empty
    assert res["run_id"] in hist["run_id"].values


def test_cross_domain_scenarios_and_responsible_security_framing():
    orch = CrossAgentOrchestrator()
    res = orch.run_unified_analysis(persist=False)

    scenarios = [c["scenario"] for c in res["cross_domain_correlations"]]
    assert any("SCENARIO 1: ENERGY + MAINTENANCE" in s for s in scenarios)
    assert any("SCENARIO 2: ENERGY + OCCUPANCY" in s for s in scenarios)
    assert any("SCENARIO 3: MAINTENANCE + OCCUPANCY" in s for s in scenarios)
    assert any("SCENARIO 4: SECURITY + OCCUPANCY" in s for s in scenarios)
    assert any("SCENARIO 5: ALL DOMAINS SUMMARY" in s for s in scenarios)

    sec_corr = next(c for c in res["cross_domain_correlations"] if "SECURITY" in c["scenario"])
    assert "human security" in sec_corr["recommended_action"].lower()
    assert "does not automatically declare" in sec_corr["recommended_action"].lower()


def test_orchestrator_graceful_agent_failure_handling():
    def failing_security_agent():
        raise RuntimeError("Simulated security feed timeout")

    orch = CrossAgentOrchestrator(security_runner=failing_security_agent)
    res = orch.run_unified_analysis(persist=False)

    assert "Partial" in res["overall_status"]
    sec_status = next(s for s in res["agent_statuses"] if s["agent"] == "Security Agent")
    assert sec_status["status"] == "Failed"
    assert "Simulated security feed timeout" in sec_status["error"]

    # Other 4 agents still succeeded
    other_statuses = [s for s in res["agent_statuses"] if s["agent"] != "Security Agent"]
    assert all(s["status"] == "Success" for s in other_statuses)
    assert res["total_findings"] > 0


@pytest.mark.parametrize("report_type", REPORT_TYPES)
def test_all_seven_facility_pdf_reports(report_type):
    pdf_bytes = generate_facility_intelligence_pdf(
        report_type=report_type,
        building_filter="All Buildings",
        domain_filter="All Domains",
        priority_filter="All Priorities",
        persist_metadata=True
    )
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 2000


def test_invalid_report_type_rejected():
    with pytest.raises(ValueError):
        generate_facility_intelligence_pdf(report_type="Nonexistent Report")


def test_report_history_and_milestone4_csv_exports():
    hist = get_report_history(limit=10)
    assert not hist.empty

    for dtype in ["cost_recommendations", "orchestration_runs", "financial_assumptions", "executive_reports", "energy"]:
        csv_bytes = get_csv_export_bytes(dtype)
        assert len(csv_bytes) > 10
