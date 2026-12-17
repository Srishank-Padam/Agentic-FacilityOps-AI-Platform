"""Unit tests for equipment health scoring engine."""
import pytest
from modules.equipment_health import (
    calculate_equipment_health, get_health_category,
    get_latest_fleet_health
)


def test_nominal_health_score():
    # Nominal HVAC reading
    res = calculate_equipment_health(
        category="HVAC",
        temp_c=22.0,
        vib_mm_s=2.1,
        pres_bar=14.5,
        curr_a=22.0,
        volt_v=415.0,
        operating_hours=3000.0
    )
    assert res["health_score"] >= 95.0
    assert res["health_category"] == "Healthy"
    assert len(res["deductions"]) == 0


def test_vibration_critical_deduction():
    # Severe vibration on HVAC
    res = calculate_equipment_health(
        category="HVAC",
        temp_c=22.0,
        vib_mm_s=5.2,  # Exceeds critical threshold 4.8
        pres_bar=14.5,
        curr_a=22.0,
        volt_v=415.0,
        operating_hours=3000.0
    )
    assert res["health_score"] < 75.0
    assert any(d["parameter"] == "Vibration" for d in res["deductions"])


def test_multi_parameter_critical_health():
    # Extreme degradation
    res = calculate_equipment_health(
        category="Water Pump",
        temp_c=62.0,   # Overheating
        vib_mm_s=5.5,  # High vibration
        pres_bar=2.1,  # Suction pressure loss
        curr_a=26.0,   # High motor current
        volt_v=415.0,
        operating_hours=8000.0
    )
    assert res["health_score"] < 50.0
    assert res["health_category"] == "Critical"


def test_category_thresholds():
    assert get_health_category(95.0) == "Healthy"
    assert get_health_category(82.0) == "Good"
    assert get_health_category(65.0) == "Warning"
    assert get_health_category(40.0) == "Critical"


def test_get_latest_fleet_health():
    fleet_df = get_latest_fleet_health()
    assert not fleet_df.empty
    assert "health_score" in fleet_df.columns
    assert "health_category" in fleet_df.columns
    assert (fleet_df["health_score"] >= 0).all()
    assert (fleet_df["health_score"] <= 100).all()
