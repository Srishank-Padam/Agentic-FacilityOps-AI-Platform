"""
Fault Detection & Diagnosis (FDD) Engine.
Analyzes multi-parameter telemetry signatures, correlates sensor deviations with physics of failure,
generates root-cause hypotheses, and provides recommended engineering investigations.
Strictly distinguishes between suspected faults and confirmed equipment failures.
"""

from typing import List, Dict, Any, Optional
import pandas as pd
from database.database import get_connection
from modules.equipment_health import EQUIPMENT_BASELINES


def diagnose_asset_faults(asset_id: str, category: str, telemetry_row: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Diagnose potential equipment faults based on multi-sensor telemetry readings.
    Returns structured list of diagnosed conditions, evidence, causes, severity, and actions.
    """
    diagnoses = []
    temp = float(telemetry_row.get("temperature_c", 0.0))
    vib = float(telemetry_row.get("vibration_mm_s", 0.0))
    pres = float(telemetry_row.get("pressure_bar", 0.0))
    curr = float(telemetry_row.get("current_a", 0.0))
    volt = float(telemetry_row.get("voltage_v", 415.0))
    hours = float(telemetry_row.get("operating_hours", 0.0))
    kwh = float(telemetry_row.get("energy_kwh", 0.0))

    base = EQUIPMENT_BASELINES.get(category, EQUIPMENT_BASELINES["HVAC"])

    # --- HVAC Diagnoses ---
    if category == "HVAC":
        if vib >= base["vib_warn"] and temp >= base["temp_warn"]:
            severity = "Critical" if (vib >= base["vib_crit"] or temp >= base["temp_crit"]) else "High"
            diagnoses.append({
                "condition": "Compressor Bearing Degradation & Mechanical Unbalance",
                "evidence": f"Vibration reached {vib:.2f} mm/s (+{(vib/base['vib_nominal']-1)*100:.0f}% over baseline {base['vib_nominal']:.1f} mm/s) accompanied by elevated discharge temperature of {temp:.1f} °C.",
                "possible_causes": [
                    "Bearing inner/outer raceway fatigue spalling",
                    "Misalignment between compressor motor and drive shaft",
                    "Deteriorated elastomeric vibration isolator mounts"
                ],
                "severity": severity,
                "diagnostic_status": "Suspected Fault (requires field validation)",
                "recommended_investigation": "Perform FFT vibration spectrum analysis on compressor bearings; inspect coupling alignment with laser indicator; check oil sump level and lubrication acidity.",
                "urgency": "Immediate (within 24 hours)" if severity == "Critical" else "Urgent (within 72 hours)"
            })
        elif kwh >= 21.0 and temp >= base["temp_warn"]:
            diagnoses.append({
                "condition": "Condenser Coil Fouling & Heat Transfer Inefficiency",
                "evidence": f"Hourly energy draw increased to {kwh:.1f} kWh with elevated operating temperature of {temp:.1f} °C.",
                "possible_causes": [
                    "Airflow restriction due to dust/particulate accumulation on outdoor coils",
                    "Fan blade aerodynamic imbalance or reduced CFM flow",
                    "Refrigerant subcooling deficiency"
                ],
                "severity": "Medium",
                "diagnostic_status": "Suspected Fault (requires field validation)",
                "recommended_investigation": "Inspect condenser fin packs for particulate fouling; clean with low-pressure wash; verify fan motor amperage and airflow velocity.",
                "urgency": "Scheduled (within 14 days)"
            })

    # --- Water Pump Diagnoses ---
    elif category == "Water Pump":
        if pres <= base["pres_warn_low"] and vib >= base["vib_warn"]:
            severity = "Critical" if pres <= base["pres_crit_low"] else "High"
            diagnoses.append({
                "condition": "Pump Cavitation & Suction Line Restriction",
                "evidence": f"Discharge pressure collapsed to {pres:.2f} bar (nominal {base['pres_nominal']:.1f} bar, -{(1-pres/base['pres_nominal'])*100:.0f}%) with vibration surging to {vib:.2f} mm/s.",
                "possible_causes": [
                    "Net Positive Suction Head (NPSH) margin deficit causing vapor bubble collapse",
                    "Debris accumulation in suction basket strainer",
                    "Partially throttled or jammed suction shut-off butterfly valve"
                ],
                "severity": severity,
                "diagnostic_status": "Suspected Fault (requires field validation)",
                "recommended_investigation": "Immediately check suction line vacuum gauge; inspect and clean suction strainer basket; verify pump impeller blades for cavitation pitting.",
                "urgency": "Immediate (within 24 hours)" if severity == "Critical" else "Urgent (within 72 hours)"
            })
        elif curr >= base["curr_warn"]:
            diagnoses.append({
                "condition": "Motor Electrical Overload & Mechanical Binding",
                "evidence": f"Motor draw reached {curr:.1f} A (nominal {base['curr_nominal']:.1f} A, +{(curr/base['curr_nominal']-1)*100:.0f}%).",
                "possible_causes": [
                    "Mechanical seal friction or overtightened packing gland",
                    "Impeller clearance rubbing against wear rings",
                    "Supply voltage unbalance across phases"
                ],
                "severity": "High" if curr >= base["curr_crit"] else "Medium",
                "diagnostic_status": "Suspected Fault (requires field validation)",
                "recommended_investigation": "Isolate pump electrically and perform manual shaft spin test; check motor insulation resistance (Megger test) and phase voltage balance.",
                "urgency": "Urgent (within 72 hours)"
            })

    # --- Backup Generator Diagnoses ---
    elif category == "Generator":
        if temp >= base["temp_warn"] or hours >= base["max_service_hours"] * 0.90:
            severity = "Critical" if temp >= base["temp_crit"] else ("High" if hours >= base["max_service_hours"] else "Medium")
            diagnoses.append({
                "condition": "Thermal Overheat Risk & 500-Hour Overhaul Overdue",
                "evidence": f"Operating hours reached {hours:.0f} hrs (service threshold {base['max_service_hours']:.0f} hrs) with engine jacket temperature at {temp:.1f} °C.",
                "possible_causes": [
                    "Lube oil breakdown and soot loading reducing thermal conductivity",
                    "Radiator coolant level low or coolant circulation pump impeller slip",
                    "Air intake restriction or clogged dry-type air filters"
                ],
                "severity": severity,
                "diagnostic_status": "Suspected Fault (requires field validation)",
                "recommended_investigation": "Check engine coolant reservoir level and glycol concentration; replace lube oil, full-flow lube filter, and primary fuel filters; inspect radiator fan belts.",
                "urgency": "Immediate (within 24 hours)" if severity == "Critical" else "Urgent (within 72 hours)"
            })
        if abs(volt - 415.0) >= 20.0:
            diagnoses.append({
                "condition": "Alternator Voltage Regulation Instability",
                "evidence": f"Output line voltage measured {volt:.1f} V (nominal 415 V ± 15V).",
                "possible_causes": [
                    "Automatic Voltage Regulator (AVR) drift or sensing diode failure",
                    "Exciter armature winding degradation",
                    "Load transient instability during transfer switch cycling"
                ],
                "severity": "High",
                "diagnostic_status": "Suspected Fault (requires field validation)",
                "recommended_investigation": "Inspect AVR potentiometer calibration; measure exciter stator resistance; test generator under step load with resistive load bank.",
                "urgency": "Urgent (within 72 hours)"
            })

    # --- Elevator Diagnoses ---
    elif category == "Elevator":
        if vib >= base["vib_warn"]:
            severity = "Critical" if vib >= base["vib_crit"] else "Medium"
            diagnoses.append({
                "condition": "Guide Rail Friction & Roller Guide Shoe Wear",
                "evidence": f"Cabin vertical travel vibration measured {vib:.2f} mm/s (comfort standard < 1.0 mm/s).",
                "possible_causes": [
                    "Lack of lubricant on steel T-guide rails",
                    "Worn polyurethane roller guide tires or damaged guide shoe liners",
                    "Fishplate joint misalignment between rail sections"
                ],
                "severity": severity,
                "diagnostic_status": "Suspected Fault (requires field validation)",
                "recommended_investigation": "Ride atop elevator car to inspect guide rail alignment and rail lubricator wicks; check roller shoe spring tension and bearings.",
                "urgency": "Urgent (within 72 hours)"
            })

    return diagnoses


def get_fleet_active_diagnoses() -> List[Dict[str, Any]]:
    """Scan all fleet equipment and compile active diagnostic findings."""
    conn = get_connection()
    assets_df = pd.read_sql_query("SELECT asset_id, name, category, building, floor FROM assets;", conn)
    all_findings = []

    for _, a in assets_df.iterrows():
        aid = a["asset_id"]
        cat = a["category"]

        cursor = conn.cursor()
        cursor.execute("""
        SELECT temperature_c, vibration_mm_s, pressure_bar, current_a, voltage_v, operating_hours, energy_kwh
        FROM sensor_readings
        WHERE asset_id = ?
        ORDER BY timestamp DESC LIMIT 1;
        """, (aid,))
        row = cursor.fetchone()

        if row:
            t_row = {
                "temperature_c": row[0],
                "vibration_mm_s": row[1],
                "pressure_bar": row[2],
                "current_a": row[3],
                "voltage_v": row[4],
                "operating_hours": row[5],
                "energy_kwh": row[6]
            }
            results = diagnose_asset_faults(aid, cat, t_row)
            for r in results:
                r["asset_id"] = aid
                r["equipment_name"] = a["name"]
                r["category"] = cat
                r["building"] = a["building"]
                r["floor"] = a["floor"]
                all_findings.append(r)

    conn.close()
    return all_findings
