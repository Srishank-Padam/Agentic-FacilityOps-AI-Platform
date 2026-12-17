"""
Integration Tests for Milestone 3 Occupancy & Security Intelligence.
Verifies cross-milestone correlation bridges, PDF generation, and CSV dataset exports.
"""

import pytest
import pandas as pd
from database.database import init_db, get_connection
from modules.occupancy_data_loader import ensure_occupancy_and_security_seeded, load_occupancy_from_db, load_access_events_from_db
from modules.energy_integration import (
    correlate_energy_anomalies_with_equipment,
    correlate_occupancy_with_energy,
    correlate_occupancy_with_maintenance,
    correlate_occupancy_with_security
)
from reports.report_generator import generate_occupancy_security_pdf, get_csv_export_bytes


@pytest.fixture(scope="module", autouse=True)
def setup_m3_environment():
    init_db()
    ensure_occupancy_and_security_seeded()


def test_database_tables_populated():
    conn = get_connection()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM occupancy_readings;")
    occ_count = c.fetchone()[0]
    assert occ_count > 0

    c.execute("SELECT COUNT(*) FROM access_events;")
    access_count = c.fetchone()[0]
    assert access_count > 0

    c.execute("SELECT COUNT(*) FROM security_alerts;")
    alert_count = c.fetchone()[0]
    assert alert_count > 0

    conn.close()


def test_cross_milestone_occupancy_energy():
    sample_energy = pd.DataFrame([{
        "building": "Infosys Tower A",
        "electricity_kwh": 95.0,
        "occupancy": 20
    }])
    insights = correlate_occupancy_with_energy(sample_energy)
    assert len(insights) > 0
    assert "building" in insights[0]
    assert "anomaly_type" in insights[0]


def test_cross_milestone_occupancy_maintenance():
    insights = correlate_occupancy_with_maintenance()
    assert isinstance(insights, list)
    if insights:
        assert "asset_id" in insights[0]
        assert "zone_impact" in insights[0]


def test_cross_milestone_occupancy_security():
    insights = correlate_occupancy_with_security()
    assert len(insights) > 0
    assert "security_significance" in insights[0]


def test_pdf_generation():
    pdf_bytes = generate_occupancy_security_pdf()
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF")


def test_csv_exports():
    occ_csv = get_csv_export_bytes("occupancy")
    assert len(occ_csv) > 100
    assert b"occupancy_count" in occ_csv

    evt_csv = get_csv_export_bytes("access_events")
    assert len(evt_csv) > 100
    assert b"credential_ref" in evt_csv

    alt_csv = get_csv_export_bytes("security_alerts")
    assert len(alt_csv) > 100
    assert b"alert_id" in alt_csv
