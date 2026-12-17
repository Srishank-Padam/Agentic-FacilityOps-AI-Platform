"""
Asset Management Module.
Provides CRUD operations, querying, filtering, search, and statistical summaries for campus equipment.
"""

from typing import List, Dict, Any, Optional
import pandas as pd
from database.database import get_connection


def get_all_assets(building: Optional[str] = None, category: Optional[str] = None, search: Optional[str] = None) -> pd.DataFrame:
    """Retrieve assets from SQLite with optional filtering and search."""
    conn = get_connection()
    query = "SELECT * FROM assets WHERE 1=1"
    params = []

    if building and building != "All Buildings":
        query += " AND building = ?"
        params.append(building)

    if category and category != "All Categories":
        query += " AND category = ?"
        params.append(category)

    if search and search.strip():
        term = f"%{search.strip()}%"
        query += " AND (asset_id LIKE ? OR name LIKE ? OR manufacturer LIKE ? OR floor LIKE ?)"
        params.extend([term, term, term, term])

    query += " ORDER BY asset_id ASC;"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def get_asset_by_id(asset_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve details of a single asset by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM assets WHERE asset_id = ?", (asset_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def create_asset(asset_data: Dict[str, Any]) -> bool:
    """Add a new asset to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO assets (
            asset_id, name, category, building, floor, installation_date,
            manufacturer, operating_status, last_maintenance_date, next_maintenance_date,
            criticality, expected_lifespan_years
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            asset_data["asset_id"],
            asset_data["name"],
            asset_data["category"],
            asset_data["building"],
            asset_data["floor"],
            asset_data.get("installation_date"),
            asset_data.get("manufacturer"),
            asset_data.get("operating_status", "Operational"),
            asset_data.get("last_maintenance_date"),
            asset_data.get("next_maintenance_date"),
            asset_data.get("criticality", "Medium"),
            asset_data.get("expected_lifespan_years", 15)
        ))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error creating asset: {e}")
        return False
    finally:
        conn.close()


def update_asset(asset_id: str, asset_data: Dict[str, Any]) -> bool:
    """Update details of an existing asset."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        UPDATE assets SET
            name = ?,
            category = ?,
            building = ?,
            floor = ?,
            installation_date = ?,
            manufacturer = ?,
            operating_status = ?,
            last_maintenance_date = ?,
            next_maintenance_date = ?,
            criticality = ?,
            expected_lifespan_years = ?
        WHERE asset_id = ?;
        """, (
            asset_data["name"],
            asset_data["category"],
            asset_data["building"],
            asset_data["floor"],
            asset_data.get("installation_date"),
            asset_data.get("manufacturer"),
            asset_data.get("operating_status"),
            asset_data.get("last_maintenance_date"),
            asset_data.get("next_maintenance_date"),
            asset_data.get("criticality"),
            asset_data.get("expected_lifespan_years", 15),
            asset_id
        ))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error updating asset {asset_id}: {e}")
        return False
    finally:
        conn.close()


def delete_asset(asset_id: str) -> bool:
    """Delete an asset and cascade delete associated records."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM assets WHERE asset_id = ?", (asset_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error deleting asset {asset_id}: {e}")
        return False
    finally:
        conn.close()


def get_unique_buildings() -> List[str]:
    """Get list of distinct buildings from database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT building FROM assets ORDER BY building ASC;")
    buildings = [r[0] for r in cursor.fetchall() if r[0]]
    conn.close()
    return buildings


def get_unique_categories() -> List[str]:
    """Get list of distinct equipment categories."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM assets ORDER BY category ASC;")
    categories = [r[0] for r in cursor.fetchall() if r[0]]
    conn.close()
    return categories


def get_asset_stats() -> Dict[str, Any]:
    """Get fleet-level asset statistics for dashboard cards."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM assets;")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT operating_status, COUNT(*) FROM assets GROUP BY operating_status;")
    status_counts = dict(cursor.fetchall())

    cursor.execute("SELECT criticality, COUNT(*) FROM assets GROUP BY criticality;")
    crit_counts = dict(cursor.fetchall())

    cursor.execute("SELECT category, COUNT(*) FROM assets GROUP BY category;")
    cat_counts = dict(cursor.fetchall())

    cursor.execute("SELECT building, COUNT(*) FROM assets GROUP BY building;")
    bldg_counts = dict(cursor.fetchall())

    conn.close()
    return {
        "total_assets": total,
        "operational": status_counts.get("Operational", 0),
        "degraded": status_counts.get("Degraded", 0),
        "under_maintenance": status_counts.get("Under Maintenance", 0),
        "offline": status_counts.get("Offline", 0),
        "critical_count": crit_counts.get("Critical", 0),
        "high_criticality_count": crit_counts.get("High", 0),
        "status_distribution": status_counts,
        "criticality_distribution": crit_counts,
        "category_distribution": cat_counts,
        "building_distribution": bldg_counts,
    }
