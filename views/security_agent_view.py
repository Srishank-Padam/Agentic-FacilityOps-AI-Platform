"""
Security Agent Page View.
Presents explainable AI security threat evaluations, evidence citations,
and an interactive natural language Q&A interface for campus security teams.
"""

import streamlit as st
import pandas as pd

from modules.occupancy_data_loader import load_access_events_from_db, load_occupancy_from_db
from modules.security_agent import SecurityAgent


def render_security_agent():
    st.subheader("🛡️ Explainable Physical Security AI Agent")
    st.caption("Automated threat correlation, perimeter breach analysis, and responsible security intelligence.")

    st.info(
        "⚖️ **Responsible AI Notice:** All automated security findings are categorized as "
        "*'Suspicious access event - requires security investigation'*. The system utilizes pseudonymous references "
        "and physical telemetry without black-box accusations."
    )

    events_df = load_access_events_from_db(limit=1000)
    occ_df = load_occupancy_from_db()

    agent = SecurityAgent(events_df, occ_df)
    findings = agent.synthesize_security_findings(events_df, occ_df)

    # 1. Synthesized Security Findings
    st.markdown("#### Automated Threat Synthesis & Evidence Inspection")

    if findings:
        for i, f in enumerate(findings, 1):
            with st.container(border=True):
                col_title, col_sev = st.columns([5, 1.2])
                col_title.markdown(f"**{i}. {f['title']}**")

                sev_color = "#dc3545" if f["severity"] == "Critical" else "#e76f51" if f["severity"] == "High" else "#ffc107"
                col_sev.markdown(
                    f"<div style='background-color:{sev_color}; color:#ffffff; padding:4px 8px; border-radius:4px; text-align:center; font-weight:bold; font-size:0.75rem;'>"
                    f"{f['severity']} Severity</div>",
                    unsafe_allow_html=True
                )

                st.markdown(f"🏷️ **Finding Classification:** `{f['finding_label']}`")
                st.markdown(f"📜 **Rule Citation:** `{f['rule_citation']}`")
                st.write(f['summary'])

                with st.expander("🔍 Inspect Supporting Telemetry Evidence"):
                    st.write(f"**Evidence:** {f['evidence']}")
                    st.caption(f"Urgency Response Window: `{f['urgency']}`")

                st.markdown("**🛡️ Mandatory Operator Instructions:**")
                st.markdown(f"{f['recommended_action']}")
    else:
        st.success("No active security threats, forced door breaches, or clearance anomalies detected.")

    st.divider()

    # 2. Interactive "Ask the Security Agent" Q&A Engine
    st.markdown("#### 💬 Ask the Security Agent")
    st.caption("Interact with the Security Agent to review after-hours access, forced door incidents, credential denial rates, or campus perimeter status.")

    # Quick prompt buttons
    st.markdown("**Quick Prompts:**")
    sq1, sq2, sq3, sq4 = st.columns(4)
    quick_query = None

    if sq1.button("Forced door events?", key="sec_q1", use_container_width=True):
        quick_query = "Were there any forced door events today?"
    if sq2.button("Repeated denied badges?", key="sec_q2", use_container_width=True):
        quick_query = "Which credentials had repeated denied access?"
    if sq3.button("Server room attempts?", key="sec_q3", use_container_width=True):
        quick_query = "Show unauthorized attempts at the Tier-3 Server Room"
    if sq4.button("Critical alarms status?", key="sec_q4", use_container_width=True):
        quick_query = "What is the status of critical security alerts?"

    user_query = st.text_input(
        "Enter your question for the Security Agent",
        value=quick_query if quick_query else "",
        placeholder="e.g. Provide a security briefing for Tower A",
        key="sec_agent_q_input"
    )

    if st.button("Query Security Agent", type="primary", key="btn_ask_sec"):
        if not user_query.strip():
            st.warning("Please enter a question or click one of the quick prompts above.")
        else:
            with st.spinner("Analyzing physical security telemetry and access logs..."):
                response = agent.answer_security_question(user_query, events_df)
                st.markdown(response)
