"""
Cross-Agent Intelligence Orchestration View (Milestone 4).
Coordinates all 5 intelligence agents (Energy, Maintenance, Occupancy, Security, Cost Optimization)
through the Central Cross-Agent Orchestrator, displaying real-time agent statuses,
cross-domain reasoning scenarios, prioritized recommendations, and orchestration run history.
"""

import streamlit as st
import pandas as pd

from modules.cross_agent_orchestrator import CrossAgentOrchestrator, get_orchestration_history


def render_cross_agent_intelligence():
    st.subheader("🧠 Central Cross-Agent Orchestration Hub")
    st.caption(
        "Coordinates Energy, Maintenance, Occupancy, Security, and Cost Optimization agents "
        "using deterministic cross-domain reasoning. Operates offline with zero paid API dependencies."
    )

    # Top Action Bar
    col_btn, col_info = st.columns([1.4, 2.6])
    run_clicked = col_btn.button("🚀 Run Unified Analysis (All 5 Agents)", type="primary", key="btn_run_orchestrator")

    if run_clicked or "latest_orch_result" not in st.session_state:
        with st.spinner("Orchestrating Energy, Maintenance, Occupancy, Security, and Cost Optimization agents..."):
            orchestrator = CrossAgentOrchestrator()
            st.session_state["latest_orch_result"] = orchestrator.run_unified_analysis(persist=run_clicked)
            if run_clicked:
                st.success(
                    f"Orchestration run `{st.session_state['latest_orch_result']['run_id']}` completed "
                    f"({st.session_state['latest_orch_result']['overall_status']}) and saved to history!"
                )

    res = st.session_state["latest_orch_result"]
    col_info.info(
        f"**Last Execution:** `{res['run_id']}` at `{res['timestamp']}` | "
        f"**Overall Status:** `{res['overall_status']}` | "
        f"**Cross-Domain Correlations:** `{res['cross_domain_count']}` | "
        f"**Individual Findings:** `{res['total_findings']}`"
    )

    # ---------------------------------------------------------
    # Agent Execution Status Cards (5 Coordinated Agents)
    # ---------------------------------------------------------
    st.markdown("#### Coordinated Agent Execution Status")
    status_cols = st.columns(5)
    for col, st_info in zip(status_cols, res["agent_statuses"]):
        badge = "🟢 Success" if st_info["status"] == "Success" else "🔴 Failed"
        col.metric(
            st_info["agent"],
            badge,
            f"{st_info['elapsed_ms']} ms"
        )
        if st_info.get("error"):
            col.error(st_info["error"])

    st.divider()

    # ---------------------------------------------------------
    # Orchestration Tabs
    # ---------------------------------------------------------
    tab_xdom, tab_prio, tab_indiv, tab_hist = st.tabs([
        "Cross-Domain Scenarios (1–5)",
        "Prioritized Unified Recommendations",
        "Individual Agent Findings",
        "Analysis Execution History"
    ])

    with tab_xdom:
        st.markdown("#### Cross-Domain Correlation Scenarios")
        st.caption("Synthesized findings linking telemetry across multiple domains.")

        for corr in res["cross_domain_correlations"]:
            with st.container(border=True):
                c1, c2 = st.columns([3.5, 1.5])
                c1.markdown(f"**{corr['scenario']}** — `{corr['building_or_asset']}`")
                c1.caption(
                    f"Finding ID: `{corr['finding_id']}` | Source: `{corr['source_agent']}` | "
                    f"Domains: `{', '.join(corr['related_domains'])}` | Severity: **{corr['severity']}**"
                )
                c2.info(corr["financial_impact_label"])

                st.write(f"**Supporting Evidence:** {corr['evidence']}")
                if "SECURITY" in corr["scenario"]:
                    st.warning(f"🛡️ **Responsible Action:** {corr['recommended_action']}")
                else:
                    st.success(f"**Recommended Action:** {corr['recommended_action']}")

    with tab_prio:
        st.markdown("#### Unified Prioritized Action Plan (Sorted by Severity & Estimated Financial Impact)")
        unified_df = pd.DataFrame(res["unified_recommendations"])
        if not unified_df.empty:
            disp_df = unified_df[[
                "finding_id", "severity", "source_agent", "building_or_asset",
                "financial_impact_label", "recommended_action", "status"
            ]].copy()
            disp_df.columns = [
                "Finding ID", "Severity", "Source Agent", "Target (Building / Asset)",
                "Est. Impact", "Recommended Action", "Status"
            ]
            st.dataframe(disp_df, use_container_width=True, hide_index=True)

            st.download_button(
                "⬇️ Download Unified Orchestration Findings (CSV)",
                unified_df.to_csv(index=False).encode("utf-8"),
                "unified_orchestration_findings.csv",
                "text/csv"
            )
        else:
            st.info("No unified recommendations generated.")

    with tab_indiv:
        st.markdown("#### Normalized Findings by Individual Domain Agent")
        indiv_df = pd.DataFrame(res["individual_findings"])
        if not indiv_df.empty:
            a_flt = st.selectbox(
                "Filter by Source Agent",
                ["All Agents"] + sorted(indiv_df["source_agent"].unique().tolist()),
                key="orch_agent_flt"
            )
            sub = indiv_df if a_flt == "All Agents" else indiv_df[indiv_df["source_agent"] == a_flt]

            for _, row in sub.iterrows():
                with st.container(border=True):
                    st.markdown(f"**{row['finding_id']}** [{row['severity']}] — **{row['title']}**")
                    st.caption(f"Agent: `{row['source_agent']}` | Target: `{row['building_or_asset']}` | Impact: `{row['financial_impact_label']}` | Time: `{row['timestamp']}`")
                    st.write(f"**Evidence:** {row['evidence']}")
                    st.write(f"**Action:** {row['recommended_action']}")
        else:
            st.info("No individual agent findings available.")

    with tab_hist:
        st.markdown("#### Orchestration Execution History (SQLite Persisted)")
        hist_df = get_orchestration_history(limit=25)
        if not hist_df.empty:
            st.dataframe(hist_df, use_container_width=True, hide_index=True)
        else:
            st.info("No persisted orchestration runs yet. Click 'Run Unified Analysis' above to record a run.")
