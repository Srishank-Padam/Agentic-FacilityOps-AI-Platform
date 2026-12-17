"""
Security Reports Page View.
Allows generating and downloading executive PDF reports and CSV datasets
for occupancy analytics, space utilization, physical access events, security alerts, and investigations.
"""

import streamlit as st
from datetime import datetime

from reports.report_generator import generate_occupancy_security_pdf, get_csv_export_bytes


def render_security_reports():
    st.subheader("📄 Occupancy & Security Executive Reports & Exports")
    st.caption("Generate publication-ready PDF audit briefs, access logs, and CSV data dumps for facility intelligence.")

    # Two column layout: Left = Executive PDF; Right = CSV Exports
    col_pdf, col_csv = st.columns([1.1, 1.2])

    with col_pdf:
        with st.container(border=True):
            st.markdown("#### 📑 Executive PDF Report")
            st.write(
                "Generate an executive ReportLab PDF synthesizing campus headcount metrics, "
                "tower space utilization, active physical security alarms, and explainable AI agent findings."
            )
            st.markdown(
                "- **Includes:** Headcount KPIs, Tower Utilization Table, Occupancy Agent Advice, Security Alarm Audit.\n"
                "- **Compliance:** Formatted with pseudonymous data references and enterprise disclaimer."
            )

            if st.button("Generate Executive PDF Brief", type="primary", key="btn_gen_sec_pdf"):
                with st.spinner("Compiling occupancy metrics and generating ReportLab PDF..."):
                    try:
                        pdf_data = generate_occupancy_security_pdf()
                        st.session_state["sec_pdf_ready"] = pdf_data
                        st.success("Executive PDF report generated successfully!")
                    except Exception as e:
                        st.error(f"Error generating PDF: {str(e)}")

            if "sec_pdf_ready" in st.session_state:
                st.download_button(
                    label="⬇️ Download Occupancy & Security PDF",
                    data=st.session_state["sec_pdf_ready"],
                    file_name=f"Campus_Occupancy_Security_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    key="download_sec_pdf"
                )

    with col_csv:
        with st.container(border=True):
            st.markdown("#### 📊 CSV Data Exports")
            st.write("Export verified relational data tables for external SIEM integration, Excel audits, or compliance reporting.")

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Occupancy Telemetry**")
                st.caption("Historical zone headcounts & capacities")
                occ_csv = get_csv_export_bytes("occupancy")
                st.download_button(
                    label="⬇️ Occupancy CSV",
                    data=occ_csv,
                    file_name="campus_occupancy_telemetry.csv",
                    mime="text/csv",
                    key="dl_occ_csv"
                )

                st.markdown("**Security Alerts**")
                st.caption("Alarms, severities & lifecycle states")
                alt_csv = get_csv_export_bytes("security_alerts")
                st.download_button(
                    label="⬇️ Security Alerts CSV",
                    data=alt_csv,
                    file_name="campus_security_alerts.csv",
                    mime="text/csv",
                    key="dl_sec_alt_csv"
                )

            with c2:
                st.markdown("**Physical Access Logs**")
                st.caption("Turnstiles, doors & swipe results")
                evt_csv = get_csv_export_bytes("access_events")
                st.download_button(
                    label="⬇️ Access Events CSV",
                    data=evt_csv,
                    file_name="campus_access_events.csv",
                    mime="text/csv",
                    key="dl_acc_evt_csv"
                )

                st.markdown("**Investigation Audits**")
                st.caption("Officer notes & action timestamps")
                inv_csv = get_csv_export_bytes("security_investigations")
                st.download_button(
                    label="⬇️ Investigations CSV",
                    data=inv_csv,
                    file_name="security_investigation_audit_trail.csv",
                    mime="text/csv",
                    key="dl_inv_csv"
                )
