"""
Cross-Milestone Integration View.
Connects Milestone 1 (Energy), Milestone 2 (Maintenance), and Milestone 3 (Occupancy & Security).
Presents a Unified FacilityOps Matrix synthesizing root causes, phantom loads,
and physical security correlations across all 3 milestones.
"""

import streamlit as st
import pandas as pd
from modules.energy_integration import (
    correlate_energy_anomalies_with_equipment,
    correlate_occupancy_with_energy,
    correlate_occupancy_with_maintenance,
    correlate_occupancy_with_security
)
from modules.work_order_manager import create_work_order
from modules.occupancy_data_loader import load_occupancy_from_db
from modules.equipment_health import get_latest_fleet_health
from modules.security_alert_manager import get_security_alert_stats


def render_cross_milestone(m1_energy_df: pd.DataFrame):
    st.subheader("🔗 Unified Cross-Milestone Facility Intelligence")
    st.caption("Synthesizing Energy Intelligence (M1), Predictive Maintenance (M2), and Occupancy & Security (M3) into a single operational feedback loop.")

    # High-level Unified Matrix Strip
    tab_matrix, tab_m1_m2, tab_m1_m3, tab_m2_m3, tab_m3_sec = st.tabs([
        "🌐 Unified Facility Matrix",
        "⚡ Energy + 🛠️ Maintenance",
        "⚡ Energy + 👥 Occupancy",
        "🛠️ Maintenance + 👥 Occupancy",
        "👥 Occupancy + 🛡️ Security"
    ])

    with tab_matrix:
        st.markdown("#### 4-Quadrant Unified Facility Intelligence Overview")
        st.write("Traditional smart buildings operate energy, maintenance, space, and security systems in isolated silos. The **Agentic FacilityOps AI Platform** connects these domains into a coordinated campus nervous system.")

        # Four Quadrant Cards
        q1, q2 = st.columns(2)
        with q1:
            with st.container(border=True):
                st.markdown("##### ⚡ Quadrant 1: Energy & Sustainability (M1)")
                st.markdown("- **Core Domain:** Power & water telemetry across Towers A, B, and C.")
                st.markdown("- **Active Anomaly Detection:** Isolation Forest algorithm flagging off-nominal consumption spikes.")
                st.caption("Feeds real-time power draw data into the maintenance root-cause analyzer.")

        with q2:
            with st.container(border=True):
                st.markdown("##### 🛠️ Quadrant 2: Predictive Maintenance (M2)")
                st.markdown("- **Core Domain:** Rotating machinery vibration, bearing temp, discharge pressure.")
                st.markdown("- **Failure Prediction:** Random Forest trained on UCI AI4I 2020 benchmark.")
                st.caption("Identifies mechanical faults before equipment fails, eliminating parasitic motor energy waste.")

        q3, q4 = st.columns(2)
        with q3:
            with st.container(border=True):
                st.markdown("##### 👥 Quadrant 3: Occupancy & Space Planning (M3)")
                st.markdown("- **Core Domain:** Headcount telemetry, zone utilization, and cafeteria congestion.")
                st.markdown("- **Occupancy Agent:** Automated space rebalancing and dynamic HVAC setback advice.")
                st.caption("Ensures energy is not wasted conditioning empty wings and prevents safety capacity breaches.")

        with q4:
            with st.container(border=True):
                st.markdown("##### 🛡️ Quadrant 4: Physical Security Intelligence (M3)")
                st.markdown("- **Core Domain:** Badge access turnstiles, door contact sensors, perimeter gates.")
                st.markdown("- **Security Agent:** Responsible threat synthesis, forced-door triage, and audit trails.")
                st.caption("Correlates physical presence with badge authorization to protect campus assets and personnel.")

    with tab_m1_m2:
        st.markdown("#### Correlating Milestone 1 Energy Spikes with Milestone 2 Mechanical Degradation")
        st.caption("When Milestone 1 flags an electricity anomaly, this bridge queries sub-metered equipment telemetry to isolate the mechanical root cause.")

        correlations = correlate_energy_anomalies_with_equipment(m1_energy_df)
        st.markdown(f"**Active Correlated Incidents ({len(correlations)}):**")

        for idx, c in enumerate(correlations, 1):
            with st.container(border=True):
                c_head, c_cost = st.columns([3, 1.5])
                c_head.markdown(f"### {idx}. {c['building']} — {c['asset_id']} ({c['equipment_name']})")
                c_head.caption(f"**Location:** {c['floor']} | **Category:** {c['category']} | Priority: **{c['priority']}**")

                c_cost.metric(
                    "Estimated Monthly Waste",
                    f"₹{c['estimated_monthly_cost_inr']:,.0f}",
                    f"{c['monthly_energy_waste_kwh']:,.0f} kWh excess",
                    delta_color="inverse"
                )

                col_m1, col_m2 = st.columns(2)
                with col_m1:
                    st.markdown("**⚡ Milestone 1 Observation (Energy Intelligence):**")
                    st.warning(c["energy_anomaly_observed"])

                with col_m2:
                    st.markdown("**🛠️ Milestone 2 Diagnosis (Predictive Maintenance):**")
                    st.error(c["mechanical_root_cause"])

                st.markdown(f"**💡 Unified FacilityOps Insight:** {c['facilityops_insight']}")
                st.divider()

                b_wo, _ = st.columns([1.5, 2.5])
                if b_wo.button(f"📋 Create Remediation Work Order for {c['asset_id']}", key=f"x_wo_btn_{idx}_{c['asset_id']}"):
                    new_id = create_work_order({
                        "asset_id": c["asset_id"],
                        "equipment_name": c["equipment_name"],
                        "reported_issue": f"Cross-Milestone Alert: {c['energy_anomaly_observed']} caused by {c['mechanical_root_cause']}",
                        "priority": c["priority"],
                        "assigned_technician": "HVAC & Energy Efficiency Services",
                        "status": "Assigned",
                        "resolution_notes": f"Estimated waste: {c['monthly_energy_waste_kwh']} kWh/mo (₹{c['estimated_monthly_cost_inr']:,.0f}/mo). Perform coil cleaning and bearing inspection."
                    })
                    st.success(f"Work Order **{new_id}** dispatched to eliminate energy waste in {c['building']}!")
                    st.rerun()

    with tab_m1_m3:
        st.markdown("#### Correlating Milestone 1 Energy with Milestone 3 Occupancy")
        st.caption("Detects 'phantom energy waste': buildings or floors consuming full conditioning power during periods of zero or low occupancy.")

        occ_energy_insights = correlate_occupancy_with_energy(m1_energy_df)
        for idx, oe in enumerate(occ_energy_insights, 1):
            with st.container(border=True):
                st.markdown(f"##### {idx}. {oe['building']} — {oe['anomaly_type']}")
                st.write(f"**Telemetry Observation:** {oe['observation']}")
                st.warning(f"**Operational Root Cause:** {oe['root_cause']}")
                st.info(f"**Action Plan:** {oe['recommended_action']}")
                st.metric("Potential Monthly Energy Savings", f"₹{oe['monthly_savings_inr']:,.0f}", f"Priority: {oe['priority']}")

    with tab_m2_m3:
        st.markdown("#### Correlating Milestone 2 Equipment Health with Milestone 3 Space Occupancy")
        st.caption("Assesses failure risk severity based on the headcount density of spaces served by degrading mechanical assets.")

        fleet_df = get_latest_fleet_health()
        m2_m3_insights = correlate_occupancy_with_maintenance(fleet_df)
        for idx, mi in enumerate(m2_m3_insights, 1):
            with st.container(border=True):
                st.markdown(f"##### {idx}. {mi['building']} — {mi['asset_id']} ({mi['equipment_name']})")
                st.markdown(f"**High-Impact Zone Served:** `{mi['zone_impact']}` | Equipment Health: `{mi['health_score']:.1f}/100`")
                st.write(f"**Condition Analysis:** {mi['criticality_analysis']}")
                st.error(f"**Occupancy Impact Risk:** {mi['failure_impact']}")
                st.success(f"**Preventive Engineering Action:** {mi['mitigation_action']}")

    with tab_m3_sec:
        st.markdown("#### Correlating Milestone 3 Occupancy Headcount with Physical Badge Swipes")
        st.caption("Identifies tailgating anomalies, forced perimeter door breaches, and unbadged personnel presence.")

        sec_corr = correlate_occupancy_with_security()
        for idx, sc in enumerate(sec_corr, 1):
            with st.container(border=True):
                st.markdown(f"##### {idx}. {sc['building']} — {sc['zone']}")
                st.markdown(f"**Correlation Classification:** `{sc['correlation_type']}`")
                st.write(f"**Sensor Evidence:** {sc['observation']}")
                st.error(f"**Security Assessment:** {sc['security_significance']}")
                st.info(f"**SecOps Directive:** {sc['operator_directive']}")
