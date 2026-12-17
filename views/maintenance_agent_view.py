"""
Maintenance AI Agent View.
Provides autonomous, explainable preventive maintenance recommendations,
grounded in sensor evidence, asset criticality, and operating hours.
Includes an interactive natural language query interface for facility managers.
"""

import streamlit as st
import pandas as pd
from modules.maintenance_agent import run_maintenance_agent_analysis, ask_maintenance_agent
from modules.work_order_manager import create_work_order


def render_maintenance_agent():
    st.subheader("🤖 Autonomous Maintenance AI Agent")
    st.caption("Explainable rule-based cognitive agent synthesizing health scores, ML predictions, telemetry evidence, and asset criticality.")

    tab_recs, tab_chat, tab_arch = st.tabs([
        "Prioritized Action Recommendations",
        "Ask the Maintenance Agent (Q&A)",
        "Agent Architecture & Reasoning Logic"
    ])

    recs = run_maintenance_agent_analysis()

    # --- TAB 1: RECOMMENDATIONS ---
    with tab_recs:
        st.markdown(f"#### Active Preventive Maintenance Recommendations ({len(recs)} Issues)")
        st.write("Recommendations are autonomously prioritized based on equipment criticality, degradation velocity, and failure risk.")

        if not recs:
            st.success("✅ All equipment operating normally. No preventive maintenance interventions needed.")
        else:
            for idx, r in enumerate(recs, 1):
                pri_color = {
                    "Critical": "#dc3545",
                    "High": "#fd7e14",
                    "Medium": "#ffc107",
                    "Low": "#17a2b8"
                }.get(r["priority"], "#6c757d")

                with st.container(border=True):
                    c_title, c_pri = st.columns([4, 1.2])
                    c_title.markdown(f"### {idx}. {r['title']}")
                    c_title.caption(f"**Target Asset:** `{r['asset_id']}` ({r['equipment_name']}) | **Location:** {r['building']} ({r['floor']}) | Criticality: `{r['criticality']}`")
                    c_pri.markdown(f"<div style='background-color:{pri_color}; color:white; padding:6px 12px; border-radius:6px; text-align:center; font-weight:bold;'>{r['priority']} Priority</div>", unsafe_allow_html=True)
                    c_pri.caption(f"Urgency: **{r['urgency']}**")

                    r_col1, r_col2 = st.columns([1.2, 1.2])
                    with r_col1:
                        st.markdown("**🧠 Rationale & Cause:**")
                        st.write(r["reason"])
                        st.markdown(f"- Health Score: `{r['health_score']:.1f}/100` | ML Risk: `{r['risk_score']:.1f}%`")

                    with r_col2:
                        st.markdown("**📊 Supporting Sensor Evidence:**")
                        st.write(r["sensor_evidence"])
                        st.markdown("**🛠️ Suggested Action:**")
                        st.write(r["suggested_action"])

                    st.divider()

                    btn_c, info_c = st.columns([1.8, 2.2])
                    if btn_c.button(f"⚡ Generate Work Order from Recommendation #{idx}", key=f"agent_wo_{idx}_{r['asset_id']}"):
                        wo_id = create_work_order({
                            "asset_id": r["asset_id"],
                            "equipment_name": r["equipment_name"],
                            "reported_issue": f"{r['title']}: {r['reason']}",
                            "priority": r["priority"],
                            "assigned_technician": "Campus Facilities Dispatch",
                            "status": "Open",
                            "resolution_notes": f"Evidence: {r['sensor_evidence']}. Suggested Action: {r['suggested_action']}"
                        })
                        st.success(f"Work order **{wo_id}** generated and dispatched for {r['asset_id']}!")
                        st.rerun()

                    info_c.caption(f"Last Serviced: {r.get('last_maintenance_date', 'N/A')}")

    # --- TAB 2: INTERACTIVE Q&A ---
    with tab_chat:
        st.markdown("#### Natural Language Facility Operations Interface")
        st.write("Query the Maintenance Agent regarding fleet health, specific machines, overdue schedules, or active work orders.")

        st.markdown("**Quick Prompts:**")
        q1, q2, q3, q4 = st.columns(4)
        quick_query = None
        if q1.button("🚨 Urgent Equipment Issues"):
            quick_query = "Which assets need immediate service?"
        if q2.button("🔍 Explain HVAC-002 Degradation"):
            quick_query = "What is the status of HVAC-002?"
        if q3.button("💧 Water Pump Health"):
            quick_query = "Tell me about PUMP-002"
        if q4.button("⏱️ Overdue Service Hours"):
            quick_query = "Which machines have overdue operating hours?"

        user_query = st.text_input("Ask a question to the Maintenance Agent:", value=quick_query or "", placeholder="e.g., Which assets need immediate service? What is the status of HVAC-002?")

        if st.button("Query Agent", type="primary", key="submit_agent_query") or quick_query:
            if user_query:
                with st.spinner("Analyzing equipment telemetry and maintenance logs..."):
                    response = ask_maintenance_agent(user_query)
                    st.markdown(response["answer"])
                    st.caption(f"Source: {response['source']} | Grounded strictly in verified SQLite data.")

    # --- TAB 3: AGENT ARCHITECTURE ---
    with tab_arch:
        st.markdown("#### Agentic Reasoning Architecture")
        st.info("""
        **Core Principles:**
        1. **Explainable Deterministic Logic:** The Maintenance Agent does not rely on opaque generative black boxes for mission-critical campus machinery. Every recommendation links directly to verified sensor readings, baseline threshold bounds, and asset criticality tiers.
        2. **Multi-Input Synthesis:**
           - Telemetry Stream (Temperature, Vibration, Pressure, Current, Voltage, Hours, RPM, Energy)
           - Equipment Health Scoring (0–100 deterministic scoring engine)
           - Machine Learning Failure Prediction (Random Forest classifier & risk estimation)
           - Fault Detection & Diagnosis (Physics of failure hypotheses)
           - Asset Inventory Metadata (Criticality, manufacturer, operating lifespan, maintenance history)
        3. **Zero Mandatory External API Costs:** Works 100% offline using standard Python, Scikit-learn, and SQLite.
        """)
