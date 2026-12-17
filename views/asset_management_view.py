"""
Asset Management Page View.
Supports full CRUD operations, inventory browsing, multi-criteria filtering,
search, and individual asset technical specifications.
"""

import streamlit as st
import pandas as pd
from datetime import date
from modules.asset_management import (
    get_all_assets, get_asset_by_id, create_asset,
    update_asset, delete_asset, get_unique_buildings, get_unique_categories
)


def render_asset_management():
    st.subheader("📦 Campus Asset Inventory & Management")
    st.caption("Manage critical machinery, location metadata, maintenance schedules, and equipment lifecycle.")

    tab_view, tab_add, tab_detail = st.tabs(["Browse & Search Assets", "Add New Asset", "Asset Technical Detail"])

    # --- TAB 1: BROWSE & SEARCH ---
    with tab_view:
        b1, b2, b3 = st.columns([1, 1, 1.5])
        all_bldgs = ["All Buildings"] + get_unique_buildings()
        all_cats = ["All Categories"] + get_unique_categories()

        sel_bldg = b1.selectbox("Filter by Building", all_bldgs, key="asset_filter_bldg")
        sel_cat = b2.selectbox("Filter by Category", all_cats, key="asset_filter_cat")
        search_query = b3.text_input("Search (ID, Name, Manufacturer, Floor)", placeholder="e.g., HVAC, Carrier, Basement...", key="asset_search_input")

        assets_df = get_all_assets(building=sel_bldg, category=sel_cat, search=search_query)

        st.caption(f"Displaying {len(assets_df)} registered equipment assets.")
        st.dataframe(
            assets_df[[
                "asset_id", "name", "category", "building", "floor",
                "manufacturer", "operating_status", "criticality",
                "last_maintenance_date", "next_maintenance_date", "expected_lifespan_years"
            ]],
            use_container_width=True,
            hide_index=True
        )

        # Quick Edit / Delete Section
        st.divider()
        st.markdown("#### Quick Manage Asset")
        col_sel, col_action = st.columns([2, 1])
        asset_options = assets_df["asset_id"].tolist()
        if asset_options:
            target_id = col_sel.selectbox("Select Asset to Edit/Delete", asset_options, key="quick_target_asset")
            target_asset = get_asset_by_id(target_id)

            if target_asset:
                with st.expander(f"✏️ Edit Details for {target_id} ({target_asset['name']})"):
                    e1, e2, e3 = st.columns(3)
                    e_name = e1.text_input("Equipment Name", target_asset["name"], key=f"e_name_{target_id}")
                    e_cat = e2.selectbox("Category", ["HVAC", "Water Pump", "Generator", "Elevator", "Air Handling Unit", "Ventilation", "Electrical"], index=["HVAC", "Water Pump", "Generator", "Elevator", "Air Handling Unit", "Ventilation", "Electrical"].index(target_asset["category"]) if target_asset["category"] in ["HVAC", "Water Pump", "Generator", "Elevator", "Air Handling Unit", "Ventilation", "Electrical"] else 0, key=f"e_cat_{target_id}")
                    e_status = e3.selectbox("Operating Status", ["Operational", "Degraded", "Under Maintenance", "Offline"], index=["Operational", "Degraded", "Under Maintenance", "Offline"].index(target_asset["operating_status"]) if target_asset["operating_status"] in ["Operational", "Degraded", "Under Maintenance", "Offline"] else 0, key=f"e_stat_{target_id}")

                    e4, e5, e6 = st.columns(3)
                    e_bldg = e4.selectbox("Building", ["Infosys Tower A", "Infosys Tower B", "Infosys Tower C", "Infosys Tower D"], index=["Infosys Tower A", "Infosys Tower B", "Infosys Tower C", "Infosys Tower D"].index(target_asset["building"]) if target_asset["building"] in ["Infosys Tower A", "Infosys Tower B", "Infosys Tower C", "Infosys Tower D"] else 0, key=f"e_bldg_{target_id}")
                    e_floor = e5.text_input("Floor", target_asset["floor"], key=f"e_fl_{target_id}")
                    e_crit = e6.selectbox("Criticality", ["Critical", "High", "Medium", "Low"], index=["Critical", "High", "Medium", "Low"].index(target_asset["criticality"]) if target_asset["criticality"] in ["Critical", "High", "Medium", "Low"] else 2, key=f"e_cr_{target_id}")

                    e7, e8, e9 = st.columns(3)
                    e_mfr = e7.text_input("Manufacturer", target_asset["manufacturer"] or "", key=f"e_mfr_{target_id}")
                    e_last = e8.text_input("Last Maintenance (YYYY-MM-DD)", target_asset["last_maintenance_date"] or "2026-08-01", key=f"e_last_{target_id}")
                    e_next = e9.text_input("Next Maintenance (YYYY-MM-DD)", target_asset["next_maintenance_date"] or "2026-12-01", key=f"e_next_{target_id}")

                    c_save, c_del = st.columns([1, 1])
                    if c_save.button("Save Changes", type="primary", key=f"save_btn_{target_id}"):
                        success = update_asset(target_id, {
                            "name": e_name, "category": e_cat, "operating_status": e_status,
                            "building": e_bldg, "floor": e_floor, "criticality": e_crit,
                            "manufacturer": e_mfr, "last_maintenance_date": e_last,
                            "next_maintenance_date": e_next, "installation_date": target_asset["installation_date"],
                            "expected_lifespan_years": target_asset["expected_lifespan_years"]
                        })
                        if success:
                            st.success(f"Asset {target_id} updated successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to update asset.")

                    if c_del.button("🗑️ Delete Asset", key=f"del_btn_{target_id}"):
                        if delete_asset(target_id):
                            st.success(f"Asset {target_id} deleted.")
                            st.rerun()

    # --- TAB 2: ADD NEW ASSET ---
    with tab_add:
        st.markdown("#### Register New Campus Equipment Asset")
        with st.form("new_asset_form", clear_on_submit=True):
            f1, f2 = st.columns(2)
            new_id = f1.text_input("Asset ID *", placeholder="e.g., HVAC-003, PUMP-003, GEN-003")
            new_name = f2.text_input("Equipment Name *", placeholder="e.g., Chilled Water Pump 3")

            f3, f4, f5 = st.columns(3)
            new_cat = f3.selectbox("Category *", ["HVAC", "Water Pump", "Generator", "Elevator", "Air Handling Unit", "Ventilation", "Electrical"])
            new_bldg = f4.selectbox("Building *", ["Infosys Tower A", "Infosys Tower B", "Infosys Tower C", "Infosys Tower D"])
            new_floor = f5.text_input("Floor / Level *", placeholder="e.g., Floor 3, Basement, Rooftop")

            f6, f7, f8 = st.columns(3)
            new_mfr = f6.text_input("Manufacturer", placeholder="e.g., Daikin, Carrier, Grundfos")
            new_install = f7.date_input("Installation Date", value=date(2021, 1, 1))
            new_lifespan = f8.number_input("Expected Lifespan (Years)", min_value=1, max_value=50, value=15)

            f9, f10, f11 = st.columns(3)
            new_status = f9.selectbox("Initial Operating Status", ["Operational", "Degraded", "Under Maintenance", "Offline"])
            new_crit = f10.selectbox("Equipment Criticality", ["Critical", "High", "Medium", "Low"], index=1)
            new_next_maint = f11.date_input("Next Scheduled Maintenance", value=date.today())

            submitted = st.form_submit_button("Create Asset Record", type="primary")
            if submitted:
                if not new_id or not new_name or not new_floor:
                    st.error("Please fill in all required fields (Asset ID, Equipment Name, Floor).")
                else:
                    existing = get_asset_by_id(new_id.strip())
                    if existing:
                        st.error(f"Asset ID '{new_id}' already exists in inventory.")
                    else:
                        ok = create_asset({
                            "asset_id": new_id.strip(),
                            "name": new_name.strip(),
                            "category": new_cat,
                            "building": new_bldg,
                            "floor": new_floor.strip(),
                            "installation_date": str(new_install),
                            "manufacturer": new_mfr.strip(),
                            "operating_status": new_status,
                            "last_maintenance_date": str(new_install),
                            "next_maintenance_date": str(new_next_maint),
                            "criticality": new_crit,
                            "expected_lifespan_years": int(new_lifespan)
                        })
                        if ok:
                            st.success(f"Asset '{new_id.strip()}' successfully registered in SQLite database!")
                        else:
                            st.error("Database error occurred while adding asset.")

    # --- TAB 3: ASSET TECHNICAL DETAIL ---
    with tab_detail:
        st.markdown("#### Individual Asset Technical Specification")
        all_ids = get_all_assets()["asset_id"].tolist()
        if all_ids:
            selected_aid = st.selectbox("Select Asset for Detailed Inspection", all_ids, key="spec_aid_select")
            asset = get_asset_by_id(selected_aid)
            if asset:
                d1, d2, d3 = st.columns(3)
                d1.metric("Asset Identifier", asset["asset_id"])
                d1.write(f"**Name:** {asset['name']}")
                d1.write(f"**Category:** {asset['category']}")

                d2.metric("Operating Status", asset["operating_status"])
                d2.write(f"**Building:** {asset['building']}")
                d2.write(f"**Floor / Area:** {asset['floor']}")

                d3.metric("Criticality Tier", asset["criticality"])
                d3.write(f"**Manufacturer:** {asset['manufacturer']}")
                d3.write(f"**Expected Lifespan:** {asset['expected_lifespan_years']} years")

                st.divider()
                st.write(f"**Installation Date:** `{asset['installation_date']}`")
                st.write(f"**Last Maintenance Service:** `{asset['last_maintenance_date']}`")
                st.write(f"**Next Scheduled Service Window:** `{asset['next_maintenance_date']}`")
