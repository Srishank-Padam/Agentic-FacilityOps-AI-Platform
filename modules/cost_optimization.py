"""
Cost Optimization Agent & Financial Intelligence Service (Milestone 4).
Synthesizes Energy Intelligence (M1), Predictive Maintenance (M2), Occupancy Intelligence (M3),
and Physical Security Telemetry (M3) to compute operating costs, savings projections,
payback periods, and prioritized ROI recommendations backed by explicit assumptions.

All financial figures are clearly labeled as ESTIMATED / SIMULATED projections
derived from configurable facility tariffs and telemetry models.
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd

from database.database import get_connection
from modules.energy_agent import EnergyAgent, load_energy_dataset
from modules.equipment_health import get_latest_fleet_health
from modules.failure_prediction import predict_equipment_failure_risk
from modules.work_order_manager import get_all_work_orders, get_work_order_stats
from modules.occupancy_data_loader import load_occupancy_from_db, load_access_events_from_db
from modules.occupancy_analytics import compute_space_utilization, compute_time_trends, get_current_occupancy_snapshot
from modules.security_alert_manager import get_security_alert_stats
from utils.config import get_logger

logger = get_logger("cost_optimization")

DEFAULT_ASSUMPTIONS: Dict[str, Any] = {
    "electricity_tariff_inr": 8.50,
    "water_tariff_per_kl_inr": 65.0,
    "preventive_maintenance_cost_inr": 15000.0,
    "emergency_breakdown_cost_inr": 85000.0,
    "security_monitoring_hourly_cost_inr": 450.0,
    "work_start_hour": 8,
    "work_end_hour": 19,
    "hvac_setback_savings_pct": 22.0,
    "after_hours_lighting_waste_pct": 18.0,
}


# ---------------------------------------------------------
# Pure Financial Calculation Helpers (Unit-Testable)
# ---------------------------------------------------------

def calculate_energy_cost(kwh: float, tariff_per_kwh: float) -> float:
    """Compute electricity cost from kWh and tariff rate."""
    if kwh < 0 or tariff_per_kwh < 0:
        raise ValueError("kWh and tariff rate must be non-negative.")
    return round(float(kwh) * float(tariff_per_kwh), 2)


def calculate_water_cost(liters: float, tariff_per_kl: float) -> float:
    """Compute water utility cost from liters (1,000 L = 1 kL) and tariff per kL."""
    if liters < 0 or tariff_per_kl < 0:
        raise ValueError("Water volume and tariff rate must be non-negative.")
    return round((float(liters) / 1000.0) * float(tariff_per_kl), 2)


def calculate_annual_savings(monthly_savings: float) -> float:
    """Compute annualized savings (12 months)."""
    return round(max(0.0, float(monthly_savings)) * 12.0, 2)


def calculate_payback_months(implementation_cost: float, monthly_savings: float) -> Optional[float]:
    """
    Compute simple payback period in months.
    Returns 0.0 when implementation cost is zero and savings > 0.
    Returns None when monthly savings <= 0.
    """
    if implementation_cost < 0:
        raise ValueError("Implementation cost cannot be negative.")
    if monthly_savings <= 0:
        return None
    if implementation_cost == 0:
        return 0.0
    return round(float(implementation_cost) / float(monthly_savings), 1)


# ---------------------------------------------------------
# Database Persistence for Assumptions & Recommendations
# ---------------------------------------------------------

def validate_financial_assumptions(assumptions: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and sanitize configurable tariff and operational assumptions."""
    cleaned = dict(DEFAULT_ASSUMPTIONS)
    cleaned.update(assumptions or {})

    float_fields = [
        ("electricity_tariff_inr", 0.1, 100.0),
        ("water_tariff_per_kl_inr", 0.1, 1000.0),
        ("preventive_maintenance_cost_inr", 500.0, 500000.0),
        ("emergency_breakdown_cost_inr", 1000.0, 2000000.0),
        ("security_monitoring_hourly_cost_inr", 50.0, 10000.0),
        ("hvac_setback_savings_pct", 1.0, 60.0),
        ("after_hours_lighting_waste_pct", 1.0, 60.0),
    ]
    for field, low, high in float_fields:
        val = float(cleaned[field])
        if val < low or val > high:
            raise ValueError(f"{field} must be between {low} and {high} (got {val}).")
        cleaned[field] = round(val, 2)

    start_hr = int(cleaned["work_start_hour"])
    end_hr = int(cleaned["work_end_hour"])
    if not (0 <= start_hr < end_hr <= 23):
        raise ValueError("Working hours must satisfy 0 <= work_start_hour < work_end_hour <= 23.")
    cleaned["work_start_hour"] = start_hr
    cleaned["work_end_hour"] = end_hr

    return cleaned


def get_financial_assumptions() -> Dict[str, Any]:
    """Load current configurable financial assumptions from SQLite."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM financial_assumptions WHERE id = 1;")
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return dict(DEFAULT_ASSUMPTIONS)


def update_financial_assumptions(assumptions: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and save updated financial assumptions to SQLite."""
    validated = validate_financial_assumptions(assumptions)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO financial_assumptions (
            id, electricity_tariff_inr, water_tariff_per_kl_inr,
            preventive_maintenance_cost_inr, emergency_breakdown_cost_inr,
            security_monitoring_hourly_cost_inr, work_start_hour, work_end_hour,
            hvac_setback_savings_pct, after_hours_lighting_waste_pct, updated_at
        ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            electricity_tariff_inr = excluded.electricity_tariff_inr,
            water_tariff_per_kl_inr = excluded.water_tariff_per_kl_inr,
            preventive_maintenance_cost_inr = excluded.preventive_maintenance_cost_inr,
            emergency_breakdown_cost_inr = excluded.emergency_breakdown_cost_inr,
            security_monitoring_hourly_cost_inr = excluded.security_monitoring_hourly_cost_inr,
            work_start_hour = excluded.work_start_hour,
            work_end_hour = excluded.work_end_hour,
            hvac_setback_savings_pct = excluded.hvac_setback_savings_pct,
            after_hours_lighting_waste_pct = excluded.after_hours_lighting_waste_pct,
            updated_at = excluded.updated_at;
        """, (
            validated["electricity_tariff_inr"],
            validated["water_tariff_per_kl_inr"],
            validated["preventive_maintenance_cost_inr"],
            validated["emergency_breakdown_cost_inr"],
            validated["security_monitoring_hourly_cost_inr"],
            validated["work_start_hour"],
            validated["work_end_hour"],
            validated["hvac_setback_savings_pct"],
            validated["after_hours_lighting_waste_pct"],
            now
        ))
        conn.commit()
    finally:
        conn.close()

    validated["updated_at"] = now
    logger.info("Updated financial assumptions in SQLite.")
    return validated


def save_cost_recommendations(recommendations: List[Dict[str, Any]]) -> int:
    """Persist generated cost recommendations cleanly within a transaction."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT recommendation_id, status FROM cost_recommendations;")
        existing_statuses = {r[0]: r[1] for r in cursor.fetchall()}

        cursor.execute("DELETE FROM cost_recommendations;")
        for rec in recommendations:
            rid = rec["recommendation_id"]
            status = existing_statuses.get(rid, rec.get("status", "Recommended"))
            cursor.execute("""
            INSERT INTO cost_recommendations (
                recommendation_id, affected_target, domain, problem_identified,
                supporting_evidence, recommended_action,
                estimated_implementation_cost, estimated_monthly_savings,
                estimated_annual_savings, estimated_payback_months,
                priority, confidence_level, assumptions_used, status, is_simulated_estimate
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1);
            """, (
                rid,
                rec["affected_target"],
                rec["domain"],
                rec["problem_identified"],
                rec["supporting_evidence"],
                rec["recommended_action"],
                float(rec["estimated_implementation_cost"]),
                float(rec["estimated_monthly_savings"]),
                float(rec["estimated_annual_savings"]),
                rec["estimated_payback_months"],
                rec["priority"],
                rec["confidence_level"],
                rec["assumptions_used"],
                status
            ))
        conn.commit()
        return len(recommendations)
    except Exception as e:
        conn.rollback()
        logger.error(f"Failed saving cost recommendations: {e}")
        raise
    finally:
        conn.close()


def load_cost_recommendations(
    domain: Optional[str] = None,
    priority: Optional[str] = None,
    building: Optional[str] = None
) -> pd.DataFrame:
    """Query persisted cost optimization recommendations with optional filters."""
    conn = get_connection()
    query = "SELECT * FROM cost_recommendations WHERE 1=1"
    params: List[Any] = []

    if domain and domain not in ["All", "All Domains"]:
        query += " AND domain = ?"
        params.append(domain)
    if priority and priority not in ["All", "All Priorities"]:
        query += " AND priority = ?"
        params.append(priority)
    if building and building not in ["All", "All Buildings"]:
        query += " AND affected_target LIKE ?"
        params.append(f"%{building}%")

    query += " ORDER BY CASE priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END, estimated_monthly_savings DESC;"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def update_cost_recommendation_status(recommendation_id: str, new_status: str) -> bool:
    """Update approval/implementation status of a cost recommendation."""
    allowed = ["Recommended", "Approved", "In Progress", "Implemented", "Deferred"]
    if new_status not in allowed:
        raise ValueError(f"Invalid status '{new_status}'. Allowed: {allowed}")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE cost_recommendations SET status = ? WHERE recommendation_id = ?;",
        (new_status, recommendation_id)
    )
    conn.commit()
    changed = cursor.rowcount > 0
    conn.close()
    return changed


# ---------------------------------------------------------
# Cost Optimization Agent
# ---------------------------------------------------------

class CostOptimizationAgent:
    """
    Cross-domain Cost Optimization Agent synthesizing Energy, Predictive Maintenance,
    Occupancy, and Security data into ROI-backed optimization recommendations.
    """

    def __init__(
        self,
        assumptions: Optional[Dict[str, Any]] = None,
        energy_df: Optional[pd.DataFrame] = None,
        fleet_df: Optional[pd.DataFrame] = None,
        occ_df: Optional[pd.DataFrame] = None,
        events_df: Optional[pd.DataFrame] = None
    ):
        self.assumptions = validate_financial_assumptions(assumptions) if assumptions else get_financial_assumptions()
        self.energy_df = energy_df if energy_df is not None else load_energy_dataset()
        raw_fleet = fleet_df if fleet_df is not None else get_latest_fleet_health()
        self.fleet_df = self._enrich_fleet_with_risk(raw_fleet)
        self.occ_df = occ_df if occ_df is not None else load_occupancy_from_db()
        self.events_df = events_df if events_df is not None else load_access_events_from_db(limit=1000)

    @staticmethod
    def _enrich_fleet_with_risk(df: Optional[pd.DataFrame]) -> pd.DataFrame:
        """Ensure fleet DataFrame contains computed ML/physics failure_risk_score & risk_category."""
        if df is None or df.empty:
            return pd.DataFrame()
        if "failure_risk_score" in df.columns and "risk_category" in df.columns:
            return df.copy()
        enriched = df.copy()
        risk_scores = []
        risk_cats = []
        for _, r in enriched.iterrows():
            res = predict_equipment_failure_risk(
                asset_id=r["asset_id"],
                category=r["category"],
                temp_c=float(r.get("temperature_c", 25.0)),
                vib_mm_s=float(r.get("vibration_mm_s", 2.0)),
                pres_bar=float(r.get("pressure_bar", 10.0)),
                curr_a=float(r.get("current_a", 15.0)),
                volt_v=415.0,
                operating_hours=float(r.get("operating_hours", 1000.0)),
                rpm=1450.0,
                energy_kwh=float(r.get("energy_kwh", 10.0))
            )
            risk_scores.append(res["failure_risk_score"])
            risk_cats.append(res["risk_category"])
        enriched["failure_risk_score"] = risk_scores
        enriched["risk_category"] = risk_cats
        return enriched

    def _build_rec(
        self,
        rec_id: str,
        target: str,
        domain: str,
        problem: str,
        evidence: str,
        action: str,
        impl_cost: float,
        monthly_savings: float,
        priority: str,
        confidence: str,
        assumptions_text: str
    ) -> Dict[str, Any]:
        monthly = round(max(0.0, monthly_savings), 2)
        annual = calculate_annual_savings(monthly)
        payback = calculate_payback_months(impl_cost, monthly)
        return {
            "recommendation_id": rec_id,
            "affected_target": target,
            "domain": domain,
            "problem_identified": problem,
            "supporting_evidence": evidence,
            "recommended_action": action,
            "estimated_implementation_cost": round(impl_cost, 2),
            "estimated_monthly_savings": monthly,
            "estimated_annual_savings": annual,
            "estimated_payback_months": payback,
            "priority": priority,
            "confidence_level": confidence,
            "assumptions_used": assumptions_text,
            "status": "Recommended",
            "is_simulated_estimate": True,
        }

    def generate_cost_recommendations(self, persist: bool = True) -> List[Dict[str, Any]]:
        """
        Execute cost optimization modeling across all 4 facility intelligence domains
        plus cross-domain correlation opportunities.
        """
        a = self.assumptions
        tariff = float(a["electricity_tariff_inr"])
        water_tariff = float(a["water_tariff_per_kl_inr"])
        pm_cost = float(a["preventive_maintenance_cost_inr"])
        breakdown_cost = float(a["emergency_breakdown_cost_inr"])
        sec_hourly = float(a["security_monitoring_hourly_cost_inr"])
        start_hr = int(a["work_start_hour"])
        end_hr = int(a["work_end_hour"])
        setback_pct = float(a["hvac_setback_savings_pct"]) / 100.0
        lighting_waste_pct = float(a["after_hours_lighting_waste_pct"]) / 100.0

        recommendations: List[Dict[str, Any]] = []
        rec_seq = 1

        # -----------------------------------------------------
        # A. ENERGY COST OPTIMIZATION
        # -----------------------------------------------------
        energy_agent = EnergyAgent(self.energy_df)
        energy_analysis = energy_agent.run_analysis(work_start_hour=start_hr, work_end_hour=end_hr)
        if energy_analysis["status"] == "success":
            em = energy_analysis["metrics"]
            b_sum = energy_analysis["building_summary"]

            # 1. After-hours campus electrical wastage
            monthly_off_kwh = em["monthly_est_after_hours_kwh"]
            save_off_kwh = monthly_off_kwh * lighting_waste_pct
            monthly_save_inr = calculate_energy_cost(save_off_kwh, tariff)
            top_bldg = b_sum.iloc[0]["building"]

            recommendations.append(self._build_rec(
                rec_id=f"COST-REC-{rec_seq:03d}",
                target=f"{top_bldg} & Campus Lighting/AHU Grid",
                domain="Energy",
                problem=f"ESTIMATED after-hours baseline consumption reaches {monthly_off_kwh:,.0f} kWh/month outside {start_hr:02d}:00–{end_hr:02d}:00 office hours.",
                evidence=f"After-hours avg load is {em['after_hours_avg_kwh']:.1f} kWh/hr ({em['after_hours_kwh']:,.0f} kWh total in sample logs).",
                action="Enforce automated lighting circuit relays and AHU schedule shutoffs outside working hours with motion-sensor override.",
                impl_cost=28000.0,
                monthly_savings=monthly_save_inr,
                priority="High",
                confidence="High",
                assumptions_text=f"SIMULATED ESTIMATE: Electricity tariff ₹{tariff:.2f}/kWh; working hours {start_hr:02d}:00–{end_hr:02d}:00; addressable waste {lighting_waste_pct*100:.0f}% ({save_off_kwh:,.0f} kWh/mo)."
            ))
            rec_seq += 1

            # 2. High-consumption building optimization (Anomaly + Peak shaving)
            anomalies_df = energy_analysis["anomalies_df"]
            if not anomalies_df.empty:
                excess_kwh = max(0.0, float((anomalies_df["electricity_kwh"] - em["avg_hourly_kwh"]).clip(lower=0).sum()))
                # Scale to monthly
                span_scale = 30.0 / max(1.0, em["span_days"])
                monthly_anom_kwh = excess_kwh * span_scale * 0.65
                anom_savings_inr = calculate_energy_cost(monthly_anom_kwh, tariff)
                top_anom_bldg = anomalies_df["building"].value_counts().idxmax()

                recommendations.append(self._build_rec(
                    rec_id=f"COST-REC-{rec_seq:03d}",
                    target=top_anom_bldg,
                    domain="Energy",
                    problem=f"Isolation Forest flagged {em['anomaly_count']} utility spike intervals concentrated in {top_anom_bldg}.",
                    evidence=f"Excess demand above mean across flagged readings totals {excess_kwh:,.0f} kWh over {em['span_days']} days.",
                    action="Stagger chiller/elevator startups ahead of peak window and audit anomalous metering sub-circuits.",
                    impl_cost=12000.0,
                    monthly_savings=anom_savings_inr,
                    priority="High",
                    confidence="Medium",
                    assumptions_text=f"SIMULATED ESTIMATE: Tariff ₹{tariff:.2f}/kWh; assumes 65% recovery of excess anomalous spikes ({monthly_anom_kwh:,.0f} kWh/mo)."
                ))
                rec_seq += 1

        # -----------------------------------------------------
        # B. PREDICTIVE MAINTENANCE COST OPTIMIZATION
        # -----------------------------------------------------
        if self.fleet_df is not None and not self.fleet_df.empty:
            at_risk = self.fleet_df[
                (self.fleet_df["failure_risk_score"] >= 50.0) |
                (self.fleet_df["health_category"].isin(["Critical", "Warning"]))
            ].sort_values("failure_risk_score", ascending=False)

            for _, asset in at_risk.head(3).iterrows():
                aid = asset["asset_id"]
                name = asset["name"]
                bldg = asset["building"]
                risk_pct = float(asset["failure_risk_score"])
                h_score = float(asset["health_score"])
                crit = asset["criticality"]

                # Expected avoided breakdown loss vs preventive cost
                # Criticality multiplier: Critical=1.25, High=1.0, Medium=0.75
                crit_mult = 1.25 if crit == "Critical" else (1.0 if crit == "High" else 0.75)
                expected_breakdown_exposure = breakdown_cost * crit_mult * (risk_pct / 100.0)
                # Spread avoided annual emergency risk into monthly equivalent + energy efficiency recovery
                net_avoided_breakdown = max(0.0, expected_breakdown_exposure - pm_cost)
                # Monthly equivalent savings over a 6-month risk horizon
                monthly_maint_savings = round(net_avoided_breakdown / 6.0, 2)

                prio = "Critical" if (h_score < 50.0 or risk_pct >= 70.0) else "High"

                recommendations.append(self._build_rec(
                    rec_id=f"COST-REC-{rec_seq:03d}",
                    target=f"{aid} ({name} — {bldg})",
                    domain="Predictive Maintenance",
                    problem=f"Elevated failure risk ({risk_pct:.1f}%) and degraded health score ({h_score:.1f}/100) increase emergency breakdown exposure.",
                    evidence=f"Vib: {asset['vibration_mm_s']:.2f} mm/s, Temp: {asset['temperature_c']:.1f}°C, Current: {asset['current_a']:.1f}A, Primary risk: {asset['primary_risk']}",
                    action=f"Execute planned preventive overhaul (est. ₹{pm_cost:,.0f}) immediately to avert emergency breakdown (est. ₹{breakdown_cost * crit_mult:,.0f}).",
                    impl_cost=pm_cost,
                    monthly_savings=monthly_maint_savings,
                    priority=prio,
                    confidence="High",
                    assumptions_text=f"SIMULATED ESTIMATE: Preventive ₹{pm_cost:,.0f} vs breakdown ₹{breakdown_cost:,.0f} x {crit_mult} criticality x {risk_pct:.1f}% risk amortized over 6 months."
                ))
                rec_seq += 1

        # -----------------------------------------------------
        # C. OCCUPANCY-BASED COST OPTIMIZATION
        # -----------------------------------------------------
        if self.occ_df is not None and not self.occ_df.empty:
            space_metrics = compute_space_utilization(self.occ_df)
            time_metrics = compute_time_trends(self.occ_df)
            underutilized = space_metrics.get("underutilized_zones", pd.DataFrame())

            # Identify non-restricted underutilized zones or low-occupancy weekend HVAC savings
            office_under = pd.DataFrame()
            if not underutilized.empty:
                office_under = underutilized[~underutilized["zone"].str.contains("Server|Substation", case=False, na=False)]

            if not office_under.empty:
                target_row = office_under.iloc[0]
                target_name = f"{target_row['building']} {target_row['floor']} ({target_row['zone']})"
                avg_util = float(target_row["avg_utilization_pct"])
                est_kwh_saved_mo = 30.0 * 10.0 * 14.0 * setback_pct  # ~10 work hrs * 14 kW HVAC/lighting per wing * setback%
            else:
                # Weekend/evening empty zone HVAC & lighting setback across campus
                target_name = "Campus Office Wings (Weekends & Nights)"
                avg_util = float(time_metrics.get("avg_weekend_occupancy", 6.5))
                est_kwh_saved_mo = 8.0 * 24.0 * 18.0 * setback_pct  # ~8 weekend days/mo * 18 kW baseline cooling

            occ_monthly_savings = calculate_energy_cost(est_kwh_saved_mo, tariff)

            recommendations.append(self._build_rec(
                rec_id=f"COST-REC-{rec_seq:03d}",
                target=target_name,
                domain="Occupancy & Space",
                problem=f"Low off-peak/zone utilization (avg {avg_util:.1f}) while HVAC air handlers and floor lighting maintain fixed conditioning profiles.",
                evidence=f"Weekday avg zone occupancy: {time_metrics.get('avg_weekday_occupancy', 0):.1f} vs Weekend avg: {time_metrics.get('avg_weekend_occupancy', 0):.1f}.",
                action="Apply dynamic occupancy-linked BMS thermostat setback (+2.5°C) and zone consolidation without compromising employee comfort.",
                impl_cost=10000.0,
                monthly_savings=occ_monthly_savings,
                priority="Medium",
                confidence="High",
                assumptions_text=f"SIMULATED ESTIMATE: Setback savings {setback_pct*100:.0f}% yielding {est_kwh_saved_mo:,.0f} kWh/mo at ₹{tariff:.2f}/kWh while keeping occupied zones >=72% comfort."
            ))
            rec_seq += 1

        # -----------------------------------------------------
        # D. CROSS-DOMAIN COST OPTIMIZATION
        # -----------------------------------------------------
        # Cross-Domain 1: Energy + Maintenance (Degraded HVAC/Pump excessive energy draw)
        if self.fleet_df is not None and not self.fleet_df.empty:
            hvac_degraded = self.fleet_df[
                (self.fleet_df["category"].isin(["HVAC", "Water Pump"])) &
                (self.fleet_df["health_score"] < 80.0)
            ]
            for _, eq in hvac_degraded.head(2).iterrows():
                aid = eq["asset_id"]
                cat = eq["category"]
                nominal_kwh = 16.5 if cat == "HVAC" else 9.2
                actual_kwh = float(eq["energy_kwh"])
                excess_kwh_hr = max(2.0, actual_kwh - nominal_kwh)
                monthly_excess_kwh = excess_kwh_hr * 24.0 * 30.0 * 0.70  # 70% recoverable after overhaul
                cross_savings_inr = calculate_energy_cost(monthly_excess_kwh, tariff)

                # Dependent occupancy context
                zone_dep = "Floor 4 Workstations (160 seats)" if "HVAC" in aid else "Central Cafeteria & Chilled Loop (250 seats)"

                recommendations.append(self._build_rec(
                    rec_id=f"COST-REC-{rec_seq:03d}",
                    target=f"{aid} — {eq['building']} (Serves {zone_dep})",
                    domain="Cross-Domain",
                    problem=f"Mechanical inefficiency (Health {eq['health_score']:.1f}/100) drives parasitic energy draw ({actual_kwh:.1f} vs {nominal_kwh:.1f} kWh/hr) impacting high-occupancy zones.",
                    evidence=f"Vibration {eq['vibration_mm_s']:.2f} mm/s & current {eq['current_a']:.1f}A linked to elevated building kWh; serves {zone_dep}.",
                    action="Prioritize combined mechanical bearing/impeller overhaul and condenser coil cleaning to eliminate energy penalty and prevent occupant disruption.",
                    impl_cost=18000.0,
                    monthly_savings=cross_savings_inr,
                    priority="Critical" if eq["health_score"] < 55.0 else "High",
                    confidence="High",
                    assumptions_text=f"SIMULATED ESTIMATE: Excess {excess_kwh_hr:.1f} kWh/hr x 720 hrs/mo x 70% recovery at ₹{tariff:.2f}/kWh."
                ))
                rec_seq += 1

        # Cross-Domain 2: Security + Energy (Doors Held Open & After-Hours Patrol Efficiency)
        if self.events_df is not None and not self.events_df.empty:
            held_open = self.events_df[self.events_df["door_state"] == "Door Held Open"]
            sec_stats = get_security_alert_stats()
            if not held_open.empty or sec_stats["active_alerts"] > 0:
                # Conditioned air leakage + automated alert triage saving 12 officer hours/mo
                saved_hours_mo = 12.0
                energy_leak_kwh_mo = 350.0
                sec_cost_savings = round(saved_hours_mo * sec_hourly + calculate_energy_cost(energy_leak_kwh_mo, tariff), 2)

                recommendations.append(self._build_rec(
                    rec_id=f"COST-REC-{rec_seq:03d}",
                    target="Campus Perimeter & Loading Bay Access Points",
                    domain="Cross-Domain",
                    problem=f"Door-held-open alarms ({len(held_open)} events) cause conditioned HVAC air leakage and manual security patrol overhead ({sec_stats['active_alerts']} active alarms).",
                    evidence=f"Detected {len(held_open)} propped-door incidents and {sec_stats['active_alerts']} active security alerts across perimeter doors.",
                    action="Install automated door-closer telemetry alerts tied to local BMS air-curtain/damper interlocks and prioritize patrol routing via Security Agent.",
                    impl_cost=14000.0,
                    monthly_savings=sec_cost_savings,
                    priority="Medium",
                    confidence="Medium",
                    assumptions_text=f"SIMULATED ESTIMATE: 12 patrol hours saved/mo at ₹{sec_hourly:.0f}/hr + 350 kWh thermal leakage reduction at ₹{tariff:.2f}/kWh."
                ))
                rec_seq += 1

        # Sort by Priority then Monthly Savings descending
        prio_rank = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
        recommendations.sort(key=lambda x: (prio_rank.get(x["priority"], 9), -x["estimated_monthly_savings"]))

        if persist:
            save_cost_recommendations(recommendations)

        return recommendations

    def compute_campus_financial_summary(self, recommendations: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Compute live data-driven campus financial & operational summary across all 4 domains.
        Clearly distinguishes recorded/telemetry-derived figures from estimated projections.
        """
        a = self.assumptions
        tariff = float(a["electricity_tariff_inr"])
        water_tariff = float(a["water_tariff_per_kl_inr"])
        pm_cost = float(a["preventive_maintenance_cost_inr"])
        breakdown_cost = float(a["emergency_breakdown_cost_inr"])
        sec_hourly = float(a["security_monitoring_hourly_cost_inr"])

        # 1. Energy & Water Expenditure
        energy_agent = EnergyAgent(self.energy_df)
        ea = energy_agent.run_analysis(work_start_hour=int(a["work_start_hour"]), work_end_hour=int(a["work_end_hour"]))
        if ea["status"] == "success":
            em = ea["metrics"]
            total_recorded_energy_cost = calculate_energy_cost(em["total_kwh"], tariff)
            monthly_energy_cost = calculate_energy_cost(em["monthly_est_kwh"], tariff)
            monthly_water_cost = calculate_water_cost(em["monthly_est_water_liters"], water_tariff)
            bldg_energy_costs = ea["building_summary"].copy()
            bldg_energy_costs["monthly_energy_cost_inr"] = (bldg_energy_costs["monthly_est_kwh"] * tariff).round(2)
        else:
            total_recorded_energy_cost = 0.0
            monthly_energy_cost = 0.0
            monthly_water_cost = 0.0
            bldg_energy_costs = pd.DataFrame()

        # 2. Maintenance Pending Expenditure
        wo_stats = get_work_order_stats()
        active_wos = wo_stats["active_total"]
        pending_maint_cost = round(active_wos * pm_cost, 2)

        # High-risk breakdown exposure
        high_risk_count = 0
        avg_health = 100.0
        if self.fleet_df is not None and not self.fleet_df.empty:
            avg_health = round(float(self.fleet_df["health_score"].mean()), 1)
            high_risk_count = int(len(self.fleet_df[
                (self.fleet_df["failure_risk_score"] >= 50.0) |
                (self.fleet_df["health_category"].isin(["Critical", "Warning"]))
            ]))

        # 3. Security Operational Monitoring Baseline (estimated shift monitoring allocation)
        sec_stats = get_security_alert_stats()
        monthly_security_ops_cost = round(sec_hourly * 24.0 * 30.0 * 0.25, 2)  # 25% automated/patrol baseline allocation

        # 4. Occupancy Snapshot
        occ_snap = get_current_occupancy_snapshot(self.occ_df, mode="active")

        # 5. Cost Optimization Savings Potential
        recs = recommendations if recommendations is not None else self.generate_cost_recommendations(persist=False)
        potential_monthly_savings = round(sum(r["estimated_monthly_savings"] for r in recs), 2)
        potential_annual_savings = calculate_annual_savings(potential_monthly_savings)
        total_impl_cost = round(sum(r["estimated_implementation_cost"] for r in recs), 2)

        # Monthly total operating cost estimate
        estimated_monthly_operating_cost = round(
            monthly_energy_cost + monthly_water_cost + pending_maint_cost + monthly_security_ops_cost,
            2
        )

        # Cost distribution by domain
        domain_cost_breakdown = [
            {"domain": "Energy (Electricity)", "estimated_monthly_cost_inr": monthly_energy_cost},
            {"domain": "Water Utilities", "estimated_monthly_cost_inr": monthly_water_cost},
            {"domain": "Maintenance (Pending WOs)", "estimated_monthly_cost_inr": pending_maint_cost},
            {"domain": "Security Operations", "estimated_monthly_cost_inr": monthly_security_ops_cost},
        ]

        return {
            "total_energy_cost_recorded": total_recorded_energy_cost,
            "monthly_energy_cost": monthly_energy_cost,
            "monthly_water_cost": monthly_water_cost,
            "pending_maintenance_cost": pending_maint_cost,
            "monthly_security_ops_cost": monthly_security_ops_cost,
            "estimated_monthly_operating_cost": estimated_monthly_operating_cost,
            "potential_monthly_savings": potential_monthly_savings,
            "potential_annual_savings": potential_annual_savings,
            "total_implementation_cost": total_impl_cost,
            "avg_equipment_health": avg_health,
            "high_risk_equipment_count": high_risk_count,
            "campus_occupancy_pct": occ_snap.get("occupancy_rate_pct", 0.0),
            "campus_occupancy_count": occ_snap.get("total_occupancy", 0),
            "campus_capacity": occ_snap.get("total_capacity", 0),
            "active_security_alerts": sec_stats["active_alerts"],
            "critical_security_alerts": sec_stats["critical_active"],
            "pending_work_orders": active_wos,
            "optimization_opportunities_count": len(recs),
            "domain_cost_breakdown": domain_cost_breakdown,
            "building_energy_costs": bldg_energy_costs,
            "assumptions_used": a,
            "is_simulated_estimate": True,
        }
