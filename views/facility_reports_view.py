"""
Centralized Facility Intelligence Reporting View (Milestone 4).
Generates all 7 enterprise PDF reports with Building, Domain, Priority, and Date Range filters,
provides multi-domain CSV exports, and tracks persisted report metadata history.
"""

from datetime import datetime
import streamlit as st
import pandas as pd

from reports.report_generator import (
    REPORT_TYPES,
    generate_facility_intelligence_pdf,
    get_csv_export_bytes,
    get_report_history
)
from modules.energy_agent import load_energy_dataset


def render_facility_reports():
    st.subheader("📄 Centralized Facility Intelligence Reports")
    st.caption(
        "Generate branded executive PDF reports across all 4 facility domains and 5 agents, "
        "with page numbers, embedded charts, filters, and relational CSV exports."
    )

    tab_pdf, tab_csv, tab_hist = st.tabs([
        "PDF Report Generator (7 Reports)",
        "Enterprise CSV Exports",
        "Report Generation History"
    ])

    with tab_pdf:
        st.markdown("#### Configure & Compile Intelligence Report")

        energy_df = load_energy_dataset()
        min_d = energy_df["date"].min() if not energy_df.empty else datetime.now().date()
        max_d = energy_df["date"].max() if not energy_df.empty else datetime.now().date()

        with st.container(border=True):
            c1, c2, c3 = st.columns(3)
            report_type = c1.selectbox("Report Type", REPORT_TYPES, key="m4_rep_type")
            building_flt = c2.selectbox(
                "Building Filter",
                ["All Buildings", "Infosys Tower A", "Infosys Tower B", "Infosys Tower C", "Infosys Training Centre"],
                key="m4_rep_bldg"
            )
            domain_flt = c3.selectbox(
                "Intelligence Domain",
                ["All Domains", "Energy", "Predictive Maintenance", "Occupancy & Space", "Physical Security", "Cross-Domain"],
                key="m4_rep_dom"
            )

            c4, c5 = st.columns(2)
            priority_flt = c4.selectbox(
                "Priority Filter",
                ["All Priorities", "Critical", "High", "Medium", "Low"],
                key="m4_rep_prio"
            )
            date_rng = c5.date_input("Date Range Scope", value=(min_d, max_d), key="m4_rep_dates")
            if isinstance(date_rng, (list, tuple)) and len(date_rng) == 2:
                date_str = f"{date_rng[0]} to {date_rng[1]}"
            else:
                date_str = str(date_rng)

        if st.button("📑 Compile Enterprise PDF Report", type="primary", key="btn_compile_m4_pdf"):
            with st.spinner(f"Compiling '{report_type}' with embedded charts & page numbering..."):
                try:
                    pdf_bytes = generate_facility_intelligence_pdf(
                        report_type=report_type,
                        building_filter=building_flt,
                        domain_filter=domain_flt,
                        priority_filter=priority_flt,
                        date_range=date_str,
                        persist_metadata=True
                    )
                    st.session_state["m4_pdf_bytes"] = pdf_bytes
                    st.session_state["m4_pdf_name"] = (
                        f"FacilityOps_{report_type.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                    )
                    st.success(f"Report '{report_type}' compiled cleanly ({len(pdf_bytes):,} bytes)!")
                except Exception as exc:
                    st.error(f"Failed to compile PDF report: {exc}")

        if "m4_pdf_bytes" in st.session_state:
            st.download_button(
                label="⬇️ Download Compiled PDF Report",
                data=st.session_state["m4_pdf_bytes"],
                file_name=st.session_state.get("m4_pdf_name", "FacilityOps_Report.pdf"),
                mime="application/pdf",
                key="dl_m4_pdf"
            )

    with tab_csv:
        st.markdown("#### Relational Dataset CSV Exports (All Milestones)")
        col_a, col_b, col_c = st.columns(3)

        with col_a:
            st.markdown("**Milestone 4: Cost & Orchestration**")
            st.download_button("⬇️ Cost Recommendations (CSV)", get_csv_export_bytes("cost_recommendations"), "cost_recommendations.csv", "text/csv", key="csv_m4_cost")
            st.download_button("⬇️ Orchestration History (CSV)", get_csv_export_bytes("orchestration_runs"), "orchestration_runs.csv", "text/csv", key="csv_m4_orch")
            st.download_button("⬇️ Financial Assumptions (CSV)", get_csv_export_bytes("financial_assumptions"), "financial_assumptions.csv", "text/csv", key="csv_m4_assump")

        with col_b:
            st.markdown("**Milestones 1 & 2: Energy & Maintenance**")
            st.download_button("⬇️ Energy Utility Telemetry (CSV)", get_csv_export_bytes("energy"), "energy_telemetry.csv", "text/csv", key="csv_m4_energy")
            st.download_button("⬇️ Campus Assets Inventory (CSV)", get_csv_export_bytes("assets"), "campus_assets.csv", "text/csv", key="csv_m4_assets")
            st.download_button("⬇️ Fleet Health Scores (CSV)", get_csv_export_bytes("fleet_health"), "fleet_health_scores.csv", "text/csv", key="csv_m4_health")
            st.download_button("⬇️ Maintenance Work Orders (CSV)", get_csv_export_bytes("work_orders"), "work_orders.csv", "text/csv", key="csv_m4_wo")

        with col_c:
            st.markdown("**Milestone 3: Occupancy & Security**")
            st.download_button("⬇️ Occupancy Readings (CSV)", get_csv_export_bytes("occupancy"), "occupancy_readings.csv", "text/csv", key="csv_m4_occ")
            st.download_button("⬇️ Physical Access Events (CSV)", get_csv_export_bytes("access_events"), "access_events.csv", "text/csv", key="csv_m4_acc")
            st.download_button("⬇️ Security Alerts (CSV)", get_csv_export_bytes("security_alerts"), "security_alerts.csv", "text/csv", key="csv_m4_sec_alt")
            st.download_button("⬇️ Security Investigations (CSV)", get_csv_export_bytes("security_investigations"), "security_investigations.csv", "text/csv", key="csv_m4_sec_inv")

    with tab_hist:
        st.markdown("#### Generated Report Audit History")
        hist_df = get_report_history(limit=30)
        if not hist_df.empty:
            st.dataframe(hist_df, use_container_width=True, hide_index=True)
        else:
            st.info("No reports generated via Milestone 4 Reporting Hub yet.")
