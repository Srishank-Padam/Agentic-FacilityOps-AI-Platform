"""
Equipment Health Monitoring Engine.
Computes deterministic, explainable health scores (0-100) and health categories
(Healthy, Good, Warning, Critical) based on multi-sensor deviations and engineering baselines.
"""

from typing import Dict, Any, List, Optional, Tuple
import pandas as pd
import numpy as np
from database.database import get_connection

# Category-Specific Baseline Operating Profiles
EQUIPMENT_BASELINES = {
    "HVAC": {
        "temp_nominal": 22.0, "temp_warn": 28.0, "temp_crit": 34.0,
        "vib_nominal": 2.1, "vib_warn": 3.5, "vib_crit": 4.8,
        "pres_nominal": 14.5, "pres_warn_low": 12.0, "pres_crit_low": 10.0,
        "curr_nominal": 22.0, "curr_warn": 28.0, "curr_crit": 34.0,
        "max_service_hours": 8000.0
    },
    "Water Pump": {
        "temp_nominal": 38.0, "temp_warn": 48.0, "temp_crit": 58.0,
        "vib_nominal": 1.8, "vib_warn": 3.2, "vib_crit": 4.5,
        "pres_nominal": 4.8, "pres_warn_low": 3.2, "pres_crit_low": 2.5,
        "curr_nominal": 14.0, "curr_warn": 19.0, "curr_crit": 25.0,
        "max_service_hours": 6000.0
    },
    "Generator": {
        "temp_nominal": 70.0, "temp_warn": 82.0, "temp_crit": 90.0,
        "vib_nominal": 2.8, "vib_warn": 4.5, "vib_crit": 6.0,
        "pres_nominal": 3.8, "pres_warn_low": 2.8, "pres_crit_low": 2.0,
        "curr_nominal": 65.0, "curr_warn": 85.0, "curr_crit": 105.0,
        "max_service_hours": 500.0  # Generator maintenance interval in running hours
    },
    "Elevator": {
        "temp_nominal": 24.0, "temp_warn": 32.0, "temp_crit": 40.0,
        "vib_nominal": 0.8, "vib_warn": 1.8, "vib_crit": 2.8,
        "pres_nominal": 1.0, "pres_warn_low": 0.5, "pres_crit_low": 0.2,
        "curr_nominal": 16.0, "curr_warn": 24.0, "curr_crit": 32.0,
        "max_service_hours": 5000.0
    },
    "Air Handling Unit": {
        "temp_nominal": 20.5, "temp_warn": 27.0, "temp_crit": 33.0,
        "vib_nominal": 1.6, "vib_warn": 3.0, "vib_crit": 4.2,
        "pres_nominal": 2.2, "pres_warn_low": 1.5, "pres_crit_low": 1.0,
        "curr_nominal": 18.5, "curr_warn": 25.0, "curr_crit": 32.0,
        "max_service_hours": 6000.0
    },
    "Ventilation": {
        "temp_nominal": 25.0, "temp_warn": 32.0, "temp_crit": 40.0,
        "vib_nominal": 1.9, "vib_warn": 3.2, "vib_crit": 4.5,
        "pres_nominal": 1.2, "pres_warn_low": 0.8, "pres_crit_low": 0.5,
        "curr_nominal": 11.0, "curr_warn": 16.0, "curr_crit": 22.0,
        "max_service_hours": 6000.0
    }
}


def get_health_category(score: float) -> str:
    """Classify health score into standardized categories."""
    if score >= 90.0:
        return "Healthy"
    elif score >= 75.0:
        return "Good"
    elif score >= 50.0:
        return "Warning"
    else:
        return "Critical"


def get_health_category_color(category: str) -> str:
    """Return styling color hex for health category."""
    colors = {
        "Healthy": "#28a745",
        "Good": "#17a2b8",
        "Warning": "#ffc107",
        "Critical": "#dc3545"
    }
    return colors.get(category, "#6c757d")


def calculate_equipment_health(
    category: str,
    temp_c: float,
    vib_mm_s: float,
    pres_bar: float,
    curr_a: float,
    volt_v: float,
    operating_hours: float,
    recent_anomalies_count: int = 0
) -> Dict[str, Any]:
    """
    Calculate an explainable, deterministic health score (0-100).
    
    Deductions are calculated against engineering baseline thresholds:
      - Vibration penalty: up to 35 pts (leading indicator of bearing/shaft damage)
      - Temperature penalty: up to 25 pts (overheating, insulation breakdown)
      - Pressure penalty: up to 20 pts (suction collapse, pump cavitation)
      - Electrical current penalty: up to 15 pts (motor overload, winding stress)
      - Operating hours penalty: up to 15 pts (approaching or exceeding overhaul)
      - Historical anomalies penalty: up to 15 pts (recurrent abnormal states)
    """
    base = EQUIPMENT_BASELINES.get(category, EQUIPMENT_BASELINES["HVAC"])
    score = 100.0
    deductions = []

    # 1. Vibration Analysis (Max deduction: 35)
    v_deduct = 0.0
    if vib_mm_s >= base["vib_crit"]:
        excess = vib_mm_s - base["vib_crit"]
        v_deduct = min(35.0, 25.0 + (excess / (base["vib_crit"] * 0.5)) * 10.0)
        deductions.append({
            "parameter": "Vibration",
            "observed": f"{vib_mm_s:.2f} mm/s",
            "threshold": f"Critical > {base['vib_crit']:.1f} mm/s (Nominal {base['vib_nominal']:.1f})",
            "deduction": round(v_deduct, 1),
            "severity": "Critical",
            "impact": "Bearing degradation, misalignment, or mechanical looseness."
        })
    elif vib_mm_s >= base["vib_warn"]:
        v_deduct = 12.0 + ((vib_mm_s - base["vib_warn"]) / (base["vib_crit"] - base["vib_warn"])) * 12.0
        deductions.append({
            "parameter": "Vibration",
            "observed": f"{vib_mm_s:.2f} mm/s",
            "threshold": f"Warning > {base['vib_warn']:.1f} mm/s (Nominal {base['vib_nominal']:.1f})",
            "deduction": round(v_deduct, 1),
            "severity": "Warning",
            "impact": "Developing unbalance or minor bearing wear."
        })
    score -= v_deduct

    # 2. Temperature Analysis (Max deduction: 25)
    t_deduct = 0.0
    if temp_c >= base["temp_crit"]:
        t_deduct = min(25.0, 18.0 + ((temp_c - base["temp_crit"]) / 10.0) * 7.0)
        deductions.append({
            "parameter": "Temperature",
            "observed": f"{temp_c:.1f} °C",
            "threshold": f"Critical > {base['temp_crit']:.1f} °C (Nominal {base['temp_nominal']:.1f})",
            "deduction": round(t_deduct, 1),
            "severity": "Critical",
            "impact": "Thermal overload, cooling failure, or severe frictional heating."
        })
    elif temp_c >= base["temp_warn"]:
        t_deduct = 8.0 + ((temp_c - base["temp_warn"]) / (base["temp_crit"] - base["temp_warn"])) * 9.0
        deductions.append({
            "parameter": "Temperature",
            "observed": f"{temp_c:.1f} °C",
            "threshold": f"Warning > {base['temp_warn']:.1f} °C (Nominal {base['temp_nominal']:.1f})",
            "deduction": round(t_deduct, 1),
            "severity": "Warning",
            "impact": "Elevated thermal operating stress."
        })
    score -= t_deduct

    # 3. Pressure Analysis (Max deduction: 20)
    p_deduct = 0.0
    if pres_bar <= base["pres_crit_low"]:
        p_deduct = 20.0
        deductions.append({
            "parameter": "Pressure",
            "observed": f"{pres_bar:.2f} bar",
            "threshold": f"Critical < {base['pres_crit_low']:.1f} bar (Nominal {base['pres_nominal']:.1f})",
            "deduction": round(p_deduct, 1),
            "severity": "Critical",
            "impact": "Severe suction loss, line cavitation, or fluid starvation."
        })
    elif pres_bar <= base["pres_warn_low"]:
        p_deduct = 10.0
        deductions.append({
            "parameter": "Pressure",
            "observed": f"{pres_bar:.2f} bar",
            "threshold": f"Warning < {base['pres_warn_low']:.1f} bar (Nominal {base['pres_nominal']:.1f})",
            "deduction": round(p_deduct, 1),
            "severity": "Warning",
            "impact": "Pressure drop indicative of strainer clogging or reduced flow."
        })
    score -= p_deduct

    # 4. Current Analysis (Max deduction: 15)
    c_deduct = 0.0
    if curr_a >= base["curr_crit"]:
        c_deduct = 15.0
        deductions.append({
            "parameter": "Current",
            "observed": f"{curr_a:.1f} A",
            "threshold": f"Critical > {base['curr_crit']:.1f} A (Nominal {base['curr_nominal']:.1f})",
            "deduction": round(c_deduct, 1),
            "severity": "Critical",
            "impact": "Motor electrical overload or severe mechanical resistance."
        })
    elif curr_a >= base["curr_warn"]:
        c_deduct = 7.0
        deductions.append({
            "parameter": "Current",
            "observed": f"{curr_a:.1f} A",
            "threshold": f"Warning > {base['curr_warn']:.1f} A (Nominal {base['curr_nominal']:.1f})",
            "deduction": round(c_deduct, 1),
            "severity": "Warning",
            "impact": "Elevated electrical draw above normal load factor."
        })
    score -= c_deduct

    # 5. Operating Hours & Lifecycle Analysis (Max deduction: 15)
    h_deduct = 0.0
    if operating_hours >= base["max_service_hours"]:
        h_ratio = operating_hours / base["max_service_hours"]
        h_deduct = min(15.0, 7.0 + (h_ratio - 1.0) * 15.0)
        deductions.append({
            "parameter": "Operating Hours",
            "observed": f"{operating_hours:.0f} hrs",
            "threshold": f"Service Interval: {base['max_service_hours']:.0f} hrs",
            "deduction": round(h_deduct, 1),
            "severity": "Warning" if h_deduct < 12.0 else "Critical",
            "impact": "Operating time exceeded recommended preventive maintenance interval."
        })
    score -= h_deduct

    # 6. Historical Abnormalities (Max deduction: 10)
    a_deduct = min(10.0, recent_anomalies_count * 2.0)
    if a_deduct > 0:
        deductions.append({
            "parameter": "Historical Anomalies",
            "observed": f"{recent_anomalies_count} flagged readings",
            "threshold": "Recurrent abnormal patterns",
            "deduction": round(a_deduct, 1),
            "severity": "Medium",
            "impact": "Intermittent faults detected in previous operating cycles."
        })
        score -= a_deduct

    # Final bounded score
    final_score = max(5.0, min(100.0, round(score, 1)))
    category_label = get_health_category(final_score)

    primary_risk = deductions[0]["impact"] if deductions else "Equipment operating nominally within baseline tolerances."

    return {
        "health_score": final_score,
        "health_category": category_label,
        "color": get_health_category_color(category_label),
        "primary_risk": primary_risk,
        "deductions": deductions,
        "total_deduction": round(100.0 - final_score, 1),
        "baseline_used": base
    }


def get_latest_fleet_health() -> pd.DataFrame:
    """
    Retrieve latest health score, category, and sensor readings for every asset in the fleet.
    """
    conn = get_connection()
    assets_df = pd.read_sql_query("SELECT * FROM assets ORDER BY asset_id ASC;", conn)
    
    fleet_health_list = []
    for _, asset in assets_df.iterrows():
        aid = asset["asset_id"]
        cat = asset["category"]

        # Latest telemetry
        cursor = conn.cursor()
        cursor.execute("""
        SELECT temperature_c, vibration_mm_s, pressure_bar, current_a, voltage_v, operating_hours, rpm, energy_kwh, timestamp
        FROM sensor_readings
        WHERE asset_id = ?
        ORDER BY timestamp DESC LIMIT 1;
        """, (aid,))
        row = cursor.fetchone()

        if row:
            temp_c, vib, pres, curr, volt, hours, rpm, kwh, ts = row
            health = calculate_equipment_health(
                category=cat,
                temp_c=temp_c,
                vib_mm_s=vib,
                pres_bar=pres,
                curr_a=curr,
                volt_v=volt,
                operating_hours=hours
            )
            fleet_health_list.append({
                "asset_id": aid,
                "name": asset["name"],
                "category": cat,
                "building": asset["building"],
                "floor": asset["floor"],
                "criticality": asset["criticality"],
                "operating_status": asset["operating_status"],
                "health_score": health["health_score"],
                "health_category": health["health_category"],
                "color": health["color"],
                "primary_risk": health["primary_risk"],
                "last_timestamp": ts,
                "temperature_c": temp_c,
                "vibration_mm_s": vib,
                "pressure_bar": pres,
                "current_a": curr,
                "operating_hours": hours,
                "energy_kwh": kwh
            })
        else:
            # Fallback if no telemetry yet
            fleet_health_list.append({
                "asset_id": aid,
                "name": asset["name"],
                "category": cat,
                "building": asset["building"],
                "floor": asset["floor"],
                "criticality": asset["criticality"],
                "operating_status": asset["operating_status"],
                "health_score": 95.0,
                "health_category": "Healthy",
                "color": "#28a745",
                "primary_risk": "No telemetry readings recorded yet.",
                "last_timestamp": "N/A",
                "temperature_c": 22.0,
                "vibration_mm_s": 2.0,
                "pressure_bar": 10.0,
                "current_a": 15.0,
                "operating_hours": 1000.0,
                "energy_kwh": 10.0
            })

    conn.close()
    return pd.DataFrame(fleet_health_list)


def get_asset_health_history(asset_id: str, limit: int = 48) -> pd.DataFrame:
    """Retrieve historical health score trend for a specific asset."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT category FROM assets WHERE asset_id = ?", (asset_id,))
    cat_row = cursor.fetchone()
    category = cat_row[0] if cat_row else "HVAC"

    query = """
    SELECT timestamp, temperature_c, vibration_mm_s, pressure_bar, current_a, voltage_v, operating_hours
    FROM sensor_readings
    WHERE asset_id = ?
    ORDER BY timestamp DESC LIMIT ?;
    """
    df = pd.read_sql_query(query, conn, params=[asset_id, limit])
    conn.close()

    if df.empty:
        return pd.DataFrame()

    df = df.iloc[::-1].reset_index(drop=True)  # chronological order
    health_scores = []
    categories = []

    for _, r in df.iterrows():
        h = calculate_equipment_health(
            category=category,
            temp_c=r["temperature_c"],
            vib_mm_s=r["vibration_mm_s"],
            pres_bar=r["pressure_bar"],
            curr_a=r["current_a"],
            volt_v=r["voltage_v"],
            operating_hours=r["operating_hours"]
        )
        health_scores.append(h["health_score"])
        categories.append(h["health_category"])

    df["health_score"] = health_scores
    df["health_category"] = categories
    return df
