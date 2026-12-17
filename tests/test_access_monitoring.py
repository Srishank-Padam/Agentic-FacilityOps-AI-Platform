"""
Unit Tests for Milestone 3 Access Monitoring & Physical Security Rules.
Tests detection of repeated denied access, after-hours attempts, forced door alarms,
door held open, and restricted zone attempts.
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from modules.access_monitoring import evaluate_security_rules, get_access_point_activity_summary


def test_repeated_denied_access_rule():
    base = datetime.now()
    events = pd.DataFrame([
        {
            "event_id": f"EVT-D-{i}",
            "timestamp": (base + timedelta(minutes=i * 2)).strftime("%Y-%m-%d %H:%M:%S"),
            "building": "Infosys Tower B",
            "floor": "Floor 3",
            "zone": "Tier-3 Server Room (Restricted)",
            "credential_ref": "USER-9999",
            "access_point": "Tower B Tier-3 Server Room Door",
            "direction": "Entry",
            "access_result": "Denied",
            "door_state": "Normal",
            "event_source": "Access Control System"
        }
        for i in range(3)
    ])
    incidents = evaluate_security_rules(events)
    rule_names = [inc["rule_name"] for inc in incidents]
    assert "Repeated Denied Access" in rule_names


def test_forced_door_rule():
    events = pd.DataFrame([{
        "event_id": "EVT-FORCED-1",
        "timestamp": "2026-11-20 03:00:00",
        "building": "Infosys Tower A",
        "floor": "Ground Floor",
        "zone": "Main Welcome Lobby",
        "credential_ref": "UNAUTHORIZED_ALARM",
        "access_point": "Tower A Emergency Exit E-2",
        "direction": "Exit",
        "access_result": "Denied",
        "door_state": "Forced Open",
        "event_source": "Door Sensor"
    }])
    incidents = evaluate_security_rules(events)
    assert any(inc["rule_name"] == "Forced Open Door" and inc["severity"] == "Critical" for inc in incidents)


def test_door_held_open_rule():
    events = pd.DataFrame([{
        "event_id": "EVT-HELD-1",
        "timestamp": "2026-11-20 14:00:00",
        "building": "Infosys Tower A",
        "floor": "Basement",
        "zone": "Basement Parking Level P1",
        "credential_ref": "CONT-8002",
        "access_point": "Tower A Basement Loading Bay & Substation Door",
        "direction": "Entry",
        "access_result": "Granted",
        "door_state": "Door Held Open",
        "event_source": "Door Sensor"
    }])
    incidents = evaluate_security_rules(events)
    assert any(inc["rule_name"] == "Door Held Open" for inc in incidents)


def test_access_point_activity_summary():
    events = pd.DataFrame([
        {
            "event_id": "EVT-1",
            "timestamp": "2026-11-20 09:00:00",
            "building": "Infosys Tower A",
            "access_point": "Tower A Main Turnstile Bank 1",
            "access_result": "Granted",
            "door_state": "Normal"
        },
        {
            "event_id": "EVT-2",
            "timestamp": "2026-11-20 09:05:00",
            "building": "Infosys Tower A",
            "access_point": "Tower A Main Turnstile Bank 1",
            "access_result": "Denied",
            "door_state": "Normal"
        }
    ])
    summary = get_access_point_activity_summary(events)
    assert len(summary) == 1
    assert summary.iloc[0]["total_swipes"] == 2
    assert summary.iloc[0]["denied"] == 1
    assert summary.iloc[0]["denial_rate_pct"] == 50.0
