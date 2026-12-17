"""
Access Monitoring Page View.
Visualizes physical access control event telemetry, door contact sensor alarms,
credential swipe throughput, and security filters.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from modules.occupancy_data_loader import load_access_events_from_db
from modules.access_monitoring import get_access_point_activity_summary


def render_access_monitoring():
    st.subheader("🚪 Access Control & Physical Security Monitoring")
    st.caption("Live badge reader telemetry, turnstile throughput, door contact status, and perimeter sensor alarm feeds.")

    events_df = load_access_events_from_db(limit=1000)

    if events_df.empty:
        st.warning("No physical access events found. Ingest access control logs first.")
        return

    # Security Telemetry KPI Strip
    total_events = len(events_df)
    granted_count = len(events_df[events_df["access_result"] == "Granted"])
    denied_count = len(events_df[events_df["access_result"] == "Denied"])
    forced_count = len(events_df[events_df["door_state"] == "Forced Open"])
    held_count = len(events_df[events_df["door_state"] == "Door Held Open"])

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Swipes Logged", f"{total_events:,}", "Recent Events")
    col2.metric("Granted Entries", f"{granted_count:,}", f"{round(granted_count/total_events*100, 1)}% authorized")
    col3.metric("Denied Swipes", f"{denied_count}", f"{round(denied_count/total_events*100, 1)}% rate", delta_color="inverse" if denied_count > 10 else "normal")
    col4.metric("Forced Door Alarms", f"{forced_count}", "Intrusion Alarm" if forced_count > 0 else "Normal", delta_color="inverse" if forced_count > 0 else "off")
    col5.metric("Door Held Open", f"{held_count}", ">60s Duration" if held_count > 0 else "Normal", delta_color="inverse" if held_count > 0 else "off")

    st.divider()

    # Visualizations: Left = Access Point Throughput; Right = Result / Door State Distribution
    col_chart_l, col_chart_r = st.columns([1.4, 1])

    with col_chart_l:
        st.markdown("#### Access Point Throughput & Activity")
        ap_summary = get_access_point_activity_summary(events_df)
        if not ap_summary.empty:
            fig_ap = px.bar(
                ap_summary.head(8),
                x="total_swipes",
                y="access_point",
                color="denied",
                color_continuous_scale="Reds",
                orientation="h",
                labels={"total_swipes": "Total Swipes", "access_point": "Access Point", "denied": "Denials"}
            )
            fig_ap.update_layout(height=320, margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_ap, use_container_width=True)

    with col_chart_r:
        st.markdown("#### Door Contact Sensor States")
        door_counts = events_df["door_state"].value_counts().reset_index()
        door_counts.columns = ["State", "Count"]

        door_colors = {
            "Normal": "#28a745",
            "Door Held Open": "#ffc107",
            "Forced Open": "#dc3545"
        }

        fig_door = px.pie(
            door_counts,
            values="Count",
            names="State",
            color="State",
            color_discrete_map=door_colors,
            hole=0.45
        )
        fig_door.update_layout(height=320, margin=dict(t=20, b=20, l=10, r=10))
        st.plotly_chart(fig_door, use_container_width=True)

    st.divider()

    # Access Event Log Feed with Interactive Filters
    st.markdown("#### Live Access Control Event Feed")

    f1, f2, f3, f4 = st.columns([1.5, 1.2, 1.2, 1.5])
    bldg_options = ["All Buildings"] + sorted(events_df["building"].unique().tolist())
    sel_bldg = f1.selectbox("Filter Building", bldg_options, key="acc_view_bldg")

    res_options = ["All Results", "Granted", "Denied"]
    sel_res = f2.selectbox("Filter Result", res_options, key="acc_view_res")

    state_options = ["All States", "Normal", "Forced Open", "Door Held Open"]
    sel_state = f3.selectbox("Filter Door State", state_options, key="acc_view_state")

    cred_search = f4.text_input("Search Credential Ref", placeholder="e.g. USER-1042", key="acc_view_cred")

    # Apply Filters
    feed_df = events_df.copy()
    if sel_bldg != "All Buildings":
        feed_df = feed_df[feed_df["building"] == sel_bldg]
    if sel_res != "All Results":
        feed_df = feed_df[feed_df["access_result"] == sel_res]
    if sel_state != "All States":
        feed_df = feed_df[feed_df["door_state"] == sel_state]
    if cred_search.strip():
        feed_df = feed_df[feed_df["credential_ref"].str.contains(cred_search.strip(), case=False, na=False)]

    disp_feed = feed_df[[
        "timestamp", "building", "floor", "zone", "access_point", "credential_ref", "direction", "access_result", "door_state"
    ]].copy()
    disp_feed.columns = [
        "Timestamp", "Building", "Floor", "Zone", "Access Point", "Credential Ref", "Direction", "Result", "Door State"
    ]

    st.dataframe(
        disp_feed.head(150),
        use_container_width=True,
        hide_index=True
    )
