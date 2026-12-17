"""
Maintenance Work Order Management Module.
Facilitates full lifecycle tracking (Open, Assigned, In Progress, Completed, Cancelled),
work order generation from diagnosed faults, technician assignments, resolution notes, and SQLite persistence.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
from database.database import get_connection

WORK_ORDER_STATUSES = ["Open", "Assigned", "In Progress", "Completed", "Cancelled"]
PRIORITY_LEVELS = ["Critical", "High", "Medium", "Low"]


def get_all_work_orders(status: Optional[str] = None, priority: Optional[str] = None, search: Optional[str] = None) -> pd.DataFrame:
    """Retrieve work orders from SQLite with filtering and search."""
    conn = get_connection()
    query = "SELECT * FROM work_orders WHERE 1=1"
    params = []

    if status and status != "All Statuses":
        query += " AND status = ?"
        params.append(status)

    if priority and priority != "All Priorities":
        query += " AND priority = ?"
        params.append(priority)

    if search and search.strip():
        term = f"%{search.strip()}%"
        query += " AND (work_order_id LIKE ? OR asset_id LIKE ? OR equipment_name LIKE ? OR assigned_technician LIKE ? OR reported_issue LIKE ?)"
        params.extend([term, term, term, term, term])

    query += " ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END, creation_date DESC;"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def get_work_order_by_id(work_order_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve details for a single work order."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM work_orders WHERE work_order_id = ?", (work_order_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def create_work_order(data: Dict[str, Any]) -> str:
    """
    Generate and insert a new work order. Auto-generates ID if omitted.
    """
    conn = get_connection()
    cursor = conn.cursor()

    wo_id = data.get("work_order_id")
    if not wo_id:
        today_prefix = datetime.now().strftime("%Y")
        cursor.execute("SELECT COUNT(*) FROM work_orders WHERE work_order_id LIKE ?;", (f"WO-{today_prefix}-%",))
        count = cursor.fetchone()[0] + 1
        wo_id = f"WO-{today_prefix}-{count:03d}"

    creation_date = data.get("creation_date", datetime.now().strftime("%Y-%m-%d"))
    scheduled_date = data.get("scheduled_date", creation_date)

    cursor.execute("""
    INSERT INTO work_orders (
        work_order_id, asset_id, equipment_name, reported_issue,
        priority, assigned_technician, creation_date, scheduled_date,
        status, resolution_notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        wo_id,
        data["asset_id"],
        data["equipment_name"],
        data["reported_issue"],
        data.get("priority", "Medium"),
        data.get("assigned_technician", "Unassigned"),
        creation_date,
        scheduled_date,
        data.get("status", "Open"),
        data.get("resolution_notes", "")
    ))
    conn.commit()
    conn.close()
    return wo_id


def update_work_order(work_order_id: str, updates: Dict[str, Any]) -> bool:
    """Update fields of an existing work order."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        UPDATE work_orders SET
            assigned_technician = COALESCE(?, assigned_technician),
            scheduled_date = COALESCE(?, scheduled_date),
            status = COALESCE(?, status),
            priority = COALESCE(?, priority),
            resolution_notes = COALESCE(?, resolution_notes),
            updated_at = CURRENT_TIMESTAMP
        WHERE work_order_id = ?;
        """, (
            updates.get("assigned_technician"),
            updates.get("scheduled_date"),
            updates.get("status"),
            updates.get("priority"),
            updates.get("resolution_notes"),
            work_order_id
        ))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error updating work order {work_order_id}: {e}")
        return False
    finally:
        conn.close()


def get_work_order_stats() -> Dict[str, Any]:
    """Retrieve aggregated work order metrics for dashboard KPIs."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM work_orders;")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT status, COUNT(*) FROM work_orders GROUP BY status;")
    status_counts = dict(cursor.fetchall())

    cursor.execute("SELECT priority, COUNT(*) FROM work_orders GROUP BY priority;")
    priority_counts = dict(cursor.fetchall())

    conn.close()
    return {
        "total": total,
        "open": status_counts.get("Open", 0),
        "assigned": status_counts.get("Assigned", 0),
        "in_progress": status_counts.get("In Progress", 0),
        "completed": status_counts.get("Completed", 0),
        "cancelled": status_counts.get("Cancelled", 0),
        "active_total": status_counts.get("Open", 0) + status_counts.get("Assigned", 0) + status_counts.get("In Progress", 0),
        "critical_priority": priority_counts.get("Critical", 0),
        "high_priority": priority_counts.get("High", 0)
    }
