"""
Executive Dashboard View (Milestone 4).
Provides senior facility leadership with a consolidated 360-degree view across
Financials, Energy, Predictive Maintenance, Occupancy, Security, and Executive Insights.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.energy_agent import EnergyAgent, load_energy_dataset
from modules.equipment_health import get_latest_fleet_health
from modules.failure_prediction import predict_equipment_failure_risk
from modules.work_order_manager import get_all_work_orders
from modules.occupancy_data_loader import load_occupancy_from_db, load_access_events_from_db
from modules.occupancy_analytics import get_current_occupancy_snapshot, compute_space_utilization
from modules.security_alert_manager import get_security_alerts
from modules.cost_optimization import (
    CostOptimizationAgent,
    get_financial_assumptions,
    load_cost_recommendations,
    calculate_energy_cost
)


def render_executive_dashboard():
    st.subheader("📊 Enterprise FacilityOps Executive Dashboard")
    st.caption(
        "Consolidated smart-campus intelligence across Energy, Predictive Maintenance, Occupancy, Physical Security, and Cost Optimization. "
        "Note: Financial figures and telemetry projections represent SIMULATED / ESTIMATED campus data."
    )

    assumptions = get_financial_assumptions()
    tariff = float(assumptions["electricity_tariff_inr"])

    # Load Base Datasets
    energy_df = load_energy_dataset()
    occ_df = load_occupancy_from_db()
    fleet_df = get_latest_fleet_health()
    sec_alerts_df = get_security_alerts()
    wo_df = get_all_work_orders()

    # ---------------------------------------------------------
    # Interactive Global Filters (Building, Date Range, Domain)
    # ---------------------------------------------------------
    with st.container(border=True):
        f1, f2, f3 = st.columns(3)
        all_buildings = sorted(list(set(
            (energy_df["building"].unique().tolist() if not energy_df.empty else []) +
            (fleet_df["building"].unique().tolist() if not fleet_df.empty else []) +
            (occ_df["building"].unique().tolist() if not occ_df.empty else [])
        )))
        selected_building = f1.selectbox("Filter Building", ["All Buildings"] + all_buildings, key="exec_bldg_flt")

        if not energy_df.empty:
            min_date = energy_df["date"].min()
            max_date = energy_df["date"].max()
            date_range = f2.date_input("Energy Telemetry Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date, key="exec_date_flt")
        else:
            date_range = None

        selected_domain = f3.selectbox(
            "Focus Intelligence Domain",
            ["All Domains", "Energy", "Predictive Maintenance", "Occupancy & Space", "Physical Security", "Cross-Domain"],
            key="exec_domain_flt"
        )

    # Apply filters safely
    filt_energy = energy_df.copy()
    if not filt_energy.empty:
        if selected_building != "All Buildings":
            b_sub = filt_energy[filt_energy["building"] == selected_building]
            if not b_sub.empty:
                filt_energy = b_sub
        if date_range and isinstance(date_range, (list, tuple)) and len(date_range) == 2:
            d_sub = filt_energy[(filt_energy["date"] >= date_range[0]) & (filt_energy["date"] <= date_range[1])]
            if not d_sub.empty:
                filt_energy = d_sub

    filt_fleet = fleet_df.copy()
    if not filt_fleet.empty and selected_building != "All Buildings":
        f_sub = filt_fleet[filt_fleet["building"] == selected_building]
        if not f_sub.empty:
            filt_fleet = f_sub

    filt_occ = occ_df.copy()
    if not filt_occ.empty and selected_building != "All Buildings":
        o_sub = filt_occ[filt_occ["building"] == selected_building]
        if not o_sub.empty:
            filt_occ = o_sub

    # Compute Cost Optimization & Summary dynamically
    cost_agent = CostOptimizationAgent(
        assumptions=assumptions,
        energy_df=filt_energy,
        fleet_df=filt_fleet,
        occ_df=filt_occ
    )
    recs_df = load_cost_recommendations(domain=selected_domain if selected_domain != "All Domains" else None)
    if recs_df.empty:
        recs_list = cost_agent.generate_cost_recommendations(persist=True)
    else:
        recs_list = recs_df.to_dict(orient="records")
        if selected_domain != "All Domains":
            recs_list = [r for r in recs_list if r["domain"] == selected_domain]

    fin_summary = cost_agent.compute_campus_financial_summary(recs_list)

    # ---------------------------------------------------------
    # 10 EXECUTIVE KPI CARDS (2 Rows of 5)
    # ---------------------------------------------------------
    r1_c1, r1_c2, r1_c3, r1_c4, r1_c5 = st.columns(5)
    r1_c1.metric("Total Energy Cost (Est.)", f"₹{fin_summary['total_energy_cost_recorded']:,.0f}", f"@ ₹{tariff:.2f}/kWh")
    r1_c2.metric("Est. Monthly OpEx", f"₹{fin_summary['estimated_monthly_operating_cost']:,.0f}", "Simulated Ops Baseline")
    r1_c3.metric("Potential Monthly Savings", f"₹{fin_summary['potential_monthly_savings']:,.0f}", "ESTIMATED", delta_color="normal")
    r1_c4.metric("Potential Annual Savings", f"₹{fin_summary['potential_annual_savings']:,.0f}", "ESTIMATED 12-Mo ROI", delta_color="normal")
    r1_c5.metric("Cost Opportunities", f"{fin_summary['optimization_opportunities_count']}", "Actionable Items")

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    r2_c1, r2_c2, r2_c3, r2_c4, r2_c5 = st.columns(5)
    avg_h = fin_summary["avg_equipment_health"]
    high_risk_cnt = fin_summary["high_risk_equipment_count"]
    occ_pct = fin_summary["campus_occupancy_pct"]
    sec_active = fin_summary["active_security_alerts"]
    pending_wos = fin_summary["pending_work_orders"]

    r2_c1.metric("Avg Equipment Health", f"{avg_h:.1f} / 100", "Fleet Index")
    r2_c2.metric("High-Risk Equipment", f"{high_risk_cnt}", "Needs Triage" if high_risk_cnt > 0 else "Nominal", delta_color="inverse" if high_risk_cnt > 0 else "off")
    r2_c3.metric("Campus Occupancy", f"{occ_pct:.1f}%", f"{fin_summary['campus_occupancy_count']:,} / {fin_summary['campus_capacity']:,}")
    r2_c4.metric("Active Security Alerts", f"{sec_active}", f"{fin_summary['critical_security_alerts']} Critical", delta_color="inverse" if fin_summary["critical_security_alerts"] > 0 else "normal")
    r2_c5.metric("Pending Work Orders", f"{pending_wos}", "Open / Assigned / Active")

    st.divider()

    # ---------------------------------------------------------
    # SECTION A: FINANCIAL OVERVIEW
    # ---------------------------------------------------------
    st.markdown("### A. Financial Overview (Estimated / Simulated)")
    fin_l, fin_r = st.columns(2)

    with fin_l:
        dom_df = pd.DataFrame(fin_summary["domain_cost_breakdown"])
        if not dom_df.empty:
            fig_dom = px.pie(
                dom_df,
                values="estimated_monthly_cost_inr",
                names="domain",
                hole=0.45,
                title="Estimated Monthly Operating Cost by Domain (₹)",
                color_discrete_sequence=["#38bdf8", "#0ea5e9", "#f59e0b", "#ef4444"]
            )
            fig_dom.update_layout(height=320, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_dom, use_container_width=True)

    with fin_r:
        comp_df = pd.DataFrame([
            {"Category": "Current Est. Monthly OpEx", "Amount (INR)": fin_summary["estimated_monthly_operating_cost"]},
            {"Category": "Est. Monthly Savings", "Amount (INR)": fin_summary["potential_monthly_savings"]},
            {"Category": "Projected Post-Opt Monthly OpEx", "Amount (INR)": max(0.0, fin_summary["estimated_monthly_operating_cost"] - fin_summary["potential_monthly_savings"])}
        ])
        fig_sav = px.bar(
            comp_df,
            x="Category",
            y="Amount (INR)",
            color="Category",
            text_auto=",.0f",
            title="Estimated Monthly Costs vs. Optimization Savings (₹)",
            color_discrete_sequence=["#64748b", "#10b981", "#38bdf8"]
        )
        fig_sav.update_layout(showlegend=False, height=320, margin=dict(t=40, b=10, l=10, r=10))
        st.plotly_chart(fig_sav, use_container_width=True)

    # ---------------------------------------------------------
    # SECTION B & C: ENERGY & ASSET PERFORMANCE
    # ---------------------------------------------------------
    st.markdown("### B. Energy & C. Asset Maintenance Performance")
    en_col, asset_col = st.columns(2)

    with en_col:
        if not filt_energy.empty:
            daily_e = filt_energy.groupby(["date", "building"], as_index=False)["electricity_kwh"].sum()
            daily_e["estimated_cost_inr"] = (daily_e["electricity_kwh"] * tariff).round(2)
            fig_e = px.area(
                daily_e,
                x="date",
                y="estimated_cost_inr",
                color="building",
                title="Daily Estimated Electricity Expenditure Trend (₹)",
                labels={"date": "Date", "estimated_cost_inr": "Est. Cost (INR)"}
            )
            fig_e.update_layout(height=320, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_e, use_container_width=True)
        else:
            st.info("No energy records available for selected filters.")

    with asset_col:
        if not filt_fleet.empty:
            h_counts = filt_fleet["health_category"].value_counts().reset_index()
            h_counts.columns = ["Health Category", "Asset Count"]
            fig_h = px.bar(
                h_counts,
                x="Health Category",
                y="Asset Count",
                color="Health Category",
                text_auto=True,
                title="Equipment Fleet Health Distribution",
                color_discrete_map={"Healthy": "#28a745", "Good": "#17a2b8", "Warning": "#ffc107", "Critical": "#dc3545"}
            )
            fig_h.update_layout(showlegend=False, height=320, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_h, use_container_width=True)
        else:
            st.info("No equipment assets match the selected building filter.")

    # ---------------------------------------------------------
    # SECTION D & E: OCCUPANCY & SECURITY PERFORMANCE
    # ---------------------------------------------------------
    st.markdown("### D. Occupancy & E. Physical Security Performance")
    occ_col, sec_col = st.columns(2)

    with occ_col:
        occ_snap = get_current_occupancy_snapshot(filt_occ, mode="active")
        b_list = occ_snap.get("building_breakdown", [])
        if b_list:
            b_occ_df = pd.DataFrame(b_list)
            fig_occ = px.bar(
                b_occ_df,
                x="building",
                y="utilization_pct",
                color="utilization_pct",
                text_auto=".1f",
                title="Active Business Hours Space Utilization by Building (%)",
                color_continuous_scale="Teal"
            )
            fig_occ.update_layout(height=320, yaxis_range=[0, 105], margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_occ, use_container_width=True)
        else:
            st.info("No occupancy snapshot data available for selected filter.")

    with sec_col:
        if not sec_alerts_df.empty:
            sev_df = sec_alerts_df.groupby(["severity", "status"], as_index=False)["alert_id"].count()
            sev_df.columns = ["Severity", "Status", "Alerts"]
            fig_sec = px.bar(
                sev_df,
                x="Severity",
                y="Alerts",
                color="Status",
                barmode="stack",
                text_auto=True,
                title="Security Alerts by Severity & Investigation Status"
            )
            fig_sec.update_layout(height=320, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_sec, use_container_width=True)
        else:
            st.success("No security alerts recorded.")

    st.divider()

    # ---------------------------------------------------------
    # SECTION F: EXECUTIVE INSIGHTS ACROSS ALL 4 DOMAINS
    # ---------------------------------------------------------
    st.markdown("### F. Executive Insights & Cross-Domain Priorities")
    insights = [
        ("⚡ Energy Efficiency", f"Estimated monthly electricity spend is **₹{fin_summary['monthly_energy_cost']:,.0f}**. After-hours baseline conditioning and peak surges represent top near-term reduction targets."),
        ("🛠️ Asset Reliability", f"Campus fleet averages **{avg_h:.1f}/100** health, with **{high_risk_cnt} high-risk assets** and **{pending_wos} pending work orders**. Timely preventive maintenance protects against **₹{assumptions['emergency_breakdown_cost_inr']:,.0f}** emergency breakdown exposure per asset."),
        ("👥 Space & Comfort", f"Active occupancy averages **{occ_pct:.1f}%** ({fin_summary['campus_occupancy_count']:,}/{fin_summary['campus_capacity']:,}). Dynamic occupancy-driven HVAC setbacks preserve employee comfort while trimming empty-zone conditioning."),
        ("🛡️ Physical Security", f"**{sec_active} active security alerts** ({fin_summary['critical_security_alerts']} critical). All anomalies follow responsible human-in-the-loop security investigation workflows with pseudonymous credentials.")
    ]
    ic1, ic2 = st.columns(2)
    for idx, (label, txt) in enumerate(insights):
        target_col = ic1 if idx % 2 == 0 else ic2
        with target_col:
            with st.container(border=True):
                st.markdown(f"**{label}**")
                st.write(txt)
