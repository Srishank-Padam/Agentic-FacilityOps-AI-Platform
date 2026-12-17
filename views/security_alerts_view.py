"""
Security Alerts Page View.
Provides security operations incident management, alert status lifecycle transitions
(New -> Acknowledged -> Under Investigation -> Resolved -> Escalated),
officer assignments, and chronological investigation audit logs.
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from modules.security_alert_manager import (
    get_security_alerts,
    get_security_alert_by_id,
    update_security_alert_status,
    add_investigation_note,
    get_investigations_for_alert,
    get_security_alert_stats
)


def render_security_alerts():
    st.subheader("🚨 Campus Security Alerts & Incident Management")
    st.caption("Manage active physical security alarms, dispatch patrols, update incident investigation notes, and audit compliance.")

    stats = get_security_alert_stats()

    # Operations Center KPI Strip
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Incidents", f"{stats['total_alerts']}", "Recorded")
    col2.metric("Active Triage", f"{stats['active_alerts']}", "Action Required" if stats['active_alerts'] > 0 else "All Clear", delta_color="inverse" if stats['active_alerts'] > 0 else "normal")
    col3.metric("Critical Alarms", f"{stats['critical_active']}", "Priority 1" if stats['critical_active'] > 0 else "None", delta_color="inverse" if stats['critical_active'] > 0 else "off")
    col4.metric("Under Investigation", f"{stats['under_investigation']}", "Active Patrol")
    col5.metric("Resolved Incidents", f"{stats['resolved_alerts']}", "Audited & Closed")

    st.divider()

    # Alerts Triage Grid & Details
    col_list, col_action = st.columns([1.4, 1.1])

    with col_list:
        st.markdown("#### Security Incident Queue")

        flt1, flt2 = st.columns(2)
        status_filter = flt1.selectbox(
            "Filter Status",
            ["All", "New", "Acknowledged", "Under Investigation", "Resolved", "Escalated"],
            key="sec_alt_status_flt"
        )
        sev_filter = flt2.selectbox(
            "Filter Severity",
            ["All", "Critical", "High", "Medium", "Low"],
            key="sec_alt_sev_flt"
        )

        alerts_df = get_security_alerts(
            status=status_filter if status_filter != "All" else None,
            severity=sev_filter if sev_filter != "All" else None
        )

        if alerts_df.empty:
            st.info("No security alerts matching selected criteria.")
            selected_alert_id = None
        else:
            disp_alerts = alerts_df[[
                "alert_id", "severity", "alert_type", "building", "zone", "status", "assigned_officer", "timestamp"
            ]].copy()
            disp_alerts.columns = [
                "Alert ID", "Severity", "Incident Type", "Building", "Zone", "Status", "Officer", "Timestamp"
            ]

            st.dataframe(disp_alerts, use_container_width=True, hide_index=True)

            alert_ids = alerts_df["alert_id"].tolist()
            selected_alert_id = st.selectbox("Select Alert ID to Inspect or Update", alert_ids, key="sel_sec_alert")

    with col_action:
        st.markdown("#### Incident Response & Investigation")

        if selected_alert_id:
            alert = get_security_alert_by_id(selected_alert_id)
            if alert:
                # Severity badge
                sev_color = "#dc3545" if alert["severity"] == "Critical" else "#e76f51" if alert["severity"] == "High" else "#ffc107"
                st.markdown(
                    f"<div style='background-color:{sev_color}; color:#ffffff; padding:6px 12px; border-radius:6px; font-weight:bold; margin-bottom:10px;'>"
                    f"{alert['severity'].upper()} ALARM: {alert['alert_type']} ({alert['alert_id']})</div>",
                    unsafe_allow_html=True
                )

                st.markdown(f"**Location:** `{alert['building']}` - `{alert['floor']}` ({alert['zone']})")
                st.markdown(f"**Trigger Time:** `{alert['timestamp']}`")
                st.markdown(f"**Credential Involved:** `{alert['credential_ref']}`")
                st.markdown(f"**Current Status:** `{alert['status']}` | **Assigned Officer:** `{alert['assigned_officer']}`")
                st.markdown(f"**Incident Description:** {alert['description']}")

                with st.expander("🛡️ Operator Response Protocol", expanded=True):
                    st.write(alert["recommended_action"])

                st.divider()

                # Action Workflow: Update Status
                st.markdown("##### Update Alert Lifecycle")
                new_status = st.selectbox(
                    "Transition Status To",
                    ["New", "Acknowledged", "Under Investigation", "Resolved", "Escalated"],
                    index=["New", "Acknowledged", "Under Investigation", "Resolved", "Escalated"].index(alert["status"]),
                    key="sec_new_status"
                )
                officer_input = st.text_input(
                    "Officer Name / Badge ID",
                    value=alert["assigned_officer"] if alert["assigned_officer"] != "Unassigned" else "Inspector V. Sharma",
                    key="sec_officer_input"
                )
                status_notes = st.text_area("Status Transition Notes", placeholder="e.g. CCTV verified, perimeter secured.", key="sec_status_notes")

                if st.button("Apply Status Transition", type="primary", key="btn_apply_sec_status"):
                    update_security_alert_status(selected_alert_id, new_status, officer_input, status_notes)
                    st.success(f"Alert {selected_alert_id} updated to '{new_status}'!")
                    st.rerun()

                st.divider()

                # Investigation Audit Trail
                st.markdown("##### Investigation Audit Trail")
                investigations = get_investigations_for_alert(selected_alert_id)
                if investigations:
                    for inv in investigations:
                        with st.container(border=True):
                            st.caption(f"🕒 {inv['timestamp']} | **{inv['officer_name']}** ({inv['action_taken']})")
                            st.write(inv["notes"])
                else:
                    st.caption("No investigation notes logged yet.")

                # Add Note form
                with st.expander("➕ Log New Investigation Note"):
                    action_label = st.text_input("Action Taken", "Physical Patrol Check", key="new_inv_action")
                    note_body = st.text_area("Investigation Observations", key="new_inv_notes")
                    if st.button("Submit Audit Note", key="btn_submit_inv"):
                        if note_body.strip():
                            add_investigation_note(selected_alert_id, officer_input, action_label, note_body)
                            st.success("Investigation note appended to audit trail.")
                            st.rerun()
                        else:
                            st.warning("Please enter notes before submitting.")
        else:
            st.info("Select an alert from the queue to review details and take action.")
