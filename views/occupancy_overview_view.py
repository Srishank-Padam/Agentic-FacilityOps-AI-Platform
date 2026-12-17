"""
Occupancy Overview Page View.
Renders campus-wide occupancy KPIs, building-level utilization gauges,
real-time space status breakdown, and active security indicators.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.occupancy_data_loader import load_occupancy_from_db
from modules.occupancy_analytics import get_current_occupancy_snapshot
from modules.security_alert_manager import get_security_alert_stats


def render_occupancy_overview():
    c_head_l, c_head_r = st.columns([2.3, 1.7])
    with c_head_l:
        st.subheader("👥 Campus Occupancy & Space Intelligence Overview")
        st.caption("Real-time headcount telemetry, space utilization distribution, and active security posture across campus towers.")
    with c_head_r:
        selected_mode = st.radio(
            "Telemetry Snapshot Window",
            ["🟢 Active Working Hours (Peak)", "🌙 Off-Hours / Weekend Baseline"],
            horizontal=True,
            key="occ_snapshot_mode_toggle"
        )

    mode_arg = "active" if "Active" in selected_mode else "latest"
    occ_df = load_occupancy_from_db()
    snapshot = get_current_occupancy_snapshot(occ_df, mode=mode_arg)
    sec_stats = get_security_alert_stats()

    # Executive High-Contrast KPI Cards
    col1, col2, col3, col4, col5 = st.columns(5)

    total_occ = snapshot["total_occupancy"]
    total_cap = snapshot["total_capacity"]
    util_rate = snapshot["occupancy_rate_pct"]
    avail_cap = snapshot["available_capacity"]
    overcrowded = snapshot["overcrowded_zones_count"]
    warning_zones = snapshot["warning_zones_count"]
    crit_sec = sec_stats["critical_active"]

    delta_label = "Nominal Load (Peak Ops)" if util_rate >= 70 else "-73.4% (Weekend / Night)"
    col1.metric("Campus Occupancy", f"{total_occ:,}", f"of {total_cap:,} capacity")
    col2.metric("Campus Utilization", f"{util_rate:.1f}%", delta_label, delta_color="normal" if util_rate >= 70 else "inverse")
    col3.metric("Available Capacity", f"{avail_cap:,} seats", "Available")
    col4.metric("Capacity Alerts", f"{overcrowded + warning_zones}", f"{overcrowded} Overcrowded", delta_color="inverse" if overcrowded > 0 else "off")
    col5.metric("Active Security Alarms", f"{sec_stats['active_alerts']}", f"{crit_sec} Critical Alarm" if crit_sec > 0 else "Perimeter Secure", delta_color="inverse" if crit_sec > 0 else "normal")

    st.divider()

    # Layout: Left = Building Capacity vs Occupancy; Right = Status Distribution
    left, right = st.columns([1.3, 1])

    with left:
        st.markdown("#### Building Headcount vs Rated Capacity")
        b_data = snapshot.get("building_breakdown", [])
        if b_data:
            b_df = pd.DataFrame(b_data)
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(
                name="Current Occupancy",
                x=b_df["building"],
                y=b_df["occupancy"],
                marker_color="#38bdf8",
                text=b_df["occupancy"],
                textposition="auto"
            ))
            fig_bar.add_trace(go.Bar(
                name="Total Capacity",
                x=b_df["building"],
                y=b_df["capacity"],
                marker_color="rgba(148, 163, 184, 0.35)",
                text=b_df["capacity"],
                textposition="auto"
            ))
            fig_bar.update_layout(
                barmode="group",
                height=320,
                margin=dict(t=20, b=20, l=10, r=10),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig_bar, use_container_width=True)

    with right:
        st.markdown("#### Zone Operational Status Breakdown")
        zones_df = snapshot.get("zones_snapshot", pd.DataFrame())
        if not zones_df.empty and "status" in zones_df.columns:
            status_counts = zones_df["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]

            status_colors = {
                "Optimal (25-79%)": "#28a745",
                "Underutilized (<25%)": "#17a2b8",
                "Warning (>=80%)": "#ffc107",
                "Overcrowded (>=100%)": "#dc3545"
            }

            fig_donut = px.pie(
                status_counts,
                values="Count",
                names="Status",
                color="Status",
                color_discrete_map=status_colors,
                hole=0.45
            )
            fig_donut.update_layout(height=320, margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_donut, use_container_width=True)

    st.divider()

    # Real-Time Zone Telemetry Table with visual indicators
    st.markdown("#### Real-Time Zone Occupancy Telemetry")
    if not zones_df.empty:
        display_df = zones_df[[
            "building", "floor", "zone", "occupancy_count", "capacity", "utilization_pct", "status"
        ]].copy()
        display_df.columns = [
            "Building", "Floor", "Zone Name", "Occupancy (Headcount)", "Capacity", "Utilization (%)", "Status"
        ]

        st.dataframe(
            display_df,
            column_config={
                "Utilization (%)": st.column_config.ProgressColumn(
                    "Utilization (%)",
                    help="Occupancy percentage against rated room capacity",
                    format="%.1f%%",
                    min_value=0,
                    max_value=120
                )
            },
            use_container_width=True,
            hide_index=True
        )
