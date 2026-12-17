"""
Security Alert Management Lifecycle Module.
Implements the 5-stage Security Alert state machine:
  New -> Acknowledged -> Under Investigation -> Resolved -> Escalated
Provides SQLite persistence, officer assignment, investigation audit logging, and reporting.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import sqlite3
import pandas as pd

from database.database import get_connection

VALID_STATUSES = ["New", "Acknowledged", "Under Investigation", "Resolved", "Escalated"]
VALID_SEVERITIES = ["Critical", "High", "Medium", "Low"]


def get_security_alerts(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    building: Optional[str] = None,
    alert_type: Optional[str] = None
) -> pd.DataFrame:
    """Retrieve security alerts with optional filtering."""
    conn = get_connection()
    query = "SELECT * FROM security_alerts WHERE 1=1"
    params = []

    if status and status != "All":
        query += " AND status = ?"
        params.append(status)
    if severity and severity != "All":
        query += " AND severity = ?"
        params.append(severity)
    if building and building != "All Buildings":
        query += " AND building = ?"
        params.append(building)
    if alert_type and alert_type != "All Types":
        query += " AND alert_type = ?"
        params.append(alert_type)

    query += " ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END, timestamp DESC"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def get_security_alert_by_id(alert_id: str) -> Optional[Dict[str, Any]]:
    """Fetch details of a single security alert."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM security_alerts WHERE alert_id = ?;", (alert_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def create_security_alert(alert: Dict[str, Any]) -> str:
    """Insert a new security alert into SQLite."""
    conn = get_connection()
    cursor = conn.cursor()

    alert_id = alert.get("alert_id")
    if not alert_id:
        cursor.execute("SELECT COUNT(*) FROM security_alerts;")
        idx = cursor.fetchone()[0] + 1
        alert_id = f"ALT-SEC-2026-{str(idx).zfill(3)}"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO security_alerts (
        alert_id, event_id, alert_type, severity, building, floor, zone,
        credential_ref, timestamp, description, recommended_action,
        status, assigned_officer, resolved_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        alert_id,
        alert.get("event_id"),
        alert.get("alert_type", "Security Anomaly"),
        alert.get("severity", "Medium"),
        alert.get("building", "Infosys Tower A"),
        alert.get("floor", "Ground Floor"),
        alert.get("zone", "Main Welcome Lobby"),
        alert.get("credential_ref", "N/A"),
        alert.get("timestamp", now),
        alert.get("description", "Security condition detected"),
        alert.get("recommended_action", "Investigate incident"),
        alert.get("status", "New"),
        alert.get("assigned_officer", "Unassigned"),
        None
    ))

    conn.commit()
    conn.close()
    return alert_id


def add_investigation_note(alert_id: str, officer_name: str, action_taken: str, notes: str) -> bool:
    """Log an investigation note with audit timestamp."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO security_investigations (
        alert_id, officer_name, timestamp, action_taken, notes
    ) VALUES (?, ?, ?, ?, ?);
    """, (alert_id, officer_name, now, action_taken, notes))

    conn.commit()
    conn.close()
    return True


def update_security_alert_status(
    alert_id: str,
    new_status: str,
    officer_name: str,
    notes: str = ""
) -> bool:
    """
    Transition security alert to new state and log investigation audit note.
    """
    if new_status not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {new_status}. Allowed: {VALID_STATUSES}")

    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    resolved_at = now if new_status == "Resolved" else None

    if resolved_at:
        cursor.execute("""
        UPDATE security_alerts
        SET status = ?, assigned_officer = ?, resolved_at = ?
        WHERE alert_id = ?;
        """, (new_status, officer_name, resolved_at, alert_id))
    else:
        cursor.execute("""
        UPDATE security_alerts
        SET status = ?, assigned_officer = ?
        WHERE alert_id = ?;
        """, (new_status, officer_name, alert_id))

    conn.commit()
    conn.close()

    # Log transition note
    action_label = f"Status changed to '{new_status}'"
    note_text = notes if notes else f"Alert transitioned to {new_status} by {officer_name}."
    add_investigation_note(alert_id, officer_name, action_label, note_text)

    return True


def get_investigations_for_alert(alert_id: str) -> List[Dict[str, Any]]:
    """Retrieve full chronological investigation audit trail for an alert."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM security_investigations
    WHERE alert_id = ?
    ORDER BY timestamp ASC;
    """, (alert_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_security_alert_stats() -> Dict[str, Any]:
    """Calculate key security operations metrics."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM security_alerts;")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM security_alerts WHERE status = 'New';")
    new_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM security_alerts WHERE status = 'Under Investigation';")
    under_inv = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM security_alerts WHERE status = 'Escalated';")
    escalated = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM security_alerts WHERE status = 'Resolved';")
    resolved = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM security_alerts WHERE severity = 'Critical' AND status != 'Resolved';")
    critical_active = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM security_alerts WHERE severity = 'High' AND status != 'Resolved';")
    high_active = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM security_alerts WHERE status != 'Resolved';")
    active_total = cursor.fetchone()[0]

    conn.close()

    return {
        "total_alerts": total,
        "active_alerts": active_total,
        "new_alerts": new_count,
        "under_investigation": under_inv,
        "escalated_alerts": escalated,
        "resolved_alerts": resolved,
        "critical_active": critical_active,
        "high_active": high_active
    }
