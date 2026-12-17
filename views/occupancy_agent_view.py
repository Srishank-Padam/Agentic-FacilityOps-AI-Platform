"""
Occupancy Agent Page View.
Renders explainable, rule-based space optimization findings and recommendations,
along with an interactive natural language Q&A interface for facility managers.
"""

import streamlit as st
import pandas as pd

from modules.occupancy_data_loader import load_occupancy_from_db
from modules.occupancy_agent import OccupancyAgent


def render_occupancy_agent():
    st.subheader("🤖 Explainable Occupancy AI Agent")
    st.caption("Automated space planning, capacity bottleneck relief, and occupancy-driven HVAC/lighting scheduling intelligence.")

    df = load_occupancy_from_db()
    agent = OccupancyAgent(df)

    # 1. Prioritized AI Recommendations Section
    st.markdown("#### Prioritized Space & Energy Recommendations")
    st.write("The Occupancy Agent synthesizes 14 days of campus sensor telemetry to derive operational recommendations. All recommendations cite explicit engineering rules and measurable outcomes.")

    recs = agent.generate_recommendations(df)

    if recs:
        for i, rec in enumerate(recs, 1):
            with st.container(border=True):
                col_title, col_prio = st.columns([5, 1])
                col_title.markdown(f"**{i}. {rec['title']}**")
                
                # Priority styling badge
                prio_color = "#dc3545" if rec["priority"] == "High" else "#ffc107" if rec["priority"] == "Medium" else "#17a2b8"
                col_prio.markdown(
                    f"<div style='background-color:{prio_color}; color:#ffffff; padding:4px 8px; border-radius:4px; text-align:center; font-weight:bold; font-size:0.75rem;'>"
                    f"{rec['priority']} Priority</div>",
                    unsafe_allow_html=True
                )

                st.markdown(f"**Category:** `{rec['category']}`")
                st.write(rec["detail"])
                st.markdown(f"**Action Recommended:** {rec['recommendation']}")
                st.info(f"💡 **Expected Operational Impact:** {rec['estimated_impact']}")
    else:
        st.success("No critical space anomalies or capacity breaches detected. Campus space allocation is currently optimal.")

    st.divider()

    # 2. Interactive "Ask the Occupancy Agent" Q&A Engine
    st.markdown("#### 💬 Ask the Occupancy Agent")
    st.caption("Query the agent using natural language to explore zone overcrowding, underutilized floors, peak diurnal curves, or energy setback strategies.")

    # Quick prompt buttons
    st.markdown("**Quick Prompts:**")
    qp1, qp2, qp3, qp4 = st.columns(4)
    quick_query = None

    if qp1.button("Which zones are overcrowded?", key="occ_q1", use_container_width=True):
        quick_query = "Which zones are overcrowded?"
    if qp2.button("Which floors are underutilized?", key="occ_q2", use_container_width=True):
        quick_query = "Which floors are underutilized?"
    if qp3.button("What are peak occupancy hours?", key="occ_q3", use_container_width=True):
        quick_query = "What are peak occupancy hours?"
    if qp4.button("How to save HVAC energy?", key="occ_q4", use_container_width=True):
        quick_query = "How to save HVAC energy?"

    user_query = st.text_input(
        "Enter your question for the Occupancy Agent",
        value=quick_query if quick_query else "",
        placeholder="e.g. Which building has the highest occupancy rate?",
        key="occ_agent_q_input"
    )

    if st.button("Consult Occupancy Agent", type="primary", key="btn_ask_occ"):
        if not user_query.strip():
            st.warning("Please type a question or select a quick prompt above.")
        else:
            with st.spinner("Analyzing campus occupancy patterns..."):
                response = agent.answer_question(user_query, df)
                st.markdown(response)
