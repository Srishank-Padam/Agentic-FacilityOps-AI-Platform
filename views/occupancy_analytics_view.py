"""
Occupancy Analytics Page View.
Provides in-depth time-series trends (hourly, daily, weekly), space utilization comparisons,
capacity threshold monitoring, and CSV dataset ingestion.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.occupancy_data_loader import load_occupancy_from_db
from modules.occupancy_analytics import compute_time_trends, compute_space_utilization
from modules.occupancy_validation import validate_occupancy_dataframe
from database.database import get_connection


def render_occupancy_analytics():
    st.subheader("📈 Occupancy Analytics & Space Utilization")
    st.caption("Deep-dive historical trends, diurnal curves, floor-level space utilization, and capacity threshold tracking.")

    # Ingestion or Exploration Tabs
    sub_tab_analytics, sub_tab_capacity, sub_tab_upload = st.tabs([
        "Trend Analytics & Utilization",
        "Capacity Monitoring & Breaches",
        "CSV Ingestion & Validation"
    ])

    df = load_occupancy_from_db()

    with sub_tab_analytics:
        if df.empty:
            st.warning("No occupancy records found in database. Ingest telemetry data first.")
            return

        # Interactive Filters
        c_filter1, c_filter2, c_filter3 = st.columns(3)
        buildings = ["All Buildings"] + sorted(df["building"].unique().tolist())
        sel_bldg = c_filter1.selectbox("Filter Building", buildings, key="occ_an_bldg")

        filtered_df = df.copy()
        if sel_bldg != "All Buildings":
            filtered_df = filtered_df[filtered_df["building"] == sel_bldg]

        floors = ["All Floors"] + sorted(filtered_df["floor"].unique().tolist())
        sel_floor = c_filter2.selectbox("Filter Floor", floors, key="occ_an_floor")
        if sel_floor != "All Floors":
            filtered_df = filtered_df[filtered_df["floor"] == sel_floor]

        zones = ["All Zones"] + sorted(filtered_df["zone"].unique().tolist())
        sel_zone = c_filter3.selectbox("Filter Zone", zones, key="occ_an_zone")
        if sel_zone != "All Zones":
            filtered_df = filtered_df[filtered_df["zone"] == sel_zone]

        # Compute Trends & Space Metrics
        time_data = compute_time_trends(filtered_df)
        space_data = compute_space_utilization(filtered_df)

        st.divider()

        # 1. Hourly Trend Analysis: Weekday vs Weekend Diurnal Curve
        st.markdown("#### Diurnal Hourly Occupancy Curve (Weekday vs. Weekend)")
        st.caption("Illustrates the arrival surge (8:30 AM), lunch rush (12:30–14:00), departure taper (18:00), and baseline night/weekend load.")

        hourly_df = time_data.get("hourly_trend", pd.DataFrame())
        if not hourly_df.empty:
            fig_hourly = px.line(
                hourly_df,
                x="hour",
                y="occupancy_count",
                color="day_type",
                color_discrete_map={"Weekday": "#38bdf8", "Weekend": "#94a3b8"},
                markers=True,
                labels={"hour": "Hour of Day (24h)", "occupancy_count": "Avg Occupants", "day_type": "Day Type"}
            )
            fig_hourly.update_layout(
                height=340,
                xaxis=dict(tickmode="linear", tick0=0, dtick=2),
                margin=dict(t=20, b=20, l=10, r=10)
            )
            st.plotly_chart(fig_hourly, use_container_width=True)

        col_trend_l, col_trend_r = st.columns(2)

        with col_trend_l:
            st.markdown("#### Daily Average Occupancy Trend (14-Day View)")
            daily_df = time_data.get("daily_trend", pd.DataFrame())
            if not daily_df.empty:
                fig_daily = px.area(
                    daily_df,
                    x="date",
                    y="occupancy_count",
                    color="building",
                    labels={"date": "Date", "occupancy_count": "Avg Occupants"}
                )
                fig_daily.update_layout(height=300, margin=dict(t=20, b=20, l=10, r=10))
                st.plotly_chart(fig_daily, use_container_width=True)

        with col_trend_r:
            st.markdown("#### Space Utilization by Floor (Core Working Hours)")
            floor_df = space_data.get("floor_metrics", pd.DataFrame())
            if not floor_df.empty:
                fig_floor = px.bar(
                    floor_df,
                    x="floor",
                    y="utilization_pct",
                    color="building",
                    barmode="group",
                    text_auto=".1f",
                    labels={"floor": "Floor Level", "utilization_pct": "Utilization (%)"}
                )
                fig_floor.update_layout(height=300, margin=dict(t=20, b=20, l=10, r=10))
                st.plotly_chart(fig_floor, use_container_width=True)

        st.divider()

        # Zone Utilization Ranking
        st.markdown("#### Zone Utilization Ranking (Average Work-Hours 09:00–17:00)")
        st.caption("Utilization percentage across individual campus spaces during business hours (09:00–17:00).")
        zone_df = space_data.get("zone_metrics", pd.DataFrame())
        if not zone_df.empty:
            zone_plot_df = zone_df.copy()
            bldg_short = zone_plot_df["building"].str.replace("Infosys ", "")
            zone_plot_df["location_zone"] = bldg_short + " [" + zone_plot_df["floor"] + "] - " + zone_plot_df["zone"]

            c_rank_info, c_rank_toggle = st.columns([2.2, 1.8])
            ranking_mode = c_rank_toggle.radio(
                "Ranking View Mode",
                ["Specific Location (All Spaces)", "Zone Type Campus Average"],
                horizontal=True,
                key="zone_rank_view_mode"
            )

            if ranking_mode == "Zone Type Campus Average":
                plot_data = zone_plot_df.groupby("zone").agg(
                    avg_utilization_pct=("avg_utilization_pct", "mean")
                ).round(1).reset_index()
                plot_y = "zone"
                y_label = "Campus Zone Category"
            else:
                plot_data = zone_plot_df.copy()
                plot_y = "location_zone"
                y_label = "Specific Campus Space"

            def get_color(val):
                if val < 25.0:
                    return "Underutilized (<25%)"
                elif val >= 80.0:
                    return "High Load (>=80%)"
                return "Optimal (25-79%)"

            plot_data["Status Group"] = plot_data["avg_utilization_pct"].apply(get_color)
            plot_data = plot_data.sort_values("avg_utilization_pct", ascending=True)

            color_map = {
                "Underutilized (<25%)": "#17a2b8",
                "Optimal (25-79%)": "#28a745",
                "High Load (>=80%)": "#e76f51"
            }

            fig_zone = px.bar(
                plot_data,
                x="avg_utilization_pct",
                y=plot_y,
                color="Status Group",
                color_discrete_map=color_map,
                orientation="h",
                text="avg_utilization_pct",
                text_auto=".1f",
                labels={"avg_utilization_pct": "Avg Work-Hour Utilization (%)", plot_y: y_label}
            )
            fig_zone.update_traces(textposition="outside")
            chart_height = 560 if ranking_mode != "Zone Type Campus Average" else 380
            fig_zone.update_layout(
                height=chart_height,
                xaxis=dict(range=[0, 115], ticksuffix="%"),
                margin=dict(t=20, b=20, l=10, r=10)
            )
            st.plotly_chart(fig_zone, use_container_width=True)

    with sub_tab_capacity:
        st.markdown("#### Capacity Threshold Monitoring & Historical Breaches")
        st.caption("Zones approaching rated thresholds (Warning at 80%) or exceeding life-safety building limits (Critical at 100%).")

        space_data = compute_space_utilization(df)
        breaches = space_data.get("historical_breaches", pd.DataFrame())

        m1, m2, m3 = st.columns(3)
        total_breaches = len(breaches)
        worst_breach = breaches["breach_pct"].max() if not breaches.empty else 0.0
        affected_zones = breaches["zone"].nunique() if not breaches.empty else 0

        m1.metric("Historical Breaches Logged", f"{total_breaches}", "Over Capacity", delta_color="inverse" if total_breaches > 0 else "off")
        m2.metric("Peak Overcrowding Rate", f"{worst_breach:.1f}%", "Above Fire Limit" if worst_breach > 100 else "Nominal", delta_color="inverse" if worst_breach > 100 else "normal")
        m3.metric("Affected Campus Zones", f"{affected_zones}", "Zones Flagged")

        st.divider()

        if not breaches.empty:
            st.markdown("##### Detailed Historical Breach Events Log")
            disp_breaches = breaches[[
                "timestamp", "building", "floor", "zone", "occupancy_count", "capacity", "over_by", "breach_pct"
            ]].copy()
            disp_breaches.columns = [
                "Timestamp", "Building", "Floor", "Zone Name", "Occupancy", "Capacity", "Over Capacity By", "Breach (%)"
            ]
            st.dataframe(disp_breaches, use_container_width=True, hide_index=True)
        else:
            st.success("No capacity breaches detected in historical records.")

    with sub_tab_upload:
        st.markdown("#### Upload Custom Occupancy Telemetry CSV")
        st.caption("Upload external sensor feeds or simulated records to validate schema, check capacity limits, and persist to SQLite.")

        uploaded_file = st.file_uploader("Upload Occupancy CSV", type=["csv"], key="occ_uploader")
        st.info("Required schema: `timestamp`, `building`, `floor`, `zone`, `occupancy_count`, `capacity`, `occupancy_source`")

        if uploaded_file is not None:
            try:
                raw_upload = pd.read_csv(uploaded_file)
                st.write(f"Uploaded `{uploaded_file.name}` ({len(raw_upload)} rows). Running validator...")

                valid_df, invalid_df, summary = validate_occupancy_dataframe(raw_upload)

                if summary["status"] == "error":
                    st.error(f"❌ Validation Failed: {summary.get('message', '')}")
                    for issue in summary.get("issues", []):
                        st.write(f"- {issue}")
                else:
                    st.success(f"✅ Validation Complete: {summary['valid_records']} valid records, {summary['invalid_records']} rejected.")
                    if summary["issues"]:
                        with st.expander("Diagnostic Notes & Warnings"):
                            for issue in summary["issues"]:
                                st.write(f"- {issue}")

                    st.dataframe(valid_df.head(10), use_container_width=True)

                    if st.button("Save Validated Records to SQLite Database", type="primary"):
                        conn = get_connection()
                        valid_df.to_sql("occupancy_readings", conn, if_exists="append", index=False)
                        conn.close()
                        st.success(f"Successfully saved {len(valid_df)} records to `occupancy_readings` table!")
                        st.rerun()

            except Exception as e:
                st.error(f"Failed to parse CSV: {str(e)}")
