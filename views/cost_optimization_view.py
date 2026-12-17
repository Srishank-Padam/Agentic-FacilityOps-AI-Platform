"""
Cost Optimization View (Milestone 4).
Allows configuring facility tariffs and operational assumptions, running the
Cost Optimization Agent, visualizing ROI/payback metrics, and approving or exporting recommendations.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from modules.cost_optimization import (
    CostOptimizationAgent,
    get_financial_assumptions,
    update_financial_assumptions,
    load_cost_recommendations,
    update_cost_recommendation_status
)


def render_cost_optimization():
    st.subheader("💰 Cost Optimization Agent & ROI Intelligence")
    st.caption(
        "Cross-domain financial optimization combining Energy, Maintenance, Occupancy, and Security data. "
        "All financial projections are clearly labeled as ESTIMATED / SIMULATED based on configurable facility tariffs."
    )

    assumptions = get_financial_assumptions()

    # ---------------------------------------------------------
    # 1. Configurable Tariffs & Operational Assumptions
    # ---------------------------------------------------------
    with st.expander("⚙️ Configure Facility Tariffs & Cost Assumptions", expanded=False):
        with st.form("cost_assumptions_form"):
            c1, c2, c3 = st.columns(3)
            elec_tariff = c1.number_input("Electricity Tariff (₹/kWh)", min_value=1.0, max_value=50.0, value=float(assumptions["electricity_tariff_inr"]), step=0.25)
            water_tariff = c1.number_input("Water Tariff (₹/kL)", min_value=5.0, max_value=500.0, value=float(assumptions["water_tariff_per_kl_inr"]), step=5.0)
            sec_hourly = c1.number_input("Security Monitoring Cost (₹/hr)", min_value=100.0, max_value=5000.0, value=float(assumptions["security_monitoring_hourly_cost_inr"]), step=50.0)

            pm_cost = c2.number_input("Est. Preventive Maintenance Cost (₹)", min_value=1000.0, max_value=200000.0, value=float(assumptions["preventive_maintenance_cost_inr"]), step=1000.0)
            bd_cost = c2.number_input("Est. Emergency Breakdown Cost (₹)", min_value=5000.0, max_value=1000000.0, value=float(assumptions["emergency_breakdown_cost_inr"]), step=5000.0)
            setback_pct = c2.number_input("HVAC Setback Savings Assumption (%)", min_value=5.0, max_value=50.0, value=float(assumptions["hvac_setback_savings_pct"]), step=1.0)

            work_start = c3.number_input("Office Start Hour (0–22)", min_value=0, max_value=22, value=int(assumptions["work_start_hour"]), step=1)
            work_end = c3.number_input("Office End Hour (1–23)", min_value=1, max_value=23, value=int(assumptions["work_end_hour"]), step=1)
            after_waste_pct = c3.number_input("Addressable After-Hours Waste (%)", min_value=5.0, max_value=50.0, value=float(assumptions["after_hours_lighting_waste_pct"]), step=1.0)

            submitted = st.form_submit_button("💾 Save Assumptions & Recalculate Savings", type="primary")
            if submitted:
                try:
                    new_assumptions = update_financial_assumptions({
                        "electricity_tariff_inr": elec_tariff,
                        "water_tariff_per_kl_inr": water_tariff,
                        "preventive_maintenance_cost_inr": pm_cost,
                        "emergency_breakdown_cost_inr": bd_cost,
                        "security_monitoring_hourly_cost_inr": sec_hourly,
                        "work_start_hour": int(work_start),
                        "work_end_hour": int(work_end),
                        "hvac_setback_savings_pct": setback_pct,
                        "after_hours_lighting_waste_pct": after_waste_pct
                    })
                    agent = CostOptimizationAgent(assumptions=new_assumptions)
                    agent.generate_cost_recommendations(persist=True)
                    st.success("Financial assumptions updated and cost optimization models recalculated!")
                    st.rerun()
                except ValueError as ve:
                    st.error(f"Invalid assumption input: {ve}")

    # Load or run Cost Optimization Agent
    col_act, col_note = st.columns([1.4, 2.6])
    if col_act.button("🔄 Run Cost Optimization Agent", type="primary", key="btn_run_cost_agent"):
        with st.spinner("Synthesizing cross-domain operational expenses and ROI..."):
            agent = CostOptimizationAgent(assumptions=assumptions)
            agent.generate_cost_recommendations(persist=True)
            st.success("Cost Optimization Agent completed analysis!")
            st.rerun()
    col_note.info(
        f"Active Tariffs: Electricity ₹{assumptions['electricity_tariff_inr']:.2f}/kWh | "
        f"Preventive ₹{assumptions['preventive_maintenance_cost_inr']:,.0f} vs Breakdown ₹{assumptions['emergency_breakdown_cost_inr']:,.0f} | "
        f"Work Hours: {int(assumptions['work_start_hour']):02d}:00–{int(assumptions['work_end_hour']):02d}:00"
    )

    recs_df = load_cost_recommendations()
    if recs_df.empty:
        agent = CostOptimizationAgent(assumptions=assumptions)
        agent.generate_cost_recommendations(persist=True)
        recs_df = load_cost_recommendations()

    # Summary KPIs
    total_mo_sav = float(recs_df["estimated_monthly_savings"].sum()) if not recs_df.empty else 0.0
    total_yr_sav = float(recs_df["estimated_annual_savings"].sum()) if not recs_df.empty else 0.0
    total_impl = float(recs_df["estimated_implementation_cost"].sum()) if not recs_df.empty else 0.0
    avg_payback = round(total_impl / total_mo_sav, 1) if total_mo_sav > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Est. Monthly Savings", f"₹{total_mo_sav:,.0f}", "SIMULATED ESTIMATE")
    k2.metric("Est. Annual Savings", f"₹{total_yr_sav:,.0f}", "12-Month Projection")
    k3.metric("Est. Implementation Cost", f"₹{total_impl:,.0f}", f"{len(recs_df)} Initiatives")
    k4.metric("Blended Payback Period", f"{avg_payback:.1f} months", "ROI Horizon")

    st.divider()

    # Charts: Savings by Domain & Payback Comparison
    if not recs_df.empty:
        ch_l, ch_r = st.columns(2)
        with ch_l:
            dom_sav = recs_df.groupby("domain", as_index=False)[["estimated_monthly_savings", "estimated_annual_savings"]].sum()
            fig_ds = px.bar(
                dom_sav,
                x="domain",
                y="estimated_monthly_savings",
                color="domain",
                text_auto=",.0f",
                title="Estimated Monthly Savings by Intelligence Domain (₹)"
            )
            fig_ds.update_layout(showlegend=False, height=320, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_ds, use_container_width=True)

        with ch_r:
            fig_roi = px.scatter(
                recs_df,
                x="estimated_implementation_cost",
                y="estimated_monthly_savings",
                size="estimated_annual_savings",
                color="domain",
                hover_name="recommendation_id",
                hover_data=["affected_target", "estimated_payback_months", "priority"],
                title="Implementation Cost vs. Monthly Savings ROI Matrix"
            )
            fig_roi.update_layout(height=320, margin=dict(t=40, b=10, l=10, r=10))
            st.plotly_chart(fig_roi, use_container_width=True)

    st.divider()

    # Filters & Detailed Recommendation Cards
    st.markdown("#### Prioritized Cost Optimization Recommendations (ESTIMATED)")
    fc1, fc2 = st.columns(2)
    dom_flt = fc1.selectbox("Filter by Domain", ["All Domains"] + sorted(recs_df["domain"].unique().tolist()), key="cost_dom_flt")
    prio_flt = fc2.selectbox("Filter by Priority", ["All Priorities", "Critical", "High", "Medium", "Low"], key="cost_prio_flt")

    view_df = recs_df.copy()
    if dom_flt != "All Domains":
        view_df = view_df[view_df["domain"] == dom_flt]
    if prio_flt != "All Priorities":
        view_df = view_df[view_df["priority"] == prio_flt]

    for _, r in view_df.iterrows():
        with st.container(border=True):
            h1, h2 = st.columns([3.5, 1.5])
            h1.markdown(f"**{r['recommendation_id']}** | `{r['domain']}` | **{r['affected_target']}**")
            h1.caption(f"Priority: **{r['priority']}** | Confidence: **{r['confidence_level']}** | Status: `{r['status']}` | *Simulated Estimate*")
            h2.metric("Est. Monthly Savings", f"₹{r['estimated_monthly_savings']:,.0f}", f"₹{r['estimated_annual_savings']:,.0f}/yr")

            st.write(f"**Problem Identified:** {r['problem_identified']}")
            st.write(f"**Supporting Evidence:** {r['supporting_evidence']}")
            st.success(f"**Recommended Action:** {r['recommended_action']}")

            m_c1, m_c2, m_c3, m_c4 = st.columns([1, 1, 1.5, 1.5])
            m_c1.write(f"**Est. Impl Cost:** ₹{r['estimated_implementation_cost']:,.0f}")
            payback_str = f"{r['estimated_payback_months']:.1f} mos" if pd.notna(r["estimated_payback_months"]) else "N/A"
            m_c2.write(f"**Est. Payback:** {payback_str}")
            m_c3.caption(f"**Assumptions:** {r['assumptions_used']}")

            status_opts = ["Recommended", "Approved", "In Progress", "Implemented", "Deferred"]
            cur_idx = status_opts.index(r["status"]) if r["status"] in status_opts else 0
            new_stat = m_c4.selectbox("Lifecycle Status", status_opts, index=cur_idx, key=f"stat_{r['recommendation_id']}")
            if new_stat != r["status"]:
                update_cost_recommendation_status(r["recommendation_id"], new_stat)
                st.toast(f"Updated {r['recommendation_id']} to {new_stat}")
                st.rerun()

    st.download_button(
        "⬇️ Export Cost Recommendations (CSV)",
        view_df.to_csv(index=False).encode("utf-8"),
        "cost_optimization_recommendations.csv",
        "text/csv"
    )
