"""
Maintenance AI Agent Module.
Autonomous, explainable facility maintenance agent.
Synthesizes equipment health scores, ML failure predictions, fault diagnoses,
asset criticality, and operating hours to generate prioritized, evidence-backed
preventive maintenance recommendations.
Includes interactive natural-language facility query engine with optional LLM integration.
"""

import os
from typing import List, Dict, Any, Optional
import pandas as pd
from database.database import get_connection
from modules.equipment_health import calculate_equipment_health
from modules.failure_prediction import predict_equipment_failure_risk
from modules.fault_diagnosis import diagnose_asset_faults


def run_maintenance_agent_analysis() -> List[Dict[str, Any]]:
    """
    Execute full fleet synthesis and generate prioritized preventive maintenance recommendations.
    Every recommendation is grounded in actual sensor telemetry, health deductions,
    and equipment criticality.
    """
    conn = get_connection()
    assets_df = pd.read_sql_query("SELECT * FROM assets ORDER BY asset_id ASC;", conn)
    recommendations = []

    for _, asset in assets_df.iterrows():
        aid = asset["asset_id"]
        name = asset["name"]
        cat = asset["category"]
        crit = asset["criticality"]
        bldg = asset["building"]
        floor = asset["floor"]
        last_maint = asset["last_maintenance_date"]

        # Fetch latest sensor telemetry
        cursor = conn.cursor()
        cursor.execute("""
        SELECT temperature_c, vibration_mm_s, pressure_bar, current_a, voltage_v, operating_hours, rpm, energy_kwh, timestamp
        FROM sensor_readings
        WHERE asset_id = ?
        ORDER BY timestamp DESC LIMIT 1;
        """, (aid,))
        row = cursor.fetchone()

        if not row:
            continue

        temp, vib, pres, curr, volt, hours, rpm, kwh, ts = row
        t_row = {
            "temperature_c": temp, "vibration_mm_s": vib, "pressure_bar": pres,
            "current_a": curr, "voltage_v": volt, "operating_hours": hours,
            "rpm": rpm, "energy_kwh": kwh
        }

        # 1. Evaluate Health Score
        health = calculate_equipment_health(cat, temp, vib, pres, curr, volt, hours)
        h_score = health["health_score"]
        h_cat = health["health_category"]

        # 2. Evaluate ML Failure Risk
        risk_data = predict_equipment_failure_risk(aid, cat, temp, vib, pres, curr, volt, hours, rpm, kwh)
        risk_score = risk_data["failure_risk_score"]
        risk_cat = risk_data["risk_category"]

        # 3. Fault Diagnosis
        faults = diagnose_asset_faults(aid, cat, t_row)

        # Agent Decision Logic
        if h_cat in ["Critical", "Warning"] or risk_cat in ["Critical Risk", "High Risk"] or len(faults) > 0:
            # Determine Priority based on Health + Risk + Asset Criticality
            if h_cat == "Critical" or risk_cat == "Critical Risk" or crit == "Critical":
                priority = "Critical"
                urgency = "Immediate (within 24 hours)"
            elif h_cat == "Warning" or risk_cat == "High Risk" or crit == "High":
                priority = "High"
                urgency = "Urgent (within 72 hours)"
            else:
                priority = "Medium"
                urgency = "Scheduled (within 14 days)"

            # Synthesize Title & Action
            if faults:
                primary_fault = faults[0]
                title = f"Preventive Action: {primary_fault['condition']}"
                reason = f"Health score degraded to {h_score:.1f}/100 ({h_cat}) with ML failure risk at {risk_score:.1f}% ({risk_cat}). Root cause physics indicates {primary_fault['condition'].lower()}."
                evidence = primary_fault["evidence"]
                action = primary_fault["recommended_investigation"]
            else:
                title = f"Precautionary Inspection for {name}"
                reason = f"Telemetry parameters show anomalous drift (Health: {h_score:.1f}/100, Risk: {risk_score:.1f}%)."
                evidence = f"Vibration: {vib:.2f} mm/s, Temp: {temp:.1f} °C, Hours: {hours:.0f} hrs."
                action = "Dispatch technician for multi-point physical inspection and recalibration."

            recommendations.append({
                "title": title,
                "asset_id": aid,
                "equipment_name": name,
                "category": cat,
                "building": bldg,
                "floor": floor,
                "priority": priority,
                "urgency": urgency,
                "reason": reason,
                "sensor_evidence": evidence,
                "suggested_action": action,
                "health_score": h_score,
                "risk_score": risk_score,
                "criticality": crit,
                "last_maintenance_date": last_maint
            })

    conn.close()

    # Sort recommendations by Priority: Critical -> High -> Medium -> Low
    priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    recommendations.sort(key=lambda x: priority_order.get(x["priority"], 9))
    return recommendations


def ask_maintenance_agent(query: str) -> Dict[str, Any]:
    """
    Explainable natural language interface for facility managers to query the Maintenance Agent.
    Grounded strictly in SQLite data and deterministic rules; works offline without paid APIs.
    """
    q = query.lower().strip()
    conn = get_connection()

    if not q:
        conn.close()
        return {
            "answer": "Please ask a question regarding equipment health, failure risks, overdue maintenance, or work orders.",
            "source": "Agentic Rule Engine"
        }

    # 1. Assets needing immediate service / high priority
    if any(k in q for k in ["immediate", "urgent", "critical", "priority", "worst", "fail"]):
        recs = run_maintenance_agent_analysis()
        crit_recs = [r for r in recs if r["priority"] in ["Critical", "High"]]
        if crit_recs:
            msg = f"Found **{len(crit_recs)} critical/high-priority equipment issues** requiring urgent intervention:\n\n"
            for idx, r in enumerate(crit_recs, 1):
                msg += f"**{idx}. [{r['priority']}] {r['asset_id']} ({r['equipment_name']})** in {r['building']} ({r['floor']})\n"
                msg += f"- *Reason:* {r['reason']}\n"
                msg += f"- *Evidence:* {r['sensor_evidence']}\n"
                msg += f"- *Action:* {r['suggested_action']}\n"
                msg += f"- *Urgency:* **{r['urgency']}**\n\n"
            conn.close()
            return {"answer": msg, "source": "Deterministic Maintenance Knowledge Base"}
        else:
            conn.close()
            return {"answer": "All monitored equipment is currently operating within acceptable safety boundaries.", "source": "Maintenance Agent"}

    # 2. Specific Asset Query (e.g. HVAC-002, PUMP-002, GEN-001)
    cursor = conn.cursor()
    cursor.execute("SELECT asset_id, name, category, building, floor, operating_status, criticality FROM assets;")
    all_assets = cursor.fetchall()
    matched_asset = None
    for a in all_assets:
        if a[0].lower() in q:
            matched_asset = a
            break

    if matched_asset:
        aid, name, cat, bldg, floor, status, crit = matched_asset
        cursor.execute("""
        SELECT temperature_c, vibration_mm_s, pressure_bar, current_a, voltage_v, operating_hours, energy_kwh, timestamp
        FROM sensor_readings
        WHERE asset_id = ?
        ORDER BY timestamp DESC LIMIT 1;
        """, (aid,))
        row = cursor.fetchone()
        conn.close()

        if row:
            temp, vib, pres, curr, volt, hours, kwh, ts = row
            health = calculate_equipment_health(cat, temp, vib, pres, curr, volt, hours)
            risk = predict_equipment_failure_risk(aid, cat, temp, vib, pres, curr, volt, hours, 1450, kwh)
            msg = f"### Comprehensive Status Report for **{aid} — {name}**\n\n"
            msg += f"- **Location:** {bldg}, {floor}\n"
            msg += f"- **Operating Status:** `{status}` | Criticality: `{crit}`\n"
            msg += f"- **Health Score:** **{health['health_score']}/100 ({health['health_category']})**\n"
            msg += f"- **Estimated Failure Risk:** **{risk['failure_risk_score']}% ({risk['risk_category']})**\n"
            msg += f"- **Latest Sensor Readings ({ts}):**\n"
            msg += f"  - Temperature: `{temp:.1f} °C`\n"
            msg += f"  - Vibration: `{vib:.2f} mm/s`\n"
            msg += f"  - Pressure: `{pres:.2f} bar`\n"
            msg += f"  - Current: `{curr:.1f} A` | Voltage: `{volt:.1f} V`\n"
            msg += f"  - Cumulative Hours: `{hours:.0f} hrs`\n"
            if health["deductions"]:
                msg += "\n**Active Health Score Deductions:**\n"
                for d in health["deductions"]:
                    msg += f"- {d['parameter']}: -{d['deduction']} pts ({d['impact']})\n"
            return {"answer": msg, "source": f"Telemetry Synthesis Engine for {aid}"}

    # 3. Work Order Queries
    if "work order" in q or "ticket" in q:
        cursor.execute("SELECT work_order_id, asset_id, status, priority, assigned_technician, reported_issue FROM work_orders;")
        wos = cursor.fetchall()
        conn.close()
        open_wos = [w for w in wos if w[2] in ["Open", "Assigned", "In Progress"]]
        msg = f"There are currently **{len(open_wos)} active work orders**:\n\n"
        for w in open_wos:
            msg += f"- **{w[0]}** for **{w[1]}** (`{w[2]}` - Priority: `{w[3]}`): {w[5]} (Assigned: {w[4]})\n"
        return {"answer": msg, "source": "Work Order Database"}

    # 4. Overdue maintenance or hours
    if any(k in q for k in ["overdue", "hours", "schedule", "oil", "service"]):
        cursor.execute("SELECT asset_id, name, operating_hours FROM sensor_readings GROUP BY asset_id HAVING timestamp = MAX(timestamp);")
        hours_data = cursor.fetchall()
        conn.close()
        msg = "### Asset Operating Hours & Service Proximity\n\n"
        for aid, name, hrs in hours_data:
            if "GEN" in aid and hrs >= 450:
                msg += f"- ⚠️ **{aid} ({name}):** `{hrs:.0f} hrs` — **Approaching 500h service ceiling!** Preventive oil change required.\n"
            elif hrs >= 6000:
                msg += f"- ⚠️ **{aid} ({name}):** `{hrs:.0f} hrs` — High operating lifecycle. Recommend bearing lubrication review.\n"
            else:
                msg += f"- ✅ **{aid} ({name}):** `{hrs:.0f} hrs` (Normal)\n"
        return {"answer": msg, "source": "Operating Hours Tracker"}

    conn.close()
    return {
        "answer": "I can assist you with:\n- Identifying high-risk or degraded equipment (e.g., *'Which assets need immediate service?'*)\n- Deep diagnostic drilldowns (e.g., *'What is the status of HVAC-002?'* or *'Tell me about PUMP-002'*)\n- Work order status (e.g., *'List open work orders'*)\n- Preventive maintenance schedules and operating hours.",
        "source": "Maintenance Agent Natural Language Dispatcher"
    }
