"""Unit tests for sensor telemetry validation engine."""
import pytest
import pandas as pd
from modules.data_validation import validate_telemetry_dataframe, REQUIRED_TELEMETRY_FIELDS


def test_valid_telemetry_passes():
    valid_data = pd.DataFrame([{
        "timestamp": "2026-11-22 10:00:00",
        "asset_id": "HVAC-001",
        "temperature_c": 22.5,
        "vibration_mm_s": 2.1,
        "pressure_bar": 14.5,
        "current_a": 22.0,
        "voltage_v": 415.0,
        "operating_hours": 4200.0,
        "rpm": 1450.0,
        "energy_kwh": 16.5
    }])
    clean_df, invalid_df, summary = validate_telemetry_dataframe(valid_data, check_registered_assets=True)
    assert len(clean_df) == 1
    assert len(invalid_df) == 0
    assert summary["status"] == "success"


def test_missing_required_column():
    incomplete_data = pd.DataFrame([{
        "timestamp": "2026-11-22 10:00:00",
        "asset_id": "HVAC-001",
        "temperature_c": 22.5
        # missing vibration, pressure, current, etc.
    }])
    clean_df, invalid_df, summary = validate_telemetry_dataframe(incomplete_data)
    assert len(clean_df) == 0
    assert len(summary["missing_columns"]) > 0


def test_out_of_bounds_rejection():
    oob_data = pd.DataFrame([{
        "timestamp": "2026-11-22 10:00:00",
        "asset_id": "HVAC-001",
        "temperature_c": 999.0,  # Physically impossible (>180 C)
        "vibration_mm_s": 2.1,
        "pressure_bar": 14.5,
        "current_a": 22.0,
        "voltage_v": 415.0,
        "operating_hours": 4200.0,
        "rpm": 1450.0,
        "energy_kwh": 16.5
    }])
    clean_df, invalid_df, summary = validate_telemetry_dataframe(oob_data)
    assert len(clean_df) == 0
    assert len(invalid_df) == 1
    assert summary["out_of_bounds_count"] >= 1


def test_duplicate_telemetry_removal():
    dup_data = pd.DataFrame([
        {
            "timestamp": "2026-11-22 10:00:00",
            "asset_id": "HVAC-001",
            "temperature_c": 22.5,
            "vibration_mm_s": 2.1,
            "pressure_bar": 14.5,
            "current_a": 22.0,
            "voltage_v": 415.0,
            "operating_hours": 4200.0,
            "rpm": 1450.0,
            "energy_kwh": 16.5
        },
        {
            "timestamp": "2026-11-22 10:00:00",  # Duplicate timestamp for same asset
            "asset_id": "HVAC-001",
            "temperature_c": 22.8,
            "vibration_mm_s": 2.2,
            "pressure_bar": 14.5,
            "current_a": 22.1,
            "voltage_v": 415.0,
            "operating_hours": 4200.0,
            "rpm": 1450.0,
            "energy_kwh": 16.5
        }
    ])
    clean_df, invalid_df, summary = validate_telemetry_dataframe(dup_data)
    assert len(clean_df) == 1
    assert summary["duplicates_removed"] == 1
