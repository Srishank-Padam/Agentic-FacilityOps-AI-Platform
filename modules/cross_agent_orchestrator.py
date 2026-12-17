"""
Central Cross-Agent Orchestrator (Milestone 4).
Coordinates all 5 platform intelligence agents:
  1. Energy Agent (Milestone 1)
  2. Maintenance Agent (Milestone 2)
  3. Occupancy Agent (Milestone 3)
  4. Security Agent (Milestone 3)
  5. Cost Optimization Agent (Milestone 4)

Normalizes outputs into a unified finding schema, isolates agent failures gracefully,
executes 5 deterministic cross-domain reasoning scenarios, and persists run history in SQLite.
Designed to remain 100% functional offline while allowing optional future LLM synthesis layers.
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
import pandas as pd

from database.database import get_connection
from modules.energy_agent import EnergyAgent, load_energy_dataset
from modules.maintenance_agent import run_maintenance_agent_analysis
from modules.equipment_health import get_latest_fleet_health
from modules.failure_prediction import predict_equipment_failure_risk
from modules.fault_diagnosis import diagnose_asset_faults
from modules.occupancy_data_loader import load_occupancy_from_db, load_access_events_from_db
from modules.occupancy_analytics import get_current_occupancy_snapshot, compute_space_utilization
from modules.occupancy_agent import OccupancyAgent
from modules.security_agent import SecurityAgent
from modules.security_alert_manager import get_security_alerts, get_security_alert_stats
from modules.cost_optimization import (
    CostOptimizationAgent,
    get_financial_assumptions,
    calculate_energy_cost,
    calculate_annual_savings
)
from utils.config import get_logger

logger = get_logger("cross_agent_orchestrator")

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}


class CrossAgentOrchestrator:
    """
    Central orchestrator invoking all 5 domain agents, normalizing findings,
    running cross-domain correlation scenarios, and tracking execution history.
    """

    def __init__(
        self,
        energy_runner: Optional[Callable[[], Dict[str, Any]]] = None,
        maintenance_runner: Optional[Callable[[], List[Dict[str, Any]]]] = None,
        occupancy_runner: Optional[Callable[[], List[Dict[str, Any]]]] = None,
        security_runner: Optional[Callable[[], List[Dict[str, Any]]]] = None,
        cost_runner: Optional[Callable[[], List[Dict[str, Any]]]] = None,
    ):
        self.assumptions = get_financial_assumptions()
        self._energy_runner = energy_runner
        self._maintenance_runner = maintenance_runner
        self._occupancy_runner = occupancy_runner
        self._security_runner = security_runner
        self._cost_runner = cost_runner

    def _safe_run_agent(self, agent_name: str, fn: Callable[[], Any]) -> Dict[str, Any]:
        """Execute a domain agent safely so a single failure never crashes the orchestrator."""
        started_at = datetime.now()
        try:
            output = fn()
            elapsed_ms = round((datetime.now() - started_at).total_seconds() * 1000.0, 1)
            return {
                "agent": agent_name,
                "status": "Success",
                "elapsed_ms": elapsed_ms,
                "output": output,
                "error": None
            }
        except Exception as exc:
            elapsed_ms = round((datetime.now() - started_at).total_seconds() * 1000.0, 1)
            logger.error(f"Agent '{agent_name}' execution failed: {exc}")
            return {
                "agent": agent_name,
                "status": "Failed",
                "elapsed_ms": elapsed_ms,
                "output": None,
                "error": str(exc)
            }

    @staticmethod
    def _normalize_severity(raw: Optional[str]) -> str:
        val = (raw or "Medium").strip().title()
        if val in ["Critical", "High", "Medium", "Low"]:
            return val
        return "Medium"

    def run_unified_analysis(self, persist: bool = True) -> Dict[str, Any]:
        """
        Coordinate all 5 agents, normalize their findings, run 5 cross-domain scenarios,
        prioritize unified recommendations, and optionally persist the execution run.
        """
        run_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        run_id = f"ORCH-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        # Load shared campus datasets once
        energy_df = load_energy_dataset()
        fleet_df = get_latest_fleet_health()
        occ_df = load_occupancy_from_db()
        events_df = load_access_events_from_db(limit=1000)
        tariff = float(self.assumptions["electricity_tariff_inr"])

        # ---------------------------------------------------------
        # 1. Coordinate the 5 Domain Agents Safely
        # ---------------------------------------------------------
        energy_exec = self._safe_run_agent(
            "Energy Agent",
            self._energy_runner or (lambda: EnergyAgent(energy_df).run_analysis(
                work_start_hour=int(self.assumptions["work_start_hour"]),
                work_end_hour=int(self.assumptions["work_end_hour"])
            ))
        )

        maint_exec = self._safe_run_agent(
            "Maintenance Agent",
            self._maintenance_runner or run_maintenance_agent_analysis
        )

        occ_exec = self._safe_run_agent(
            "Occupancy Agent",
            self._occupancy_runner or (lambda: OccupancyAgent(occ_df).generate_recommendations(occ_df))
        )

        sec_exec = self._safe_run_agent(
            "Security Agent",
            self._security_runner or (lambda: SecurityAgent(events_df, occ_df).synthesize_security_findings(events_df, occ_df))
        )

        cost_agent = CostOptimizationAgent(
            assumptions=self.assumptions,
            energy_df=energy_df,
            fleet_df=fleet_df,
            occ_df=occ_df,
            events_df=events_df
        )
        cost_exec = self._safe_run_agent(
            "Cost Optimization Agent",
            self._cost_runner or (lambda: cost_agent.generate_cost_recommendations(persist=persist))
        )

        agent_statuses = [
            {k: v for k, v in ex.items() if k != "output"}
            for ex in [energy_exec, maint_exec, occ_exec, sec_exec, cost_exec]
        ]

        # ---------------------------------------------------------
        # 2. Normalize All Individual Agent Findings
        # ---------------------------------------------------------
        normalized_findings: List[Dict[str, Any]] = []
        f_seq = 1

        # Normalize Energy Agent
        if energy_exec["status"] == "Success" and energy_exec["output"]:
            for rec in energy_exec["output"].get("recommendations", []):
                normalized_findings.append({
                    "finding_id": f"FND-{f_seq:03d}",
                    "source_agent": "Energy Agent",
                    "related_domains": ["Energy"],
                    "building_or_asset": rec.get("building", "Campus Grid"),
                    "timestamp": run_ts,
                    "severity": self._normalize_severity(rec.get("priority")),
                    "title": rec.get("title", "Energy Finding"),
                    "evidence": rec.get("evidence", rec.get("detail", "")),
                    "recommended_action": rec.get("recommended_action", ""),
                    "estimated_financial_impact_inr": 0.0,
                    "financial_impact_label": "Quantified via Cost Agent",
                    "status": "Active"
                })
                f_seq += 1

        # Normalize Maintenance Agent
        if maint_exec["status"] == "Success" and maint_exec["output"]:
            for rec in maint_exec["output"]:
                normalized_findings.append({
                    "finding_id": f"FND-{f_seq:03d}",
                    "source_agent": "Maintenance Agent",
                    "related_domains": ["Predictive Maintenance"],
                    "building_or_asset": f"{rec.get('asset_id')} ({rec.get('building')})",
                    "timestamp": run_ts,
                    "severity": self._normalize_severity(rec.get("priority")),
                    "title": rec.get("title", "Maintenance Finding"),
                    "evidence": f"Health: {rec.get('health_score')}/100, Risk: {rec.get('risk_score')}% | {rec.get('sensor_evidence', '')}",
                    "recommended_action": rec.get("suggested_action", ""),
                    "estimated_financial_impact_inr": 0.0,
                    "financial_impact_label": f"Urgency: {rec.get('urgency', 'Scheduled')}",
                    "status": "Active"
                })
                f_seq += 1

        # Normalize Occupancy Agent
        if occ_exec["status"] == "Success" and occ_exec["output"]:
            for rec in occ_exec["output"]:
                normalized_findings.append({
                    "finding_id": f"FND-{f_seq:03d}",
                    "source_agent": "Occupancy Agent",
                    "related_domains": ["Occupancy & Space"],
                    "building_or_asset": rec.get("category", "Campus Spaces"),
                    "timestamp": run_ts,
                    "severity": self._normalize_severity(rec.get("priority")),
                    "title": rec.get("title", "Occupancy Finding"),
                    "evidence": rec.get("detail", ""),
                    "recommended_action": rec.get("recommendation", ""),
                    "estimated_financial_impact_inr": 0.0,
                    "financial_impact_label": rec.get("estimated_impact", "Space optimization"),
                    "status": "Active"
                })
                f_seq += 1

        # Normalize Security Agent (Responsible AI phrasing strictly enforced)
        if sec_exec["status"] == "Success" and sec_exec["output"]:
            for fnd in sec_exec["output"]:
                normalized_findings.append({
                    "finding_id": f"FND-{f_seq:03d}",
                    "source_agent": "Security Agent",
                    "related_domains": ["Physical Security"],
                    "building_or_asset": fnd.get("category", "Campus Access"),
                    "timestamp": run_ts,
                    "severity": self._normalize_severity(fnd.get("severity")),
                    "title": fnd.get("title", "Security Review Item"),
                    "evidence": f"{fnd.get('finding_label', 'Suspicious access event - requires security investigation')} | {fnd.get('evidence', '')}",
                    "recommended_action": fnd.get("recommended_action", "Human security investigation required."),
                    "estimated_financial_impact_inr": 0.0,
                    "financial_impact_label": f"Response window: {fnd.get('urgency', 'Standard')}",
                    "status": "Requires Human Investigation"
                })
                f_seq += 1

        # Normalize Cost Optimization Agent
        cost_recs: List[Dict[str, Any]] = cost_exec["output"] if (cost_exec["status"] == "Success" and cost_exec["output"]) else []
        for rec in cost_recs:
            normalized_findings.append({
                "finding_id": f"FND-{f_seq:03d}",
                "source_agent": "Cost Optimization Agent",
                "related_domains": [rec.get("domain", "Cost Optimization")],
                "building_or_asset": rec.get("affected_target", "Campus"),
                "timestamp": run_ts,
                "severity": self._normalize_severity(rec.get("priority")),
                "title": f"[{rec.get('recommendation_id')}] {rec.get('domain')} ROI Opportunity",
                "evidence": rec.get("supporting_evidence", ""),
                "recommended_action": rec.get("recommended_action", ""),
                "estimated_financial_impact_inr": float(rec.get("estimated_monthly_savings", 0.0)),
                "financial_impact_label": f"ESTIMATED ₹{rec.get('estimated_monthly_savings', 0):,.0f}/mo (₹{rec.get('estimated_annual_savings', 0):,.0f}/yr)",
                "status": rec.get("status", "Recommended")
            })
            f_seq += 1

        # ---------------------------------------------------------
        # 3. Execute 5 Cross-Domain Correlation Scenarios
        # ---------------------------------------------------------
        cross_domain_correlations: List[Dict[str, Any]] = []

        # SCENARIO 1: ENERGY + MAINTENANCE
        if fleet_df is not None and not fleet_df.empty:
            for _, eq in fleet_df.iterrows():
                aid = eq["asset_id"]
                cat = eq["category"]
                if cat in ["HVAC", "Water Pump"] and eq["health_score"] < 80.0:
                    nominal_kwh = 16.5 if cat == "HVAC" else 9.2
                    actual_kwh = float(eq["energy_kwh"])
                    if actual_kwh > nominal_kwh * 1.08 or eq["health_score"] < 75.0:
                        risk = predict_equipment_failure_risk(
                            aid, cat, float(eq["temperature_c"]), float(eq["vibration_mm_s"]),
                            float(eq["pressure_bar"]), float(eq["current_a"]), 415.0,
                            float(eq["operating_hours"]), 1450.0, actual_kwh
                        )
                        faults = diagnose_asset_faults(aid, cat, eq.to_dict())
                        suspected_fault = faults[0]["condition"] if faults else "Suspected mechanical efficiency loss (requires field validation)"
                        excess_kwh_hr = max(1.5, actual_kwh - nominal_kwh)
                        est_extra_monthly_kwh = excess_kwh_hr * 24.0 * 30.0
                        est_extra_cost = calculate_energy_cost(est_extra_monthly_kwh, tariff)

                        cross_domain_correlations.append({
                            "scenario": "SCENARIO 1: ENERGY + MAINTENANCE",
                            "finding_id": f"XDOM-EM-{aid}",
                            "source_agent": "Cross-Agent Orchestrator (Energy + Maintenance)",
                            "related_domains": ["Energy", "Predictive Maintenance"],
                            "building_or_asset": f"{aid} ({eq['name']} — {eq['building']})",
                            "timestamp": run_ts,
                            "severity": "Critical" if eq["health_score"] < 55.0 else "High",
                            "evidence": (
                                f"Sensor readings: Vib {eq['vibration_mm_s']:.2f} mm/s, Temp {eq['temperature_c']:.1f}°C, "
                                f"Current {eq['current_a']:.1f}A, Power {actual_kwh:.1f} kWh/hr (nominal {nominal_kwh:.1f}). "
                                f"Health: {eq['health_score']:.1f}/100 | Failure Risk: {risk['failure_risk_score']:.1f}% | Suspected Fault: {suspected_fault}."
                            ),
                            "recommended_action": f"Dispatch preventive maintenance inspection for {aid} to resolve suspected fault and recover ~{est_extra_monthly_kwh:,.0f} kWh/mo.",
                            "estimated_financial_impact_inr": est_extra_cost,
                            "financial_impact_label": f"ESTIMATED ₹{est_extra_cost:,.0f}/mo additional energy expenditure",
                            "status": "Actionable"
                        })

        # SCENARIO 2: ENERGY + OCCUPANCY
        if energy_exec["status"] == "Success" and occ_df is not None and not occ_df.empty:
            b_energy = energy_exec["output"]["building_summary"]
            space_metrics = compute_space_utilization(occ_df)
            under_zones = space_metrics.get("underutilized_zones", pd.DataFrame())
            off_under = under_zones[~under_zones["zone"].str.contains("Server|Substation", case=False, na=False)] if not under_zones.empty else pd.DataFrame()

            top_e_bldg = b_energy.iloc[0] if not b_energy.empty else None
            if top_e_bldg is not None:
                after_hrs_kwh_mo = float(energy_exec["output"]["metrics"]["monthly_est_after_hours_kwh"])
                avoidable_kwh = after_hrs_kwh_mo * (float(self.assumptions["hvac_setback_savings_pct"]) / 100.0)
                avoidable_cost = calculate_energy_cost(avoidable_kwh, tariff)

                floor_target = (
                    f"{off_under.iloc[0]['building']} {off_under.iloc[0]['floor']}"
                    if not off_under.empty else f"{top_e_bldg['building']} (Off-Hours Wings)"
                )
                occ_note = (
                    f"{off_under.iloc[0]['avg_utilization_pct']}% work-hour avg occupancy"
                    if not off_under.empty else f"{top_e_bldg['after_hours_share_pct']}% electricity consumed during off-hours"
                )

                cross_domain_correlations.append({
                    "scenario": "SCENARIO 2: ENERGY + OCCUPANCY",
                    "finding_id": "XDOM-EO-001",
                    "source_agent": "Cross-Agent Orchestrator (Energy + Occupancy)",
                    "related_domains": ["Energy", "Occupancy & Space"],
                    "building_or_asset": floor_target,
                    "timestamp": run_ts,
                    "severity": "High",
                    "evidence": (
                        f"Occupancy vs Electricity mismatch: {top_e_bldg['building']} draws {top_e_bldg['avg_hourly_kwh']:.1f} kWh/hr "
                        f"with {occ_note} (after-hours total est. {after_hrs_kwh_mo:,.0f} kWh/mo)."
                    ),
                    "recommended_action": "Enforce occupancy-driven HVAC thermostat setbacks and automated floor lighting shutdown schedules.",
                    "estimated_financial_impact_inr": avoidable_cost,
                    "financial_impact_label": f"ESTIMATED ₹{avoidable_cost:,.0f}/mo avoidable energy cost",
                    "status": "Actionable"
                })

        # SCENARIO 3: MAINTENANCE + OCCUPANCY
        if fleet_df is not None and not fleet_df.empty and occ_df is not None and not occ_df.empty:
            occ_snap = get_current_occupancy_snapshot(occ_df, mode="active")
            zones_snap = occ_snap.get("zones_snapshot", pd.DataFrame())
            for _, eq in fleet_df[fleet_df["health_score"] < 80.0].iterrows():
                aid = eq["asset_id"]
                bldg = eq["building"]
                b_zones = zones_snap[zones_snap["building"] == bldg] if not zones_snap.empty else pd.DataFrame()
                dependent_heads = int(b_zones["occupancy_count"].sum()) if not b_zones.empty else 150
                risk = predict_equipment_failure_risk(
                    aid, eq["category"], float(eq["temperature_c"]), float(eq["vibration_mm_s"]),
                    float(eq["pressure_bar"]), float(eq["current_a"]), 415.0,
                    float(eq["operating_hours"]), 1450.0, float(eq["energy_kwh"])
                )
                breakdown_exposure = float(self.assumptions["emergency_breakdown_cost_inr"])

                cross_domain_correlations.append({
                    "scenario": "SCENARIO 3: MAINTENANCE + OCCUPANCY",
                    "finding_id": f"XDOM-MO-{aid}",
                    "source_agent": "Cross-Agent Orchestrator (Maintenance + Occupancy)",
                    "related_domains": ["Predictive Maintenance", "Occupancy & Space"],
                    "building_or_asset": f"{aid} ({eq['name']}) -> {bldg} (~{dependent_heads} occupants)",
                    "timestamp": run_ts,
                    "severity": "Critical" if (dependent_heads >= 200 or eq["health_score"] < 55.0) else "High",
                    "evidence": (
                        f"Degraded asset {aid} (Health {eq['health_score']:.1f}/100, Risk {risk['failure_risk_score']:.1f}%) "
                        f"supports occupied facility {bldg} serving ~{dependent_heads} active occupants."
                    ),
                    "recommended_action": f"Escalate maintenance work order priority for {aid} to prevent comfort/safety outage across {dependent_heads} occupants.",
                    "estimated_financial_impact_inr": breakdown_exposure,
                    "financial_impact_label": f"ESTIMATED ₹{breakdown_exposure:,.0f} emergency breakdown exposure",
                    "status": "Priority Escalated"
                })

        # SCENARIO 4: SECURITY + OCCUPANCY (Strictly non-accusatory, human investigation required)
        if events_df is not None and not events_df.empty:
            sec_alerts = get_security_alerts()
            restricted_alerts = sec_alerts[
                sec_alerts["zone"].str.contains("Restricted|Server|Substation", case=False, na=False) |
                (sec_alerts["alert_type"] == "Forced Open Door")
            ] if not sec_alerts.empty else pd.DataFrame()

            if not restricted_alerts.empty:
                top_alt = restricted_alerts.iloc[0]
                zone_name = top_alt["zone"]
                occ_zone_cnt = 0
                if occ_df is not None and not occ_df.empty:
                    z_rows = occ_df[(occ_df["building"] == top_alt["building"]) & (occ_df["zone"] == zone_name)]
                    if not z_rows.empty:
                        occ_zone_cnt = int(z_rows.iloc[0]["occupancy_count"])

                cross_domain_correlations.append({
                    "scenario": "SCENARIO 4: SECURITY + OCCUPANCY",
                    "finding_id": f"XDOM-SO-{top_alt['alert_id']}",
                    "source_agent": "Cross-Agent Orchestrator (Security + Occupancy)",
                    "related_domains": ["Physical Security", "Occupancy & Space"],
                    "building_or_asset": f"{top_alt['building']} — {zone_name}",
                    "timestamp": top_alt["timestamp"],
                    "severity": self._normalize_severity(top_alt["severity"]),
                    "evidence": (
                        f"Suspicious access event ({top_alt['alert_type']}, Alert {top_alt['alert_id']}, Ref: {top_alt['credential_ref']}) "
                        f"correlated with zone occupancy reading ({occ_zone_cnt} detected) at {top_alt['timestamp']}."
                    ),
                    "recommended_action": (
                        "Recommend human security officer investigation and CCTV/log verification. "
                        "System does not automatically declare a security breach or accuse any individual."
                    ),
                    "estimated_financial_impact_inr": 0.0,
                    "financial_impact_label": "Risk Mitigation / Compliance Audit",
                    "status": "Requires Human Investigation"
                })

        # SCENARIO 5: ALL DOMAINS CAMPUS INTELLIGENCE SUMMARY
        fin_summary = cost_agent.compute_campus_financial_summary(cost_recs)
        sec_stats = get_security_alert_stats()
        cross_domain_correlations.append({
            "scenario": "SCENARIO 5: ALL DOMAINS SUMMARY",
            "finding_id": "XDOM-ALL-001",
            "source_agent": "Cross-Agent Orchestrator (All 5 Agents)",
            "related_domains": ["Energy", "Predictive Maintenance", "Occupancy & Space", "Physical Security", "Cost Optimization"],
            "building_or_asset": "Entire Infosys Smart Campus (Demonstration)",
            "timestamp": run_ts,
            "severity": "High" if fin_summary["high_risk_equipment_count"] > 0 else "Medium",
            "evidence": (
                f"Est. Monthly OpEx: ₹{fin_summary['estimated_monthly_operating_cost']:,.0f} | "
                f"Avg Equipment Health: {fin_summary['avg_equipment_health']:.1f}/100 ({fin_summary['high_risk_equipment_count']} high-risk) | "
                f"Active Occupancy: {fin_summary['campus_occupancy_pct']:.1f}% | "
                f"Active Security Alerts: {sec_stats['active_alerts']} ({sec_stats['critical_active']} Critical)."
            ),
            "recommended_action": (
                f"Execute {len(cost_recs)} prioritized optimization recommendations to realize "
                f"ESTIMATED ₹{fin_summary['potential_monthly_savings']:,.0f}/mo (₹{fin_summary['potential_annual_savings']:,.0f}/yr) savings."
            ),
            "estimated_financial_impact_inr": fin_summary["potential_monthly_savings"],
            "financial_impact_label": f"ESTIMATED ₹{fin_summary['potential_monthly_savings']:,.0f}/mo campus savings potential",
            "status": "Unified Executive Brief"
        })

        # Combine & prioritize unified recommendations
        unified_recommendations = sorted(
            cross_domain_correlations + normalized_findings,
            key=lambda x: (SEVERITY_ORDER.get(x["severity"], 9), -float(x.get("estimated_financial_impact_inr", 0.0)))
        )

        failed_agents = [a["agent"] for a in agent_statuses if a["status"] == "Failed"]
        overall_status = "Success" if not failed_agents else f"Partial ({len(failed_agents)} agent failed)"

        result = {
            "run_id": run_id,
            "timestamp": run_ts,
            "overall_status": overall_status,
            "agent_statuses": agent_statuses,
            "individual_findings": normalized_findings,
            "cross_domain_correlations": cross_domain_correlations,
            "unified_recommendations": unified_recommendations,
            "financial_summary": fin_summary,
            "cost_recommendations": cost_recs,
            "total_findings": len(normalized_findings),
            "cross_domain_count": len(cross_domain_correlations),
        }

        if persist:
            self._persist_orchestration_run(result)

        return result

    def _persist_orchestration_run(self, result: Dict[str, Any]) -> None:
        """Persist orchestration run metadata and findings to SQLite."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            compact_summary = {
                "agent_statuses": result["agent_statuses"],
                "cross_domain_correlations": result["cross_domain_correlations"],
                "top_recommendations": result["unified_recommendations"][:15]
            }
            cursor.execute("""
            INSERT INTO orchestration_runs (
                run_id, timestamp, overall_status, agents_executed,
                total_findings, cross_domain_correlations,
                estimated_monthly_savings, estimated_annual_savings, summary_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                result["run_id"],
                result["timestamp"],
                result["overall_status"],
                ", ".join(a["agent"] for a in result["agent_statuses"] if a["status"] == "Success"),
                int(result["total_findings"]),
                int(result["cross_domain_count"]),
                float(result["financial_summary"]["potential_monthly_savings"]),
                float(result["financial_summary"]["potential_annual_savings"]),
                json.dumps(compact_summary, default=str)
            ))
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Error persisting orchestration run: {e}")
        finally:
            conn.close()


def get_orchestration_history(limit: int = 20) -> pd.DataFrame:
    """Fetch past cross-agent orchestration execution records."""
    conn = get_connection()
    df = pd.read_sql_query(
        f"SELECT run_id, timestamp, overall_status, agents_executed, total_findings, cross_domain_correlations, estimated_monthly_savings, estimated_annual_savings FROM orchestration_runs ORDER BY timestamp DESC LIMIT {int(limit)};",
        conn
    )
    conn.close()
    return df
