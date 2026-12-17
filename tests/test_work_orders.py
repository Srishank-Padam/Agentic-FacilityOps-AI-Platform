"""Unit tests for Work Orders lifecycle and Alert management."""
import pytest
from modules.work_order_manager import (
    get_all_work_orders, get_work_order_by_id, create_work_order,
    update_work_order, get_work_order_stats
)
from modules.alert_manager import (
    get_all_alerts, create_alert, acknowledge_alert, resolve_alert, get_alert_stats
)


def test_work_order_lifecycle():
    # 1. Create
    wo_id = create_work_order({
        "asset_id": "HVAC-001",
        "equipment_name": "Air Conditioning Unit 1",
        "reported_issue": "Test abnormal noise in condenser fan",
        "priority": "High",
        "assigned_technician": "Test Technician",
        "status": "Open",
        "resolution_notes": ""
    })
    assert wo_id.startswith("WO-")

    # 2. Retrieve
    wo = get_work_order_by_id(wo_id)
    assert wo is not None
    assert wo["reported_issue"] == "Test abnormal noise in condenser fan"
    assert wo["status"] == "Open"

    # 3. Update status to In Progress
    upd = update_work_order(wo_id, {
        "status": "In Progress",
        "assigned_technician": "Lead HVAC Specialist",
        "resolution_notes": "Bearings lubricated. Testing under load."
    })
    assert upd is True
    wo_upd = get_work_order_by_id(wo_id)
    assert wo_upd["status"] == "In Progress"
    assert wo_upd["assigned_technician"] == "Lead HVAC Specialist"

    # 4. Complete
    upd2 = update_work_order(wo_id, {
        "status": "Completed",
        "resolution_notes": "Completed and signed off."
    })
    assert upd2 is True
    assert get_work_order_by_id(wo_id)["status"] == "Completed"


def test_work_order_stats():
    stats = get_work_order_stats()
    assert stats["total"] >= 1
    assert "open" in stats
    assert "completed" in stats


def test_alert_lifecycle():
    alt_id = create_alert(
        asset_id="HVAC-001",
        category="Vibration Anomaly",
        severity="High",
        description="Vibration exceeded threshold test",
        recommended_action="Inspect bearing assembly"
    )
    assert alt_id.startswith("ALT-")

    # Acknowledge
    ack = acknowledge_alert(alt_id)
    assert ack is True

    # Resolve
    res = resolve_alert(alt_id)
    assert res is True

    alerts_df = get_all_alerts(status="Resolved")
    assert not alerts_df[alerts_df["alert_id"] == alt_id].empty
