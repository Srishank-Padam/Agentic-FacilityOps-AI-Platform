"""
Fault Detection & Diagnosis (FDD) View.
Presents rule-based physics of failure diagnoses, root-cause hypotheses,
sensor evidence, and provides 1-click work order escalation.
Strictly distinguishes between suspected faults and confirmed equipment failures.
"""

import streamlit as st
import pandas as pd
from modules.fault_diagnosis import get_fleet_active_diagnoses
from modules.work_order_manager import create_work_order
from modules.asset_management import get_all_assets


def render_fault_diagnosis():
    st.subheader("🔍 Intelligent Fault Detection & Diagnosis (FDD)")
    st.caption("Multi-sensor physics of failure signature matching, root-cause hypothesis generation, and evidence verification.")

    diagnoses = get_fleet_active_diagnoses()

    f1, f2 = st.columns([1, 1.5])
    all_categories = ["All Categories", "HVAC", "Water Pump", "Generator", "Elevator"]
    sel_cat = f1.selectbox("Filter by Category", all_categories, key="fdd_cat_filter")
    severity_filter = f2.multiselect("Filter by Severity", ["Critical", "High", "Medium", "Low"], default=["Critical", "High", "Medium"])

    filtered_diag = [
        d for d in diagnoses
        if (sel_cat == "All Categories" or d["category"] == sel_cat)
        and (d["severity"] in severity_filter)
    ]

    st.markdown(f"**Active Detected Conditions:** `{len(filtered_diag)} issue(s) identified across campus equipment.`")

    if not filtered_diag:
        st.success("✅ No active fault patterns matching selected filters.")
        return

    for idx, diag in enumerate(filtered_diag, 1):
        sev_color = {
            "Critical": "#dc3545",
            "High": "#fd7e14",
            "Medium": "#ffc107",
            "Low": "#17a2b8"
        }.get(diag["severity"], "#6c757d")

        with st.container(border=True):
            head_col, sev_col = st.columns([4, 1])
            head_col.markdown(f"### {idx}. {diag['condition']}")
            head_col.caption(f"**Asset:** {diag['asset_id']} — {diag['equipment_name']} | **Location:** {diag['building']} ({diag['floor']})")
            sev_col.markdown(f"<div style='background-color:{sev_color}; color:white; padding:6px 12px; border-radius:6px; text-align:center; font-weight:bold;'>{diag['severity']}</div>", unsafe_allow_html=True)
            sev_col.caption(f"Urgency: **{diag['urgency']}**")

            st.markdown(f"**Diagnostic Classification:** `{diag['diagnostic_status']}`")

            e_col, c_col = st.columns([1.2, 1.2])
            with e_col:
                st.markdown("**📊 Sensor Evidence:**")
                st.write(diag["evidence"])
                st.markdown("**🛠️ Recommended Engineering Investigation:**")
                st.write(diag["recommended_investigation"])

            with c_col:
                st.markdown("**🔬 Possible Root Causes (Hypotheses):**")
                for cause in diag["possible_causes"]:
                    st.markdown(f"- {cause}")

            st.divider()

            # 1-Click Work Order Creation Button
            btn_col, info_col = st.columns([1.5, 2.5])
            if btn_col.button(f"📋 Create Work Order for {diag['asset_id']}", key=f"fdd_wo_btn_{idx}_{diag['asset_id']}"):
                new_wo_id = create_work_order({
                    "asset_id": diag["asset_id"],
                    "equipment_name": diag["equipment_name"],
                    "reported_issue": f"FDD Diagnosed: {diag['condition']}. Evidence: {diag['evidence']}",
                    "priority": diag["severity"],
                    "assigned_technician": "Campus Mechanical Services",
                    "status": "Open",
                    "resolution_notes": f"Initial FDD recommendation: {diag['recommended_investigation']}"
                })
                st.success(f"Work Order **{new_wo_id}** created successfully for {diag['asset_id']}!")
                st.rerun()

            info_col.caption("Note: Suspected faults require physical verification by qualified facility technicians before confirming part replacement.")
