"""
System Administration & Enterprise Deployment Diagnostics View (Milestone 4).
Displays runtime configuration, SQLite table diagnostics, financial assumptions,
cache controls, and cloud deployment / ephemeral storage guidance.
"""

import streamlit as st
import pandas as pd

from database.database import get_connection, DB_PATH
from utils.config import get_runtime_config
from modules.cost_optimization import get_financial_assumptions


def render_system_admin():
    st.subheader("⚙️ System Administration & Deployment Diagnostics")
    st.caption("Runtime configuration, SQLite persistence inspection, privacy compliance, and deployment readiness controls.")

    cfg = get_runtime_config()

    # ---------------------------------------------------------
    # 1. Runtime Configuration & Security Posture
    # ---------------------------------------------------------
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("#### 🔐 Environment & Security Posture")
            st.markdown(f"- **Environment Mode:** `{cfg['environment']}`")
            st.markdown(f"- **Campus Identifier:** `{cfg['campus_name']}`")
            st.markdown(f"- **AI Reasoning Mode:** `{cfg['llm_provider']}`")
            st.markdown(f"- **Optional External LLM Key Configured:** `{'Yes (via Env Var)' if cfg['llm_integration_enabled'] else 'No (Offline Deterministic Mode Active)'}`")
            st.markdown(f"- **Logging Level:** `{cfg['log_level']}`")
            st.markdown("- **Privacy Policy:** Strict pseudonymous badge references (`USER-XXXX`, `CONT-XXXX`, `VIS-XXXX`); zero PII stored.")

    with c2:
        with st.container(border=True):
            st.markdown("#### 💾 Persistence & Cache Controls")
            st.markdown(f"- **SQLite Engine Path:** `{DB_PATH}`")
            st.markdown(f"- **Database Exists:** `{'Yes' if DB_PATH.exists() else 'No'}`")
            if DB_PATH.exists():
                size_kb = DB_PATH.stat().st_size / 1024.0
                st.markdown(f"- **Database File Size:** `{size_kb:,.1f} KB`")

            if st.button("🧹 Clear Streamlit Data Cache", key="btn_clear_cache"):
                st.cache_data.clear()
                st.success("Application data cache cleared.")

    st.divider()

    # ---------------------------------------------------------
    # 2. SQLite Schema & Table Record Counts
    # ---------------------------------------------------------
    st.markdown("#### 🗄️ SQLite Database Table Inventory (All 4 Milestones)")
    conn = get_connection()
    tables = [
        r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence' ORDER BY name;"
        ).fetchall()
    ]
    table_stats = []
    for tbl in tables:
        cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl};").fetchone()[0]
        table_stats.append({"Table Name": tbl, "Record Count": cnt, "Status": "Populated" if cnt > 0 else "Empty"})
    conn.close()

    st.dataframe(pd.DataFrame(table_stats), use_container_width=True, hide_index=True)

    st.divider()

    # ---------------------------------------------------------
    # 3. Cloud Deployment & Persistent Storage Advisory
    # ---------------------------------------------------------
    st.markdown("#### ☁️ Enterprise Deployment & Persistence Advisory")
    st.warning(
        "**Ephemeral Hosting Warning:** On free-tier cloud hosts (such as Streamlit Community Cloud or ephemeral containers), "
        "local SQLite files (`facilityops_maintenance.db`) reset when containers restart or redeploy. "
        "For production deployments, mount a persistent Docker volume (`/app/data`) or configure an external managed relational database."
    )
    st.info(
        "**Simulated Data Disclaimer:** Campus energy, machinery telemetry, occupancy counts, and access-control logs "
        "currently use simulated demonstration datasets. Do not present simulated estimates as live Infosys hardware telemetry."
    )
