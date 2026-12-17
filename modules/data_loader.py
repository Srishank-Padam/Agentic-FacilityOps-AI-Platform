"""
Sensor Telemetry Data Loader & Generator Module.
Generates realistic simulated sensor telemetry for campus equipment
(HVAC, Water Pumps, Elevators, Generators, AHUs) with deliberate anomalies,
and provides ingestion helpers for SQLite persistence and CSV uploads.
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from database.database import get_connection
from modules.data_validation import validate_telemetry_dataframe, REQUIRED_TELEMETRY_FIELDS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TELEMETRY_CSV_PATH = DATA_DIR / "predictive_maintenance_data.csv"


def generate_campus_sensor_data(days: int = 14, interval_minutes: int = 60, seed: int = 42) -> pd.DataFrame:
    """
    Generate realistic simulated telemetry for Infosys campus equipment.
    
    Includes realistic nominal operating profiles and deliberately injected
    abnormal patterns:
      - HVAC-002: Compressor mechanical degradation (vibration rise + discharge temp rise)
      - PUMP-002: Cavitation and suction line restriction (pressure drop + current surges)
      - GEN-001: Approaching overhaul threshold (excess operating hours + voltage fluctuation)
      - ELEV-002: Guide rail friction and bearing wear (intermittent vibration spikes)
    """
    np.random.seed(seed)
    end_time = datetime.now().replace(minute=0, second=0, microsecond=0)
    start_time = end_time - timedelta(days=days)
    timestamps = pd.date_range(start=start_time, end=end_time, freq=f"{interval_minutes}min")
    n_points = len(timestamps)

    records = []

    # Nominal Equipment Baseline Profiles
    equipment_profiles = {
        "HVAC-001": {
            "name": "Air Conditioning Unit 1 (Normal)",
            "temp_base": 22.0, "temp_std": 1.2,
            "vib_base": 2.1, "vib_std": 0.25,
            "pres_base": 14.5, "pres_std": 0.5,
            "curr_base": 22.0, "curr_std": 1.5,
            "volt_base": 415.0, "volt_std": 3.0,
            "hours_start": 4200.0,
            "rpm_base": 1450.0, "rpm_std": 15.0,
            "kwh_base": 16.5, "kwh_std": 1.2,
            "anomaly_type": None
        },
        "HVAC-002": {
            "name": "Air Conditioning Unit 2 (Degrading Bearing)",
            "temp_base": 23.5, "temp_std": 1.5,
            "vib_base": 2.4, "vib_std": 0.3,
            "pres_base": 14.2, "pres_std": 0.6,
            "curr_base": 23.0, "curr_std": 1.8,
            "volt_base": 415.0, "volt_std": 3.2,
            "hours_start": 6800.0,
            "rpm_base": 1445.0, "rpm_std": 18.0,
            "kwh_base": 17.0, "kwh_std": 1.4,
            "anomaly_type": "bearing_wear"  # Progressive vibration & temp increase
        },
        "PUMP-001": {
            "name": "Main Potable Water Pump (Normal)",
            "temp_base": 38.0, "temp_std": 1.8,
            "vib_base": 1.8, "vib_std": 0.2,
            "pres_base": 4.8, "pres_std": 0.2,
            "curr_base": 14.0, "curr_std": 0.8,
            "volt_base": 415.0, "volt_std": 2.5,
            "hours_start": 3100.0,
            "rpm_base": 2900.0, "rpm_std": 20.0,
            "kwh_base": 9.2, "kwh_std": 0.6,
            "anomaly_type": None
        },
        "PUMP-002": {
            "name": "Chilled Water Pump (Cavitation & Clog)",
            "temp_base": 42.0, "temp_std": 2.5,
            "vib_base": 2.0, "vib_std": 0.3,
            "pres_base": 4.6, "pres_std": 0.3,
            "curr_base": 15.0, "curr_std": 1.0,
            "volt_base": 415.0, "volt_std": 3.0,
            "hours_start": 5400.0,
            "rpm_base": 2880.0, "rpm_std": 35.0,
            "kwh_base": 10.5, "kwh_std": 0.9,
            "anomaly_type": "cavitation"  # Pressure drop + current swings + high vibration
        },
        "GEN-001": {
            "name": "Backup Diesel Generator 1 (Service Overdue)",
            "temp_base": 72.0, "temp_std": 3.0,
            "vib_base": 3.2, "vib_std": 0.35,
            "pres_base": 3.8, "pres_std": 0.25,
            "curr_base": 65.0, "curr_std": 4.0,
            "volt_base": 415.0, "volt_std": 4.0,
            "hours_start": 480.0,  # 480 hrs since service (threshold 500)
            "rpm_base": 1500.0, "rpm_std": 10.0,
            "kwh_base": 42.0, "kwh_std": 3.0,
            "anomaly_type": "high_hours"
        },
        "GEN-002": {
            "name": "Emergency Generator 2 (Normal)",
            "temp_base": 68.0, "temp_std": 2.5,
            "vib_base": 2.8, "vib_std": 0.25,
            "pres_base": 4.0, "pres_std": 0.2,
            "curr_base": 55.0, "curr_std": 3.0,
            "volt_base": 415.0, "volt_std": 2.0,
            "hours_start": 120.0,
            "rpm_base": 1500.0, "rpm_std": 8.0,
            "kwh_base": 38.0, "kwh_std": 2.5,
            "anomaly_type": None
        },
        "ELEV-001": {
            "name": "Passenger Elevator Bank A (Normal)",
            "temp_base": 24.0, "temp_std": 1.0,
            "vib_base": 0.8, "vib_std": 0.1,
            "pres_base": 1.0, "pres_std": 0.05,
            "curr_base": 16.0, "curr_std": 2.0,
            "volt_base": 415.0, "volt_std": 2.0,
            "hours_start": 2900.0,
            "rpm_base": 980.0, "rpm_std": 25.0,
            "kwh_base": 5.5, "kwh_std": 0.8,
            "anomaly_type": None
        },
        "ELEV-002": {
            "name": "Service Elevator Tower A (Wear Anomaly)",
            "temp_base": 26.0, "temp_std": 1.5,
            "vib_base": 1.1, "vib_std": 0.15,
            "pres_base": 1.0, "pres_std": 0.05,
            "curr_base": 18.0, "curr_std": 2.5,
            "volt_base": 415.0, "volt_std": 2.5,
            "hours_start": 3800.0,
            "rpm_base": 970.0, "rpm_std": 30.0,
            "kwh_base": 6.2, "kwh_std": 0.9,
            "anomaly_type": "mechanical_friction"
        },
        "AHU-001": {
            "name": "Central Air Handling Unit (Normal)",
            "temp_base": 20.5, "temp_std": 0.8,
            "vib_base": 1.6, "vib_std": 0.18,
            "pres_base": 2.2, "pres_std": 0.15,
            "curr_base": 18.5, "curr_std": 1.2,
            "volt_base": 415.0, "volt_std": 2.2,
            "hours_start": 4100.0,
            "rpm_base": 1150.0, "rpm_std": 12.0,
            "kwh_base": 12.0, "kwh_std": 0.8,
            "anomaly_type": None
        },
        "VENT-001": {
            "name": "Basement Exhaust Fan (Normal)",
            "temp_base": 25.0, "temp_std": 1.1,
            "vib_base": 1.9, "vib_std": 0.2,
            "pres_base": 1.2, "pres_std": 0.1,
            "curr_base": 11.0, "curr_std": 0.8,
            "volt_base": 415.0, "volt_std": 2.0,
            "hours_start": 3300.0,
            "rpm_base": 1400.0, "rpm_std": 14.0,
            "kwh_base": 7.4, "kwh_std": 0.5,
            "anomaly_type": None
        }
    }

    for asset_id, prof in equipment_profiles.items():
        base_h = prof["hours_start"]
        anomaly = prof["anomaly_type"]

        for idx, ts in enumerate(timestamps):
            # Diurnal operating factor (higher during day 8am-7pm)
            hour = ts.hour
            is_business_hour = 8 <= hour <= 19
            load_factor = 1.15 if is_business_hour else 0.80

            # Cumulative operating hours
            current_hours = base_h + (idx * (interval_minutes / 60.0))

            temp = prof["temp_base"] + np.random.normal(0, prof["temp_std"]) * load_factor
            vib = prof["vib_base"] + np.random.normal(0, prof["vib_std"])
            pres = prof["pres_base"] + np.random.normal(0, prof["pres_std"])
            curr = prof["curr_base"] * load_factor + np.random.normal(0, prof["curr_std"])
            volt = prof["volt_base"] + np.random.normal(0, prof["volt_std"])
            rpm = prof["rpm_base"] + np.random.normal(0, prof["rpm_std"])
            energy = prof["kwh_base"] * load_factor + np.random.normal(0, prof["kwh_std"])

            # Inject deliberate abnormal patterns in final 48-72 hours (degradation phase)
            remaining_points = n_points - idx
            if remaining_points <= 72:  # Last 3 days
                progress = (72 - remaining_points) / 72.0  # 0.0 to 1.0

                if anomaly == "bearing_wear":
                    # Severe vibration rise up to 4.9 mm/s, discharge temperature rises to 35.5 C, power rises
                    vib += progress * 2.8 + np.random.uniform(0.1, 0.4)
                    temp += progress * 11.0 + np.random.uniform(0.2, 0.8)
                    curr += progress * 8.5
                    energy += progress * 6.0
                elif anomaly == "cavitation":
                    # Suction pressure collapse down to 2.1 bar, current oscillations, vibration surge
                    pres -= progress * 2.4
                    curr += np.sin(idx * 0.8) * 6.0  # Current hunting
                    vib += progress * 2.3 + np.random.uniform(0.2, 0.6)
                elif anomaly == "high_hours":
                    # Overheat and slight voltage instability
                    temp += progress * 8.5
                    volt += np.sin(idx * 0.4) * 12.0
                elif anomaly == "mechanical_friction":
                    # Periodic vibration spikes
                    if idx % 6 == 0:
                        vib += 2.2
                        curr += 5.0

            # Physical floor clipping
            temp = max(10.0, round(float(temp), 2))
            vib = max(0.1, round(float(vib), 2))
            pres = max(0.2, round(float(pres), 2))
            curr = max(1.0, round(float(curr), 2))
            volt = max(350.0, min(450.0, round(float(volt), 1)))
            rpm = max(100.0, round(float(rpm), 1))
            energy = max(0.5, round(float(energy), 2))
            current_hours = round(float(current_hours), 1)

            records.append({
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "asset_id": asset_id,
                "temperature_c": temp,
                "vibration_mm_s": vib,
                "pressure_bar": pres,
                "current_a": curr,
                "voltage_v": volt,
                "operating_hours": current_hours,
                "rpm": rpm,
                "energy_kwh": energy
            })

    df = pd.DataFrame(records)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(TELEMETRY_CSV_PATH, index=False)
    return df


def ingest_telemetry_to_db(df: pd.DataFrame, is_simulated: int = 1) -> int:
    """Insert validated telemetry DataFrame into SQLite database."""
    if df.empty:
        return 0

    conn = get_connection()
    cursor = conn.cursor()

    rows = []
    for _, r in df.iterrows():
        rows.append((
            r["timestamp"],
            r["asset_id"],
            float(r["temperature_c"]),
            float(r["vibration_mm_s"]),
            float(r["pressure_bar"]),
            float(r["current_a"]),
            float(r["voltage_v"]),
            float(r["operating_hours"]),
            float(r["rpm"]),
            float(r["energy_kwh"]),
            is_simulated
        ))

    cursor.executemany("""
    INSERT INTO sensor_readings (
        timestamp, asset_id, temperature_c, vibration_mm_s,
        pressure_bar, current_a, voltage_v, operating_hours,
        rpm, energy_kwh, is_simulated
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, rows)
    conn.commit()
    count = cursor.rowcount
    conn.close()
    return count


def load_latest_telemetry(asset_id: Optional[str] = None, limit: int = 100) -> pd.DataFrame:
    """Load latest sensor telemetry readings from SQLite."""
    conn = get_connection()
    query = "SELECT * FROM sensor_readings"
    params = []

    if asset_id and asset_id != "All Assets":
        query += " WHERE asset_id = ?"
        params.append(asset_id)

    query += " ORDER BY timestamp DESC LIMIT ?;"
    params.append(limit)

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def ensure_telemetry_seeded():
    """Ensure database has telemetry readings; generate if empty."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM sensor_readings;")
    count = cursor.fetchone()[0]
    conn.close()

    if count == 0:
        if TELEMETRY_CSV_PATH.exists():
            df = pd.read_csv(TELEMETRY_CSV_PATH)
        else:
            df = generate_campus_sensor_data(days=14)
        valid_df, _, _ = validate_telemetry_dataframe(df, check_registered_assets=False)
        ingest_telemetry_to_db(valid_df, is_simulated=1)
