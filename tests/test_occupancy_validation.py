"""
Unit Tests for Milestone 3 Occupancy & Access Event Validation.
Verifies schema compliance, privacy preservation, boundary limits, and duplicate detection.
"""

import pytest
import pandas as pd
from modules.occupancy_validation import (
    validate_occupancy_dataframe,
    validate_access_events_dataframe,
    REQUIRED_OCCUPANCY_FIELDS,
    REQUIRED_ACCESS_EVENT_FIELDS
)


def test_validate_occupancy_valid_data():
    sample = pd.DataFrame([{
        "timestamp": "2026-11-20 10:00:00",
        "building": "Infosys Tower A",
        "floor": "Floor 2",
        "zone": "Office Area A (Workstations)",
        "occupancy_count": 85,
        "capacity": 150,
        "occupancy_source": "Simulated Sensor"
    }])
    valid_df, invalid_df, summary = validate_occupancy_dataframe(sample)
    assert len(valid_df) == 1
    assert len(invalid_df) == 0
    assert summary["valid_records"] == 1


def test_validate_occupancy_missing_columns():
    bad_df = pd.DataFrame([{"timestamp": "2026-11-20 10:00:00", "occupancy_count": 50}])
    valid_df, invalid_df, summary = validate_occupancy_dataframe(bad_df)
    assert summary["status"] == "error"
    assert len(summary["missing_columns"]) > 0


def test_validate_occupancy_negative_count():
    bad_df = pd.DataFrame([{
        "timestamp": "2026-11-20 10:00:00",
        "building": "Infosys Tower A",
        "floor": "Floor 2",
        "zone": "Office Area A",
        "occupancy_count": -15,
        "capacity": 150,
        "occupancy_source": "Sensor"
    }])
    valid_df, invalid_df, summary = validate_occupancy_dataframe(bad_df)
    assert len(valid_df) == 0
    assert len(invalid_df) == 1


def test_validate_occupancy_duplicates():
    dup_df = pd.DataFrame([
        {
            "timestamp": "2026-11-20 10:00:00",
            "building": "Infosys Tower A",
            "floor": "Floor 2",
            "zone": "Office Area A",
            "occupancy_count": 50,
            "capacity": 100,
            "occupancy_source": "Sensor"
        },
        {
            "timestamp": "2026-11-20 10:00:00",
            "building": "Infosys Tower A",
            "floor": "Floor 2",
            "zone": "Office Area A",
            "occupancy_count": 55,
            "capacity": 100,
            "occupancy_source": "Sensor"
        }
    ])
    valid_df, invalid_df, summary = validate_occupancy_dataframe(dup_df)
    assert len(valid_df) == 1
    assert summary["duplicates_removed"] == 1


def test_validate_access_events_valid():
    sample_evt = pd.DataFrame([{
        "event_id": "EVT-TEST-001",
        "timestamp": "2026-11-20 09:15:00",
        "building": "Infosys Tower B",
        "floor": "Ground Floor",
        "zone": "Main Welcome Lobby",
        "credential_ref": "USER-1025",
        "access_point": "Tower B Main Turnstile Bank 1",
        "direction": "Entry",
        "access_result": "Granted",
        "door_state": "Normal",
        "event_source": "Access Control System"
    }])
    valid_df, invalid_df, summary = validate_access_events_dataframe(sample_evt)
    assert len(valid_df) == 1
    assert summary["privacy_violations"] == 0


def test_validate_access_events_pii_rejection():
    # Attempting to ingest email or personal name in credential_ref
    bad_pii = pd.DataFrame([{
        "event_id": "EVT-TEST-BAD",
        "timestamp": "2026-11-20 09:15:00",
        "building": "Infosys Tower B",
        "floor": "Ground Floor",
        "zone": "Main Welcome Lobby",
        "credential_ref": "john.doe@infosys.com",  # Should be rejected
        "access_point": "Tower B Main Turnstile",
        "direction": "Entry",
        "access_result": "Granted",
        "door_state": "Normal",
        "event_source": "Access Control System"
    }])
    valid_df, invalid_df, summary = validate_access_events_dataframe(bad_pii)
    assert len(valid_df) == 0
    assert summary["privacy_violations"] == 1
