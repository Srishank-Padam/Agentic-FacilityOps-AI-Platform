"""Unit tests for Fault Detection & Diagnosis (FDD) physics signature matching."""
import pytest
from modules.fault_diagnosis import diagnose_asset_faults, get_fleet_active_diagnoses


def test_hvac_bearing_wear_diagnosis():
    telemetry = {
        "temperature_c": 32.0,
        "vibration_mm_s": 4.5,
        "pressure_bar": 14.0,
        "current_a": 29.0,
        "voltage_v": 415.0,
        "operating_hours": 6000.0,
        "energy_kwh": 22.0
    }
    diagnoses = diagnose_asset_faults("HVAC-002", "HVAC", telemetry)
    assert len(diagnoses) > 0
    d = diagnoses[0]
    assert "Bearing" in d["condition"]
    assert d["severity"] in ["High", "Critical"]
    assert "Suspected Fault" in d["diagnostic_status"]
    assert len(d["possible_causes"]) >= 2
    assert "investigation" in d["recommended_investigation"].lower() or "fft" in d["recommended_investigation"].lower()


def test_pump_cavitation_diagnosis():
    telemetry = {
        "temperature_c": 42.0,
        "vibration_mm_s": 3.8,
        "pressure_bar": 2.4,  # Severe suction pressure drop
        "current_a": 16.0,
        "voltage_v": 415.0,
        "operating_hours": 4000.0,
        "energy_kwh": 10.0
    }
    diagnoses = diagnose_asset_faults("PUMP-002", "Water Pump", telemetry)
    assert len(diagnoses) > 0
    d = diagnoses[0]
    assert "Cavitation" in d["condition"]
    assert d["severity"] in ["High", "Critical"]


def test_fleet_active_diagnoses():
    findings = get_fleet_active_diagnoses()
    assert isinstance(findings, list)
    # The seeded simulated data deliberately introduces anomalies
    assert len(findings) >= 1
