"""
SQLite Persistent Storage Layer for Predictive Maintenance & Asset Intelligence.
Supports thread-safe operations, schema migration, seed data initialization,
and comprehensive query helpers for assets, telemetry, predictions, work orders, and alerts.
"""

import sqlite3
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

DB_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = Path(os.environ.get("FACILITYOPS_DB_PATH", str(DB_DIR / "facilityops_maintenance.db")))


def get_connection():
    """Get a connection to the SQLite database with Row factory."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Create all required tables if they do not exist and seed initial data."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Assets Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS assets (
        asset_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        building TEXT NOT NULL,
        floor TEXT NOT NULL,
        installation_date TEXT,
        manufacturer TEXT,
        operating_status TEXT DEFAULT 'Operational',
        last_maintenance_date TEXT,
        next_maintenance_date TEXT,
        criticality TEXT DEFAULT 'Medium',
        expected_lifespan_years INTEGER DEFAULT 15,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Sensor Readings (Telemetry) Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sensor_readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        asset_id TEXT NOT NULL,
        temperature_c REAL NOT NULL,
        vibration_mm_s REAL NOT NULL,
        pressure_bar REAL NOT NULL,
        current_a REAL NOT NULL,
        voltage_v REAL NOT NULL,
        operating_hours REAL NOT NULL,
        rpm REAL NOT NULL,
        energy_kwh REAL NOT NULL,
        is_simulated INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_telemetry_asset_time ON sensor_readings(asset_id, timestamp);")

    # 3. Failure Predictions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS failure_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_id TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        failure_risk_score REAL NOT NULL,
        risk_category TEXT NOT NULL,
        primary_contributing_factors TEXT,
        anomaly_score REAL,
        model_version TEXT DEFAULT 'RandomForest-AI4I-v1.0',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
    );
    """)

    # 4. Maintenance Work Orders Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS work_orders (
        work_order_id TEXT PRIMARY KEY,
        asset_id TEXT NOT NULL,
        equipment_name TEXT NOT NULL,
        reported_issue TEXT NOT NULL,
        priority TEXT NOT NULL,
        assigned_technician TEXT NOT NULL,
        creation_date TEXT NOT NULL,
        scheduled_date TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Open',
        resolution_notes TEXT DEFAULT '',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
    );
    """)

    # 5. Alerts Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        alert_id TEXT PRIMARY KEY,
        asset_id TEXT NOT NULL,
        category TEXT NOT NULL,
        severity TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        description TEXT NOT NULL,
        recommended_action TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Active',
        resolved_at TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
    );
    """)

    # 6. Maintenance History Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS maintenance_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_id TEXT NOT NULL,
        service_date TEXT NOT NULL,
        service_type TEXT NOT NULL,
        technician TEXT,
        cost_inr REAL,
        description TEXT,
        FOREIGN KEY (asset_id) REFERENCES assets(asset_id) ON DELETE CASCADE
    );
    """)

    # =========================================================
    # MILESTONE 3: OCCUPANCY & SECURITY INTELLIGENCE TABLES
    # =========================================================

    # 7. Occupancy Telemetry & Capacity Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS occupancy_readings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        building TEXT NOT NULL,
        floor TEXT NOT NULL,
        zone TEXT NOT NULL,
        occupancy_count INTEGER NOT NULL,
        capacity INTEGER NOT NULL,
        occupancy_source TEXT DEFAULT 'Simulated Sensor',
        is_simulated INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_occ_time_zone ON occupancy_readings(building, floor, zone, timestamp);")

    # 8. Physical Access & Door Telemetry Events Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS access_events (
        event_id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        building TEXT NOT NULL,
        floor TEXT NOT NULL,
        zone TEXT NOT NULL,
        credential_ref TEXT NOT NULL,
        access_point TEXT NOT NULL,
        direction TEXT NOT NULL,
        access_result TEXT NOT NULL,
        door_state TEXT NOT NULL,
        event_source TEXT DEFAULT 'Access Control System',
        is_simulated INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_access_events_time ON access_events(building, zone, timestamp);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_access_cred_time ON access_events(credential_ref, timestamp);")

    # 9. Campus Security Alerts Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS security_alerts (
        alert_id TEXT PRIMARY KEY,
        event_id TEXT,
        alert_type TEXT NOT NULL,
        severity TEXT NOT NULL,
        building TEXT NOT NULL,
        floor TEXT NOT NULL,
        zone TEXT NOT NULL,
        credential_ref TEXT,
        timestamp TEXT NOT NULL,
        description TEXT NOT NULL,
        recommended_action TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'New',
        assigned_officer TEXT DEFAULT 'Unassigned',
        resolved_at TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sec_alerts_status ON security_alerts(status, severity);")

    # 10. Security Investigation & Audit Trail Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS security_investigations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alert_id TEXT NOT NULL,
        officer_name TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        action_taken TEXT NOT NULL,
        notes TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (alert_id) REFERENCES security_alerts(alert_id) ON DELETE CASCADE
    );
    """)

    # =========================================================
    # MILESTONE 4: COST OPTIMIZATION, ORCHESTRATION & REPORTING
    # =========================================================

    # 11. Configurable Financial & Operational Assumptions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS financial_assumptions (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        electricity_tariff_inr REAL NOT NULL DEFAULT 8.50,
        water_tariff_per_kl_inr REAL NOT NULL DEFAULT 65.0,
        preventive_maintenance_cost_inr REAL NOT NULL DEFAULT 15000.0,
        emergency_breakdown_cost_inr REAL NOT NULL DEFAULT 85000.0,
        security_monitoring_hourly_cost_inr REAL NOT NULL DEFAULT 450.0,
        work_start_hour INTEGER NOT NULL DEFAULT 8,
        work_end_hour INTEGER NOT NULL DEFAULT 19,
        hvac_setback_savings_pct REAL NOT NULL DEFAULT 22.0,
        after_hours_lighting_waste_pct REAL NOT NULL DEFAULT 18.0,
        updated_at TEXT NOT NULL
    );
    """)

    # 12. Cost Optimization Recommendations Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cost_recommendations (
        recommendation_id TEXT PRIMARY KEY,
        affected_target TEXT NOT NULL,
        domain TEXT NOT NULL,
        problem_identified TEXT NOT NULL,
        supporting_evidence TEXT NOT NULL,
        recommended_action TEXT NOT NULL,
        estimated_implementation_cost REAL NOT NULL,
        estimated_monthly_savings REAL NOT NULL,
        estimated_annual_savings REAL NOT NULL,
        estimated_payback_months REAL,
        priority TEXT NOT NULL,
        confidence_level TEXT NOT NULL,
        assumptions_used TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Recommended',
        is_simulated_estimate INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cost_rec_domain_prio ON cost_recommendations(domain, priority);")

    # 13. Cross-Agent Orchestration Execution History Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orchestration_runs (
        run_id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        overall_status TEXT NOT NULL,
        agents_executed TEXT NOT NULL,
        total_findings INTEGER NOT NULL,
        cross_domain_correlations INTEGER NOT NULL,
        estimated_monthly_savings REAL NOT NULL,
        estimated_annual_savings REAL NOT NULL,
        summary_json TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_orch_runs_time ON orchestration_runs(timestamp);")

    # 14. Executive Facility Intelligence Report Metadata Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS executive_reports (
        report_id TEXT PRIMARY KEY,
        report_type TEXT NOT NULL,
        building_filter TEXT DEFAULT 'All Buildings',
        domain_filter TEXT DEFAULT 'All Domains',
        priority_filter TEXT DEFAULT 'All Priorities',
        date_range TEXT DEFAULT 'All Available Data',
        file_size_bytes INTEGER NOT NULL,
        generated_at TEXT NOT NULL,
        generated_by TEXT DEFAULT 'FacilityOps Intelligence Engine'
    );
    """)

    conn.commit()

    # Seed Default Financial Assumptions if table is empty
    cursor.execute("SELECT COUNT(*) FROM financial_assumptions;")
    if cursor.fetchone()[0] == 0:
        seed_default_financial_assumptions(cursor)
        conn.commit()

    # Seed Default Assets if table is empty
    cursor.execute("SELECT COUNT(*) FROM assets;")
    if cursor.fetchone()[0] == 0:
        seed_default_assets(cursor)
        conn.commit()

    # Seed Default Work Orders if table is empty
    cursor.execute("SELECT COUNT(*) FROM work_orders;")
    if cursor.fetchone()[0] == 0:
        seed_default_work_orders(cursor)
        conn.commit()

    # Seed Default Alerts if table is empty
    cursor.execute("SELECT COUNT(*) FROM alerts;")
    if cursor.fetchone()[0] == 0:
        seed_default_alerts(cursor)
        conn.commit()

    conn.close()


def seed_default_assets(cursor):
    """Seed campus assets matching Infosys campus structure."""
    seed_assets = [
        ("HVAC-001", "Air Conditioning Unit 1", "HVAC", "Infosys Tower A", "Floor 2", "2021-03-15", "Carrier Global", "Operational", "2026-09-10", "2026-12-10", "High", 12),
        ("HVAC-002", "Air Conditioning Unit 2", "HVAC", "Infosys Tower A", "Floor 4", "2020-08-20", "Daikin Applied", "Degraded", "2026-08-01", "2026-11-25", "High", 12),
        ("PUMP-001", "Main Potable Water Pump", "Water Pump", "Infosys Tower A", "Basement", "2019-11-10", "Grundfos Pumps", "Operational", "2026-07-15", "2026-11-30", "Critical", 15),
        ("PUMP-002", "Chilled Water Circulation Pump", "Water Pump", "Infosys Tower B", "Basement", "2021-05-18", "Kirloskar Brothers", "Degraded", "2026-08-12", "2026-11-28", "High", 15),
        ("GEN-001", "Backup Diesel Generator 1", "Generator", "Infosys Tower B", "Ground Floor", "2018-06-01", "Cummins Power", "Operational", "2026-06-20", "2026-12-20", "Critical", 20),
        ("GEN-002", "Emergency Generator 2", "Generator", "Infosys Tower C", "Ground Floor", "2020-02-14", "Caterpillar Inc", "Operational", "2026-09-05", "2027-01-05", "High", 20),
        ("ELEV-001", "Passenger Elevator Bank A", "Elevator", "Infosys Tower B", "Floor 1", "2019-04-12", "Otis Worldwide", "Operational", "2026-10-02", "2026-12-02", "High", 25),
        ("ELEV-002", "Service Elevator Tower A", "Elevator", "Infosys Tower A", "Floor 1", "2018-09-25", "Schindler Group", "Under Maintenance", "2026-11-18", "2026-11-24", "Medium", 25),
        ("AHU-001", "Central Air Handling Unit", "Air Handling Unit", "Infosys Tower C", "Floor 3", "2021-01-10", "Trane Technologies", "Operational", "2026-08-30", "2026-11-30", "High", 15),
        ("VENT-001", "Basement Exhaust Ventilation Fan", "Ventilation", "Infosys Tower A", "Basement", "2020-05-04", "Systemair", "Operational", "2026-07-22", "2026-12-15", "Medium", 10),
    ]
    cursor.executemany("""
    INSERT INTO assets (
        asset_id, name, category, building, floor, installation_date,
        manufacturer, operating_status, last_maintenance_date, next_maintenance_date,
        criticality, expected_lifespan_years
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, seed_assets)


def seed_default_work_orders(cursor):
    """Seed sample work orders for campus maintenance demonstration."""
    orders = [
        ("WO-2026-001", "HVAC-002", "Air Conditioning Unit 2", "Excessive compressor vibration and elevated discharge temp", "High", "Ramesh Kumar (HVAC Lead)", "2026-11-20", "2026-11-25", "In Progress", "Inspecting fan bearings and refrigerant charge."),
        ("WO-2026-002", "PUMP-002", "Chilled Water Circulation Pump", "Cavitation noise and suction pressure fluctuation", "Critical", "Suresh Nair (Mechanical)", "2026-11-21", "2026-11-24", "Assigned", "Impeller wear suspected. Gaskets replacement ready."),
        ("WO-2026-003", "ELEV-002", "Service Elevator Tower A", "Scheduled 2-year wire rope tensioning and door sensor calibration", "Medium", "Otis Maintenance Team", "2026-11-18", "2026-11-23", "Completed", "Cables adjusted, optical sensors cleaned and tested. Re-certified."),
    ]
    cursor.executemany("""
    INSERT INTO work_orders (
        work_order_id, asset_id, equipment_name, reported_issue,
        priority, assigned_technician, creation_date, scheduled_date,
        status, resolution_notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, orders)


def seed_default_alerts(cursor):
    """Seed initial alerts triggered by asset health deviations."""
    alerts = [
        ("ALT-2026-001", "HVAC-002", "Vibration Anomaly", "High", "2026-11-22 09:30:00", "Vibration exceeded threshold (4.8 mm/s vs baseline 2.5 mm/s)", "Inspect compressor mounts and fan bearings", "Active", None),
        ("ALT-2026-002", "PUMP-002", "Pressure Loss", "Critical", "2026-11-22 10:15:00", "Discharge pressure dropped below 2.8 bar with current surge to 24A", "Check suction strainer for blockage and inspect impeller", "Active", None),
        ("ALT-2026-003", "GEN-001", "Operating Hours Threshold", "Medium", "2026-11-21 14:00:00", "Operating hours reached 480 hrs since last oil filter replacement", "Perform scheduled 500h preventive oil and filter change", "Acknowledged", None),
    ]
    cursor.executemany("""
    INSERT INTO alerts (
        alert_id, asset_id, category, severity, timestamp,
        description, recommended_action, status, resolved_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, alerts)


def seed_default_financial_assumptions(cursor):
    """Seed default configurable tariffs and maintenance/operational cost assumptions (simulated demonstration defaults)."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
    INSERT INTO financial_assumptions (
        id, electricity_tariff_inr, water_tariff_per_kl_inr,
        preventive_maintenance_cost_inr, emergency_breakdown_cost_inr,
        security_monitoring_hourly_cost_inr, work_start_hour, work_end_hour,
        hvac_setback_savings_pct, after_hours_lighting_waste_pct, updated_at
    ) VALUES (1, 8.50, 65.0, 15000.0, 85000.0, 450.0, 8, 19, 22.0, 18.0, ?);
    """, (now,))


# Initialize DB on module import
init_db()
