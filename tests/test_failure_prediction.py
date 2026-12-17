"""Unit tests for ML Failure Prediction and risk classification."""
import pytest
from modules.failure_prediction import (
    predict_equipment_failure_risk, get_risk_category,
    train_ai4i_benchmark_model
)


def test_nominal_risk_score():
    res = predict_equipment_failure_risk(
        asset_id="HVAC-001",
        category="HVAC",
        temp_c=22.0,
        vib_mm_s=2.0,
        pres_bar=14.5,
        curr_a=22.0,
        volt_v=415.0,
        operating_hours=2000.0,
        rpm=1450.0,
        energy_kwh=16.0
    )
    assert res["failure_risk_score"] <= 30.0
    assert res["risk_category"] == "Low Risk"


def test_high_failure_risk_score():
    res = predict_equipment_failure_risk(
        asset_id="HVAC-002",
        category="HVAC",
        temp_c=36.0,   # High thermal stress
        vib_mm_s=5.0,  # Critical vibration
        pres_bar=14.0,
        curr_a=34.0,   # Severe electrical overload
        volt_v=415.0,
        operating_hours=7500.0,
        rpm=1450.0,
        energy_kwh=24.0
    )
    assert res["failure_risk_score"] >= 61.0
    assert res["risk_category"] in ["High Risk", "Critical Risk"]
    assert len(res["primary_contributing_factors"]) > 0


def test_risk_category_mapping():
    assert get_risk_category(20.0) == "Low Risk"
    assert get_risk_category(45.0) == "Medium Risk"
    assert get_risk_category(70.0) == "High Risk"
    assert get_risk_category(90.0) == "Critical Risk"


def test_ai4i_model_metrics():
    metrics = train_ai4i_benchmark_model(force_retrain=False)
    assert metrics["accuracy"] >= 90.0
    assert metrics["f1_score"] >= 70.0
    assert metrics["roc_auc"] >= 0.90
    assert "confusion_matrix" in metrics
    assert "feature_importance" in metrics
