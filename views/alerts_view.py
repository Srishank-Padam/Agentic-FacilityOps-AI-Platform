"""
Alert & Notification Management View.
Real-time operational alert hub with acknowledge/resolve state machine,
severity classification, and direct work order escalation.
"""

import streamlit as st
import pandas as pd
from modules.alert_manager import get_all_alerts, acknowledge_alert, resolve_alert, get_alert_stats
from modules.work_order_manager import create_work_order


def render_alerts():
    st.subheader("🔔 Alerts & Incident Notifications")
    st.caption("Active operational alarms triggered by health deviations, vibration spikes, and ML failure risk escalations.")

    stats = get_alert_stats()
    a1, a2, a3, a4 = st.columns(4)
    a1.metric("Total Alerts", f"{stats['total']}")
    a2.metric("Active Alarms", f"{stats['active']}", delta="Needs Triage" if stats['active'] > 0 else "All Clear", delta_color="inverse" if stats['active'] > 0 else "off")
    a3.metric("Acknowledged", f"{stats['acknowledged']}")
    a4.metric("Resolved", f"{stats['resolved']}")

    st.divider()

    f1, f2 = st.columns(2)
    sel_status = f1.selectbox("Filter Status", ["All Statuses", "Active", "Acknowledged", "Resolved"], key="alert_filter_status")
    sel_sev = f2.selectbox("Filter Severity", ["All Severities", "Critical", "High", "Medium", "Low"], key="alert_filter_sev")

    alerts_df = get_all_alerts(status=sel_status, severity=sel_sev)

    st.caption(f"Displaying {len(alerts_df)} alert record(s).")

    if alerts_df.empty:
        st.success("✅ No alerts match the selected filter criteria.")
        return

    for idx, alt in alerts_df.iterrows():
        sev_color = {
            "Critical": "#dc3545",
            "High": "#fd7e14",
            "Medium": "#ffc107",
            "Low": "#17a2b8"
        }.get(alt["severity"], "#6c757d")

        status_badge = {
            "Active": "🔴 Active",
            "Acknowledged": "🟡 Acknowledged",
            "Resolved": "🟢 Resolved"
        }.get(alt["status"], alt["status"])

        with st.container(border=True):
            c_info, c_badge = st.columns([4, 1.2])
            c_info.markdown(f"### {alt['alert_id']} — {alt['category']}")
            c_info.caption(f"**Asset:** `{alt['asset_id']}` | **Triggered:** `{alt['timestamp']}`")
            c_badge.markdown(f"<div style='background-color:{sev_color}; color:white; padding:4px 10px; border-radius:6px; text-align:center; font-weight:bold;'>{alt['severity']} Severity</div>", unsafe_allow_html=True)
            c_badge.caption(f"Status: **{status_badge}**")

            st.write(f"**Condition:** {alt['description']}")
            st.write(f"**Recommended Action:** {alt['recommended_action']}")

            if alt["resolved_at"]:
                st.caption(f"Resolved at: `{alt['resolved_at']}`")

            # Action Controls
            b_ack, b_res, b_wo, _ = st.columns([1, 1, 1.5, 2])
            if alt["status"] == "Active":
                if b_ack.button("👁️ Acknowledge", key=f"ack_btn_{alt['alert_id']}"):
                    acknowledge_alert(alt["alert_id"])
                    st.success(f"Alert {alt['alert_id']} acknowledged.")
                    st.rerun()

            if alt["status"] in ["Active", "Acknowledged"]:
                if b_res.button("✅ Resolve", key=f"res_btn_{alt['alert_id']}"):
                    resolve_alert(alt["alert_id"])
                    st.success(f"Alert {alt['alert_id']} marked as Resolved.")
                    st.rerun()

                if b_wo.button("📋 Escalate to Work Order", key=f"wo_btn_{alt['alert_id']}"):
                    new_wo = create_work_order({
                        "asset_id": alt["asset_id"],
                        "equipment_name": f"Equipment {alt['asset_id']}",
                        "reported_issue": f"Escalated from {alt['alert_id']}: {alt['description']}",
                        "priority": alt["severity"],
                        "assigned_technician": "Campus Operations Rapid Response",
                        "status": "Assigned",
                        "resolution_notes": f"Recommended action: {alt['recommended_action']}"
                    })
                    acknowledge_alert(alt["alert_id"])
                    st.success(f"Work order **{new_wo}** created and dispatched!")
                    st.rerun()

    st.caption("Notification Delivery Notice: In-app notifications are fully operational. External SMS/Email/IoT gateway dispatchers are simulated in this prototype.")
