"""
Unit Tests for Milestone 4 Cost Optimization & Financial Intelligence.
Verifies cost calculation accuracy, tariff configuration & validation,
monthly/annual savings, payback periods, Cost Optimization Agent recommendations,
and SQLite persistence.
"""

import pytest
from modules.cost_optimization import (
    DEFAULT_ASSUMPTIONS,
    calculate_energy_cost,
    calculate_water_cost,
    calculate_annual_savings,
    calculate_payback_months,
    validate_financial_assumptions,
    get_financial_assumptions,
    update_financial_assumptions,
    load_cost_recommendations,
    update_cost_recommendation_status,
    CostOptimizationAgent,
)


@pytest.fixture(autouse=True)
def restore_default_assumptions():
    """Ensure financial_assumptions row in SQLite is restored after each test."""
    original = get_financial_assumptions()
    yield
    update_financial_assumptions(original)


def test_cost_calculation_accuracy():
    assert calculate_energy_cost(1000.0, 8.50) == 8500.0
    assert calculate_energy_cost(0.0, 8.50) == 0.0
    assert calculate_water_cost(5000.0, 65.0) == 325.0  # 5 kL * 65 INR/kL

    with pytest.raises(ValueError):
        calculate_energy_cost(-10.0, 8.50)
    with pytest.raises(ValueError):
        calculate_water_cost(100.0, -5.0)


def test_monthly_and_annual_savings_calculations():
    assert calculate_annual_savings(10000.0) == 120000.0
    assert calculate_annual_savings(0.0) == 0.0
    assert calculate_annual_savings(-500.0) == 0.0


def test_payback_period_calculations():
    assert calculate_payback_months(30000.0, 10000.0) == 3.0
    assert calculate_payback_months(0.0, 5000.0) == 0.0
    assert calculate_payback_months(15000.0, 0.0) is None

    with pytest.raises(ValueError):
        calculate_payback_months(-100.0, 1000.0)


def test_tariff_configuration_and_validation():
    updated = update_financial_assumptions({
        "electricity_tariff_inr": 10.25,
        "work_start_hour": 9,
        "work_end_hour": 18,
    })
    assert updated["electricity_tariff_inr"] == 10.25
    assert updated["work_start_hour"] == 9
    assert updated["work_end_hour"] == 18

    persisted = get_financial_assumptions()
    assert persisted["electricity_tariff_inr"] == 10.25

    with pytest.raises(ValueError):
        validate_financial_assumptions({"electricity_tariff_inr": -2.0})
    with pytest.raises(ValueError):
        validate_financial_assumptions({"work_start_hour": 20, "work_end_hour": 8})


def test_cost_optimization_agent_and_tariff_sensitivity():
    agent_low = CostOptimizationAgent(assumptions={**DEFAULT_ASSUMPTIONS, "electricity_tariff_inr": 6.0})
    recs_low = agent_low.generate_cost_recommendations(persist=False)

    agent_high = CostOptimizationAgent(assumptions={**DEFAULT_ASSUMPTIONS, "electricity_tariff_inr": 12.0})
    recs_high = agent_high.generate_cost_recommendations(persist=False)

    assert len(recs_low) > 0
    assert len(recs_high) == len(recs_low)

    # Energy domain savings must double when tariff doubles from 6 to 12
    e_low = next(r for r in recs_low if r["domain"] == "Energy")
    e_high = next(r for r in recs_high if r["domain"] == "Energy")
    assert pytest.approx(e_high["estimated_monthly_savings"], rel=0.01) == e_low["estimated_monthly_savings"] * 2.0

    # Required fields verification
    required_keys = [
        "recommendation_id", "affected_target", "domain", "problem_identified",
        "supporting_evidence", "recommended_action", "estimated_implementation_cost",
        "estimated_monthly_savings", "estimated_annual_savings", "estimated_payback_months",
        "priority", "confidence_level", "assumptions_used", "is_simulated_estimate"
    ]
    for rec in recs_high:
        for k in required_keys:
            assert k in rec
        assert rec["is_simulated_estimate"] is True
        assert "SIMULATED" in rec["assumptions_used"]


def test_cost_recommendation_prioritization_and_persistence():
    agent = CostOptimizationAgent(assumptions=DEFAULT_ASSUMPTIONS)
    recs = agent.generate_cost_recommendations(persist=True)
    assert len(recs) > 0

    prio_rank = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    ranks = [prio_rank[r["priority"]] for r in recs]
    assert ranks == sorted(ranks)

    df = load_cost_recommendations()
    assert not df.empty
    first_id = df.iloc[0]["recommendation_id"]

    assert update_cost_recommendation_status(first_id, "Approved") is True
    updated_df = load_cost_recommendations()
    matched = updated_df[updated_df["recommendation_id"] == first_id].iloc[0]
    assert matched["status"] == "Approved"

    with pytest.raises(ValueError):
        update_cost_recommendation_status(first_id, "InvalidStatus")
