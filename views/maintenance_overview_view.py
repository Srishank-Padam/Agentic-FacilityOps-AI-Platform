"""
Maintenance Overview Page View.
Presents executive fleet KPIs, health distribution, risk matrix scatter plot,
and critical intervention priorities.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.equipment_health import get_latest_fleet_health
from modules.asset_management import get_asset_stats
from modules.work_order_manager import get_work_order_stats
from modules.alert_manager import get_alert_stats
from modules.maintenance_agent import run_maintenance_agent_analysis


def render_maintenance_overview():
    st.subheader("🏢 Campus Predictive Maintenance Overview")
    st.caption("Fleet health intelligence, failure risk synthesis, and maintenance operations for smart campus infrastructure.")

    fleet_df = get_latest_fleet_health()
    asset_stats = get_asset_stats()
    wo_stats = get_work_order_stats()
    alert_stats = get_alert_stats()

    # Executive KPI Cards
    col1, col2, col3, col4, col5 = st.columns(5)
    total_assets = asset_stats["total_assets"]
    avg_health = fleet_df["health_score"].mean() if not fleet_df.empty else 100.0
    crit_count = len(fleet_df[fleet_df["health_category"] == "Critical"])
    warn_count = len(fleet_df[fleet_df["health_category"] == "Warning"])

    col1.metric("Monitored Assets", f"{total_assets}", f"{asset_stats['operational']} Active")
    col2.metric("Fleet Avg Health", f"{avg_health:.1f}%", "-3.2% vs target" if avg_health < 85 else "Nominal", delta_color="inverse" if avg_health < 85 else "normal")
    col3.metric("Critical Condition", f"{crit_count}", "Needs Triage" if crit_count > 0 else "All Clear", delta_color="inverse" if crit_count > 0 else "off")
    col4.metric("Active Work Orders", f"{wo_stats['active_total']}", f"{wo_stats['critical_priority']} Critical P1")
    col5.metric("Active Alerts", f"{alert_stats['active']}", f"{alert_stats['critical_active']} Critical")

    st.divider()

    # Fleet Health Distribution & Risk Matrix
    left, right = st.columns([1, 1.2])

    with left:
        st.markdown("#### Fleet Health Category Distribution")
        health_counts = fleet_df["health_category"].value_counts().reset_index()
        health_counts.columns = ["Category", "Count"]

        color_map = {
            "Healthy": "#28a745",
            "Good": "#17a2b8",
            "Warning": "#ffc107",
            "Critical": "#dc3545"
        }

        fig_pie = px.pie(
            health_counts,
            values="Count",
            names="Category",
            color="Category",
            color_discrete_map=color_map,
            hole=0.45
        )
        fig_pie.update_layout(height=320, margin=dict(t=20, b=20, l=10, r=10))
        st.plotly_chart(fig_pie, use_container_width=True)

    with right:
        st.markdown("#### Equipment Risk Matrix (Health vs. Current Draw)")
        # Plot health score vs current draw
        fig_scatter = px.scatter(
            fleet_df,
            x="health_score",
            y="current_a",
            color="health_category",
            color_discrete_map=color_map,
            size="vibration_mm_s",
            hover_name="name",
            hover_data=["asset_id", "category", "building", "floor", "temperature_c"],
            labels={"health_score": "Equipment Health Score (0-100)", "current_a": "Motor Current (A)", "health_category": "Health Category"}
        )
        # Add warning boundary lines
        fig_scatter.add_vline(x=50, line_dash="dash", line_color="#dc3545", annotation_text="Critical Threshold (50)")
        fig_scatter.add_vline(x=75, line_dash="dash", line_color="#ffc107", annotation_text="Warning Threshold (75)")
        fig_scatter.update_layout(height=320, margin=dict(t=20, b=20, l=20, r=20))
        st.plotly_chart(fig_scatter, use_container_width=True)

    # Priority Action Table
    st.subheader("⚠️ Priority Equipment Interventions Required")
    crit_df = fleet_df[fleet_df["health_category"].isin(["Critical", "Warning"])].copy()

    if not crit_df.empty:
        st.dataframe(
            crit_df[[
                "asset_id", "name", "category", "building", "floor",
                "health_score", "health_category", "temperature_c",
                "vibration_mm_s", "pressure_bar", "primary_risk"
            ]],
            column_config={
                "health_score": st.column_config.ProgressColumn("Health Score", min_value=0, max_value=100, format="%.1f"),
                "temperature_c": st.column_config.NumberColumn("Temp (°C)", format="%.1f"),
                "vibration_mm_s": st.column_config.NumberColumn("Vibration (mm/s)", format="%.2f"),
                "pressure_bar": st.column_config.NumberColumn("Pressure (bar)", format="%.2f"),
            },
            hide_index=True,
            use_container_width=True
        )
    else:
        st.success("✅ All monitored fleet assets are currently operating within nominal parameters.")

    # Campus Building Asset Breakdown
    st.markdown("#### Equipment Fleet Summary by Campus Building")
    bldg_summary = fleet_df.groupby("building").agg(
        Total_Assets=("asset_id", "count"),
        Avg_Health=("health_score", "mean"),
        Critical_Assets=("health_category", lambda s: (s == "Critical").sum()),
        Warning_Assets=("health_category", lambda s: (s == "Warning").sum())
    ).round(1).reset_index()

    st.dataframe(bldg_summary, use_container_width=True, hide_index=True)
