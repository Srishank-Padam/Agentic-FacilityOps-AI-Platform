"""
Unit Tests for Milestone 3 Security Alerts & Investigation Lifecycle.
Verifies alert creation, 5-stage status transitions, officer assignment, and audit logs.
"""

import pytest
from modules.security_alert_manager import (
    create_security_alert,
    get_security_alerts,
    get_security_alert_by_id,
    update_security_alert_status,
    add_investigation_note,
    get_investigations_for_alert,
    get_security_alert_stats
)


def test_security_alert_creation_and_retrieval():
    alert_id = create_security_alert({
        "alert_type": "Restricted Zone Attempt",
        "severity": "High",
        "building": "Infosys Tower C",
        "floor": "Floor 4",
        "zone": "Power Substation & Electrical Switchgear (Restricted)",
        "credential_ref": "VIS-TEST-01",
        "description": "Test visitor attempt at substation",
        "recommended_action": "Verify visitor pass"
    })
    assert alert_id.startswith("ALT-SEC-")

    alert = get_security_alert_by_id(alert_id)
    assert alert is not None
    assert alert["status"] == "New"
    assert alert["severity"] == "High"


def test_security_alert_status_transitions():
    alert_id = create_security_alert({
        "alert_type": "Forced Open Door",
        "severity": "Critical",
        "building": "Infosys Tower A",
        "floor": "Ground Floor",
        "zone": "Main Welcome Lobby",
        "credential_ref": "UNAUTHORIZED_ALARM",
        "description": "Perimeter door test alarm",
        "recommended_action": "Dispatch patrol"
    })

    # Acknowledge & Assign
    update_security_alert_status(alert_id, "Acknowledged", "Officer Test", "Alarm acknowledged by desk.")
    a1 = get_security_alert_by_id(alert_id)
    assert a1["status"] == "Acknowledged"
    assert a1["assigned_officer"] == "Officer Test"

    # Under Investigation
    update_security_alert_status(alert_id, "Under Investigation", "Officer Test", "Patrol en route.")
    a2 = get_security_alert_by_id(alert_id)
    assert a2["status"] == "Under Investigation"

    # Resolve
    update_security_alert_status(alert_id, "Resolved", "Officer Test", "Perimeter clear, latch secured.")
    a3 = get_security_alert_by_id(alert_id)
    assert a3["status"] == "Resolved"
    assert a3["resolved_at"] is not None

    # Check investigation audit trail
    invs = get_investigations_for_alert(alert_id)
    assert len(invs) >= 3


def test_security_alert_stats():
    stats = get_security_alert_stats()
    assert "total_alerts" in stats
    assert "active_alerts" in stats
    assert stats["total_alerts"] >= 0
