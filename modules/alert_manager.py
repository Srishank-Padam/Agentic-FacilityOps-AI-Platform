"""
Alert and Notification Management Module.
Detects critical operating anomalies, generates standardized alerts,
supports user acknowledgement and resolution workflows, and links directly to work orders.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
from database.database import get_connection


def get_all_alerts(status: Optional[str] = None, severity: Optional[str] = None) -> pd.DataFrame:
    """Retrieve alerts from SQLite with filtering."""
    conn = get_connection()
    query = "SELECT * FROM alerts WHERE 1=1"
    params = []

    if status and status != "All Statuses":
        query += " AND status = ?"
        params.append(status)

    if severity and severity != "All Severities":
        query += " AND severity = ?"
        params.append(severity)

    query += " ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END, timestamp DESC;"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def create_alert(
    asset_id: str,
    category: str,
    severity: str,
    description: str,
    recommended_action: str
) -> str:
    """Generate and insert a new alert into SQLite."""
    conn = get_connection()
    cursor = conn.cursor()

    year_prefix = datetime.now().strftime("%Y")
    cursor.execute("SELECT COUNT(*) FROM alerts WHERE alert_id LIKE ?;", (f"ALT-{year_prefix}-%",))
    count = cursor.fetchone()[0] + 1
    alert_id = f"ALT-{year_prefix}-{count:03d}"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO alerts (
        alert_id, asset_id, category, severity, timestamp,
        description, recommended_action, status
    ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Active');
    """, (alert_id, asset_id, category, severity, now_str, description, recommended_action))

    conn.commit()
    conn.close()
    return alert_id


def acknowledge_alert(alert_id: str) -> bool:
    """Set alert status to Acknowledged."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE alerts SET status = 'Acknowledged' WHERE alert_id = ? AND status = 'Active';", (alert_id,))
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    return success


def resolve_alert(alert_id: str) -> bool:
    """Set alert status to Resolved and record timestamp."""
    conn = get_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("UPDATE alerts SET status = 'Resolved', resolved_at = ? WHERE alert_id = ?;", (now_str, alert_id))
    conn.commit()
    success = cursor.rowcount > 0
    conn.close()
    return success


def get_alert_stats() -> Dict[str, Any]:
    """Retrieve alert status and severity metrics."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM alerts;")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT status, COUNT(*) FROM alerts GROUP BY status;")
    status_counts = dict(cursor.fetchall())

    cursor.execute("SELECT severity, COUNT(*) FROM alerts WHERE status != 'Resolved' GROUP BY severity;")
    active_severity_counts = dict(cursor.fetchall())

    conn.close()
    return {
        "total": total,
        "active": status_counts.get("Active", 0),
        "acknowledged": status_counts.get("Acknowledged", 0),
        "resolved": status_counts.get("Resolved", 0),
        "critical_active": active_severity_counts.get("Critical", 0),
        "high_active": active_severity_counts.get("High", 0)
    }
