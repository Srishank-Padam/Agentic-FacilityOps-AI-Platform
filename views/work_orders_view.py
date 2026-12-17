"""
Maintenance Work Order Management View.
Allows facility managers to track, assign, update, and resolve work orders.
"""

import streamlit as st
import pandas as pd
from datetime import date
from modules.work_order_manager import (
    get_all_work_orders, get_work_order_by_id, create_work_order,
    update_work_order, get_work_order_stats, WORK_ORDER_STATUSES, PRIORITY_LEVELS
)
from modules.asset_management import get_all_assets


def render_work_orders():
    st.subheader("📋 Maintenance Work Order Management")
    st.caption("End-to-end work order lifecycle: dispatch technicians, update progress, and log resolutions.")

    wo_stats = get_work_order_stats()

    # KPI Metrics
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Tickets", f"{wo_stats['total']}")
    k2.metric("Open Tickets", f"{wo_stats['open']}", delta="Needs Assignment" if wo_stats['open'] > 0 else "None", delta_color="inverse" if wo_stats['open'] > 0 else "off")
    k3.metric("Assigned", f"{wo_stats['assigned']}")
    k4.metric("In Progress", f"{wo_stats['in_progress']}")
    k5.metric("Completed", f"{wo_stats['completed']}")

    st.divider()

    tab_browse, tab_create, tab_update = st.tabs([
        "Active Work Orders",
        "Create New Work Order",
        "Update & Resolve Work Order"
    ])

    # --- TAB 1: BROWSE ---
    with tab_browse:
        f1, f2, f3 = st.columns([1, 1, 1.5])
        all_statuses = ["All Statuses"] + WORK_ORDER_STATUSES
        all_priorities = ["All Priorities"] + PRIORITY_LEVELS

        sel_status = f1.selectbox("Filter Status", all_statuses, key="wo_filter_status")
        sel_priority = f2.selectbox("Filter Priority", all_priorities, key="wo_filter_pri")
        search_kw = f3.text_input("Search Work Orders", placeholder="WO ID, asset, technician, issue...", key="wo_search_kw")

        orders_df = get_all_work_orders(status=sel_status, priority=sel_priority, search=search_kw)

        st.caption(f"Showing {len(orders_df)} work orders.")
        st.dataframe(
            orders_df[[
                "work_order_id", "asset_id", "equipment_name",
                "priority", "status", "assigned_technician",
                "creation_date", "scheduled_date", "reported_issue", "resolution_notes"
            ]],
            use_container_width=True,
            hide_index=True
        )

    # --- TAB 2: CREATE ---
    with tab_create:
        st.markdown("#### Create Maintenance Work Order")
        assets_df = get_all_assets()
        asset_choices = {f"{r['asset_id']} — {r['name']}": (r['asset_id'], r['name']) for _, r in assets_df.iterrows()}

        with st.form("create_wo_form", clear_on_submit=True):
            w_asset_label = st.selectbox("Target Equipment *", list(asset_choices.keys()))
            w_issue = st.text_area("Reported Issue / Fault Description *", placeholder="Describe observed symptom, abnormal vibration, temperature spike, or scheduled service task...")

            c_p, c_t, c_d = st.columns(3)
            w_priority = c_p.selectbox("Priority Level *", PRIORITY_LEVELS, index=1)
            w_tech = c_t.text_input("Assigned Technician / Vendor", value="Campus Mechanical Services")
            w_sched = c_d.date_input("Scheduled Execution Date", value=date.today())

            submit_wo = st.form_submit_button("Submit Work Order", type="primary")
            if submit_wo:
                if not w_issue.strip():
                    st.error("Please enter a description for the reported issue.")
                else:
                    sel_aid, sel_name = asset_choices[w_asset_label]
                    new_id = create_work_order({
                        "asset_id": sel_aid,
                        "equipment_name": sel_name,
                        "reported_issue": w_issue.strip(),
                        "priority": w_priority,
                        "assigned_technician": w_tech.strip(),
                        "creation_date": str(date.today()),
                        "scheduled_date": str(w_sched),
                        "status": "Assigned" if w_tech.strip() != "Unassigned" else "Open",
                        "resolution_notes": ""
                    })
                    st.success(f"Work Order **{new_id}** created successfully!")
                    st.rerun()

    # --- TAB 3: UPDATE & RESOLVE ---
    with tab_update:
        st.markdown("#### Update Work Order Progress & Closure")
        all_wos = get_all_work_orders()["work_order_id"].tolist()

        if all_wos:
            sel_wo_id = st.selectbox("Select Work Order to Manage", all_wos, key="update_wo_select")
            wo_data = get_work_order_by_id(sel_wo_id)

            if wo_data:
                st.write(f"**Asset:** `{wo_data['asset_id']}` ({wo_data['equipment_name']})")
                st.write(f"**Reported Issue:** {wo_data['reported_issue']}")

                u1, u2, u3 = st.columns(3)
                u_status = u1.selectbox("Work Order Status", WORK_ORDER_STATUSES, index=WORK_ORDER_STATUSES.index(wo_data["status"]))
                u_pri = u2.selectbox("Priority", PRIORITY_LEVELS, index=PRIORITY_LEVELS.index(wo_data["priority"]))
                u_tech = u3.text_input("Assigned Technician", value=wo_data["assigned_technician"] or "")

                u4, u5 = st.columns(2)
                u_sched = u4.text_input("Scheduled Date", value=wo_data["scheduled_date"] or "")
                u_notes = u5.text_area("Resolution Notes & Technician Findings", value=wo_data["resolution_notes"] or "", placeholder="Detail parts replaced, tests performed, or root causes confirmed...")

                if st.button("Update Work Order Record", type="primary", key="save_wo_update_btn"):
                    ok = update_work_order(sel_wo_id, {
                        "status": u_status,
                        "priority": u_pri,
                        "assigned_technician": u_tech,
                        "scheduled_date": u_sched,
                        "resolution_notes": u_notes
                    })
                    if ok:
                        st.success(f"Work Order **{sel_wo_id}** updated successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to update work order.")
        else:
            st.info("No work orders available.")
