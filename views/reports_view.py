"""
Maintenance Reporting & Data Export View.
Generates downloadable executive PDF reports and CSV exports for inventory,
telemetry, predictions, work orders, and alerts.
"""

from datetime import datetime
import streamlit as st
import pandas as pd
from reports.report_generator import generate_executive_maintenance_pdf, get_csv_export_bytes
from modules.equipment_health import get_latest_fleet_health


def render_reports():
    st.subheader("📑 Predictive Maintenance Reports & Data Exporter")
    st.caption("Generate executive PDF reports for facility leadership and export operational datasets for external auditing.")

    tab_pdf, tab_csv = st.tabs(["Executive PDF Report", "CSV Data Exporters"])

    # --- TAB 1: EXECUTIVE PDF ---
    with tab_pdf:
        st.markdown("#### Campus Predictive Maintenance Executive Summary (PDF)")
        st.write("Generate a professionally formatted PDF executive report containing:")
        st.markdown("""
        - **Fleet Condition Index:** Overall campus health score, critical asset tallies, and KPI cards.
        - **Asset Inventory & Health Matrix:** Tabular status, vibration readings, and primary risk factors.
        - **Maintenance AI Agent Recommendations:** Prioritized action items, supporting telemetry evidence, and suggested interventions.
        - **Active Work Orders & Critical Alarms:** Breakdown of open maintenance work orders and pending triage items.
        - **Transparency Disclaimers:** Explicit provenance statements regarding benchmark datasets and simulated campus telemetry.
        """)

        col_dl, col_space = st.columns([1.5, 2])
        with col_dl:
            if st.button("📄 Generate Executive PDF Report", type="primary"):
                with st.spinner("Compiling fleet metrics and generating ReportLab PDF..."):
                    pdf_data = generate_executive_maintenance_pdf()
                    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                    file_name = f"Infosys_FacilityOps_Maintenance_Report_{timestamp_str}.pdf"

                    st.download_button(
                        label="⬇️ Download Executive Report (PDF)",
                        data=pdf_data,
                        file_name=file_name,
                        mime="application/pdf"
                    )
                    st.success(f"Report compiled successfully ({len(pdf_data):,} bytes)! Click button above to download.")

    # --- TAB 2: CSV EXPORTS ---
    with tab_csv:
        st.markdown("#### Operational CSV Data Exports")
        st.write("Download persistent database tables and analysis outputs in standardized CSV format.")

        e1, e2 = st.columns(2)
        with e1:
            st.markdown("##### 1. Asset Inventory")
            st.caption("Registered machinery, location metadata, and scheduled service dates.")
            assets_csv = get_csv_export_bytes("assets")
            st.download_button("Export Asset Inventory (CSV)", assets_csv, "campus_assets.csv", "text/csv")

            st.markdown("##### 2. Sensor Telemetry Feed")
            st.caption("Historical multi-sensor telemetry readings (temp, vibration, pressure, current, energy, rpm).")
            telem_csv = get_csv_export_bytes("telemetry")
            st.download_button("Export Sensor Telemetry (CSV)", telem_csv, "sensor_telemetry.csv", "text/csv")

        with e2:
            st.markdown("##### 3. Fleet Health & ML Predictions")
            st.caption("Health scores, categories, and calculated failure risk percentages.")
            health_csv = get_csv_export_bytes("fleet_health")
            st.download_button("Export Fleet Health Scores (CSV)", health_csv, "fleet_health_scores.csv", "text/csv")

            st.markdown("##### 4. Maintenance Work Orders")
            st.caption("Complete maintenance ticketing log, technician assignments, and resolution notes.")
            wo_csv = get_csv_export_bytes("work_orders")
            st.download_button("Export Work Orders (CSV)", wo_csv, "maintenance_work_orders.csv", "text/csv")

            st.markdown("##### 5. Alerts & Alarm History")
            st.caption("Operational alarms, acknowledging audit trails, and resolution timestamps.")
            alt_csv = get_csv_export_bytes("alerts")
            st.download_button("Export Alerts History (CSV)", alt_csv, "campus_alerts.csv", "text/csv")
