import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.ensemble import IsolationForest
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from pathlib import Path

# Milestone 2 Views
from views.maintenance_overview_view import render_maintenance_overview
from views.asset_management_view import render_asset_management
from views.sensor_monitoring_view import render_sensor_monitoring
from views.equipment_health_view import render_equipment_health
from views.failure_prediction_view import render_failure_prediction
from views.fault_diagnosis_view import render_fault_diagnosis
from views.maintenance_agent_view import render_maintenance_agent
from views.work_orders_view import render_work_orders
from views.alerts_view import render_alerts
from views.reports_view import render_reports
from views.cross_milestone_view import render_cross_milestone

# Milestone 3 Views
from views.occupancy_overview_view import render_occupancy_overview
from views.occupancy_analytics_view import render_occupancy_analytics
from views.occupancy_agent_view import render_occupancy_agent
from views.access_monitoring_view import render_access_monitoring
from views.security_alerts_view import render_security_alerts
from views.security_agent_view import render_security_agent
from views.security_reports_view import render_security_reports

# Milestone 4 Views
from views.executive_dashboard_view import render_executive_dashboard
from views.cost_optimization_view import render_cost_optimization
from views.cross_agent_view import render_cross_agent_intelligence
from views.facility_reports_view import render_facility_reports
from views.system_admin_view import render_system_admin

from database.database import init_db
from modules.data_loader import ensure_telemetry_seeded
from modules.occupancy_data_loader import ensure_occupancy_and_security_seeded
from modules.asset_management import get_asset_stats
from modules.alert_manager import get_alert_stats
from modules.security_alert_manager import get_security_alert_stats
from modules.occupancy_analytics import get_current_occupancy_snapshot

st.set_page_config(
    page_title="FacilityOps AI Platform | Enterprise Facility Intelligence",
    page_icon="🏢",
    layout="wide"
)


@st.cache_resource
def bootstrap_platform():
    """Initialize SQLite schema and demonstration datasets once per server process."""
    init_db()
    ensure_telemetry_seeded()
    ensure_occupancy_and_security_seeded()
    return True


bootstrap_platform()

# Professional Enterprise Theme Styling
st.markdown("""
<style>
/* Main Background & Layout */
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2.5rem !important;
}

/* Classy, Professional KPI Metric Cards (High-Contrast Slate Gradient) */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #182234 0%, #0d1522 100%) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-top: 3px solid #38bdf8 !important;
    padding: 16px 20px !important;
    border-radius: 14px !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.05) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-2px) !important;
    border-color: #38bdf8 !important;
    box-shadow: 0 8px 25px rgba(56, 189, 248, 0.2) !important;
}

/* Metric Label: Crisp, Legible Light Slate */
[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] > div,
[data-testid="stMetricLabel"] p {
    color: #94a3b8 !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
}

/* Metric Value: Bold, Brilliant White */
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] > div {
    color: #ffffff !important;
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
    white-space: nowrap !important;
}

/* Metric Delta: High Contrast Pill */
[data-testid="stMetricDelta"] {
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}

/* Horizontal Top Navigation Tabs (Matching Milestone 1 Red Accent Line) */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px !important;
    border-bottom: 2px solid rgba(148, 163, 184, 0.2) !important;
    padding-bottom: 2px !important;
}

.stTabs [data-baseweb="tab"] {
    font-size: 0.92rem !important;
    font-weight: 600 !important;
    padding: 10px 16px !important;
    color: #94a3b8 !important;
    border-radius: 6px 6px 0 0 !important;
    transition: all 0.2s ease !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #f8fafc !important;
    background: rgba(255, 255, 255, 0.04) !important;
}

.stTabs [aria-selected="true"] {
    color: #ff4b4b !important;
    border-bottom: 3px solid #ff4b4b !important;
    background: rgba(255, 75, 75, 0.05) !important;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# SIDEBAR PLATFORM NAVIGATION
# -------------------------------------------------------------
with st.sidebar:
    st.title("🏢 FacilityOps AI Platform")
    st.caption("Infosys Smart Campus Operations Intelligence")
    st.divider()

    active_module = st.radio(
        "Platform Modules",
        [
            "📊 Executive Dashboard",
            "⚡ Energy Intelligence",
            "🛠️ Predictive Maintenance",
            "👥 Occupancy Intelligence",
            "🛡️ Physical Security",
            "💰 Cost Optimization",
            "🧠 Cross-Agent Intelligence",
            "📄 Facility Intelligence Reports",
            "⚙️ System Administration"
        ],
        index=0
    )
    st.divider()

# Load Milestone 1 Energy Data (Shared for M1, M4 & Cross-Milestone Bridge)
@st.cache_data
def load_sample_energy():
    return pd.read_csv(Path(__file__).parent / "data" / "sample_energy_data.csv")

# -------------------------------------------------------------
# MODULE 0: ENTERPRISE EXECUTIVE DASHBOARD (MILESTONE 4)
# -------------------------------------------------------------
if active_module == "📊 Executive Dashboard":
    st.title("📊 Executive Facility Intelligence Dashboard")
    st.caption("Agentic FacilityOps AI Platform | Enterprise Overview across Energy, Maintenance, Occupancy, Security & Cost ROI")

    with st.sidebar:
        st.header("Executive Snapshot")
        st.success("🟢 All 5 Intelligence Agents Ready")
        a_stats = get_asset_stats()
        sec_stats = get_security_alert_stats()
        occ_snap = get_current_occupancy_snapshot(mode="active")
        st.markdown(f"**Registered Assets:** `{a_stats['total_assets']}` (`{a_stats['operational']}` Operational)")
        st.markdown(f"**Campus Occupancy:** `{occ_snap['occupancy_rate_pct']}%` (`{occ_snap['total_occupancy']:,}` heads)")
        st.markdown(f"**Security Alarms:** `{sec_stats['active_alerts']}` (`{sec_stats['critical_active']}` Critical)")
        st.divider()
        st.caption("All campus figures and cost projections use simulated demonstration telemetry.")

    render_executive_dashboard()

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Enterprise Executive Intelligence.")

# -------------------------------------------------------------
# MODULE 1: ENERGY INTELLIGENCE & MONITORING (MILESTONE 1)
# -------------------------------------------------------------
elif active_module == "⚡ Energy Intelligence":
    st.title("⚡ Energy Intelligence & Monitoring")
    st.caption("Agentic FacilityOps AI Platform | Milestone 1 | Smart office campus demonstration")

    with st.sidebar:
        st.header("Energy Facility Controls")
        uploaded = st.file_uploader("Upload utility / IoT CSV", type=["csv"], key="m1_uploader")
        st.info("Required: timestamp, building, occupancy, temperature_c, electricity_kwh, water_liters.")
        st.divider()
        contamination = st.slider("Expected anomaly proportion", 0.01, 0.15, 0.045, 0.005, key="m1_contam")
        st.caption("Isolation Forest setting.")
        st.caption("Sample readings are simulated, not live Infosys sensor data.")

    raw = pd.read_csv(uploaded) if uploaded is not None else load_sample_energy()
    source = "Uploaded CSV" if uploaded is not None else "Simulated demonstration data"
    required = ["timestamp", "building", "occupancy", "temperature_c", "electricity_kwh", "water_liters"]
    missing = [c for c in required if c not in raw.columns]
    if missing:
        st.error("CSV is missing required columns: " + ", ".join(missing))
        st.stop()

    df = raw.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    for col in ["occupancy", "temperature_c", "electricity_kwh", "water_liters"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=required).copy()
    df = df[(df["electricity_kwh"] >= 0) & (df["water_liters"] >= 0)]
    if df.empty:
        st.error("No valid records found after data validation.")
        st.stop()
    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour
    df["energy_per_person"] = df["electricity_kwh"] / df["occupancy"].clip(lower=1)

    features = df[["electricity_kwh", "water_liters", "occupancy", "temperature_c", "energy_per_person"]].replace([np.inf, -np.inf], np.nan).fillna(0)
    model = IsolationForest(contamination=contamination, random_state=42, n_estimators=150)
    df["anomaly_prediction"] = (model.fit_predict(features) == -1).astype(int)
    df["anomaly_score"] = -model.decision_function(features)

    def make_recommendations(data):
        recs = []
        avg = data["electricity_kwh"].mean()
        off = data[data["hour"].between(20, 23) | data["hour"].between(0, 6)]
        if len(off) and off["electricity_kwh"].mean() > avg * 0.55:
            recs.append(("After-hours energy usage", "Review HVAC and lighting schedules after office hours. Consider occupancy-based shutdown rules.", "High"))
        if (data["temperature_c"] >= 28).any():
            recs.append(("HVAC efficiency", "Review cooling setpoints, filter maintenance, and HVAC schedules during warmer periods.", "Medium"))
        peak = int(data.groupby("hour")["electricity_kwh"].mean().idxmax())
        recs.append(("High-consumption periods", f"Investigate the highest-consumption readings. Average demand peaks around {peak:02d}:00.", "High"))
        if data["anomaly_prediction"].sum():
            recs.append(("Anomaly investigation", f"Inspect {int(data['anomaly_prediction'].sum())} flagged readings and compare them with occupancy, HVAC, and equipment schedules.", "High"))
        means = data.groupby("building")["electricity_kwh"].mean()
        if len(means) > 1 and means.max() > means.min() * 1.25:
            recs.append(("Building-level comparison", f"{means.idxmax()} has the highest average hourly electricity use. Compare floor area and occupancy before setting targets.", "Medium"))
        return recs

    recommendations = make_recommendations(df)
    total_kwh = df["electricity_kwh"].sum()
    total_water = df["water_liters"].sum()
    avg_kwh = df["electricity_kwh"].mean()
    anomaly_count = int(df["anomaly_prediction"].sum())

    overview, analytics, anomalies, agent, explorer = st.tabs([
        "Overview", "Energy Analytics", "Anomaly Detection", "AI Energy Agent", "Data Explorer"
    ])

    with overview:
        st.subheader("Facility energy overview")
        st.caption(f"Data source: {source} | Records: {len(df):,} | Buildings: {df['building'].nunique()}")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total electricity", f"{total_kwh:,.0f} kWh")
        c2.metric("Average hourly usage", f"{avg_kwh:,.1f} kWh")
        c3.metric("Total water usage", f"{total_water:,.0f} L")
        c4.metric("Potential anomalies", f"{anomaly_count:,}")
        left, right = st.columns([1.5, 1])
        with left:
            daily = df.groupby("date", as_index=False)["electricity_kwh"].sum()
            fig = px.line(daily, x="date", y="electricity_kwh", markers=True, title="Daily electricity consumption")
            fig.update_layout(xaxis_title="", yaxis_title="Electricity (kWh)", height=340)
            st.plotly_chart(fig, use_container_width=True)
        with right:
            b = df.groupby("building", as_index=False)["electricity_kwh"].mean()
            fig = px.bar(b, x="building", y="electricity_kwh", color="building", title="Average hourly usage by building")
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Average kWh", height=340)
            st.plotly_chart(fig, use_container_width=True)
        st.subheader("Recent operational readings")
        st.dataframe(df.sort_values("timestamp").tail(8)[["timestamp", "building", "occupancy", "electricity_kwh", "water_liters", "anomaly_prediction"]], use_container_width=True, hide_index=True)

    with analytics:
        st.subheader("Energy consumption analytics")
        buildings_filter = ["All buildings"] + sorted(df["building"].unique().tolist())
        selected = st.selectbox("Select building", buildings_filter)
        metric = st.selectbox("Utility metric", ["Electricity (kWh)", "Water (liters)"])
        view = df if selected == "All buildings" else df[df["building"] == selected]
        col = "electricity_kwh" if metric.startswith("Electricity") else "water_liters"
        hourly = view.groupby("hour", as_index=False)[col].mean()
        st.plotly_chart(px.bar(hourly, x="hour", y=col, title=f"Average {metric.lower()} by hour"), use_container_width=True)
        daily = view.groupby("date", as_index=False)[col].sum()
        st.plotly_chart(px.area(daily, x="date", y=col, title=f"Daily {metric.lower()} trend"), use_container_width=True)
        comp = view.groupby("building").agg(avg_electricity_kwh=("electricity_kwh", "mean"), total_electricity_kwh=("electricity_kwh", "sum"), total_water_liters=("water_liters", "sum"), avg_occupancy=("occupancy", "mean")).round(2)
        st.dataframe(comp, use_container_width=True)

    with anomalies:
        st.subheader("Anomaly detection")
        st.write("Isolation Forest flags readings that differ from typical operating patterns. A flagged reading requires investigation; it is not proof of a fault.")
        plot = df.copy()
        plot["Detection"] = plot["anomaly_prediction"].map({0: "Normal", 1: "Anomaly"})
        fig = px.scatter(plot, x="timestamp", y="electricity_kwh", color="Detection", color_discrete_map={"Normal": "#2a9d8f", "Anomaly": "#e76f51"}, title="Electricity readings and detected anomalies", hover_data=["building", "occupancy", "temperature_c", "water_liters"])
        st.plotly_chart(fig, use_container_width=True)
        flagged = df[df["anomaly_prediction"] == 1].sort_values("anomaly_score", ascending=False)
        st.metric("Flagged readings", f"{len(flagged):,}", f"{len(flagged)/len(df)*100:.1f}% of records")
        st.dataframe(flagged[["timestamp", "building", "occupancy", "temperature_c", "electricity_kwh", "water_liters", "anomaly_score"]].head(100), use_container_width=True, hide_index=True)
        if "ground_truth_anomaly" in df.columns and source == "Simulated demonstration data":
            truth = pd.to_numeric(df["ground_truth_anomaly"], errors="coerce").fillna(0).astype(int)
            pred = df["anomaly_prediction"]
            st.markdown("**Synthetic-data evaluation (not a real-building accuracy guarantee)**")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Accuracy", f"{accuracy_score(truth, pred)*100:.1f}%")
            m2.metric("Precision", f"{precision_score(truth, pred, zero_division=0)*100:.1f}%")
            m3.metric("Recall", f"{recall_score(truth, pred, zero_division=0)*100:.1f}%")
            m4.metric("F1 score", f"{f1_score(truth, pred, zero_division=0)*100:.1f}%")
            st.caption("Labels are available because anomalies were deliberately injected into this sample dataset. Validate on representative labelled facility data before making operational claims.")

    with agent:
        st.subheader("AI Energy Agent")
        st.write("This milestone prototype uses an explainable, rule-based Energy Agent to turn utility patterns into prioritized recommendations. It does not directly control building equipment.")
        for i, (title, detail, priority) in enumerate(recommendations, 1):
            with st.container(border=True):
                c1, c2 = st.columns([5, 1])
                c1.markdown(f"**{i}. {title}**")
                c1.write(detail)
                c2.markdown(f"**{priority}**")
        st.divider()
        st.markdown("**Ask the Energy Agent**")
        question = st.text_input("Ask about energy usage, anomalies, water, or savings", placeholder="Which building uses the most electricity?")
        if st.button("Analyze question", type="primary"):
            q = question.lower().strip()
            if not q:
                st.warning("Enter a question first.")
            elif "building" in q or "tower" in q:
                summary = df.groupby("building")["electricity_kwh"].sum().sort_values(ascending=False)
                st.success(f"{summary.index[0]} has the highest total electricity consumption ({summary.iloc[0]:,.1f} kWh) in this dataset.")
            elif "anomal" in q or "unusual" in q:
                st.success(f"The detector flagged {anomaly_count} readings ({anomaly_count/len(df)*100:.1f}% of records). Review the Anomaly Detection tab.")
            elif "water" in q:
                st.success(f"Total recorded water usage is {total_water:,.1f} liters.")
            elif any(word in q for word in ["recommend", "save", "reduce"]):
                st.success("Priority actions: review after-hours HVAC and lighting schedules, investigate high-consumption periods, and inspect flagged readings.")
            else:
                st.info(f"{len(df):,} readings across {df['building'].nunique()} buildings. Electricity: {total_kwh:,.1f} kWh; water: {total_water:,.1f} L. Try asking about buildings, anomalies, water, or recommendations.")

    with explorer:
        st.subheader("Utility data explorer")
        st.write("Upload a CSV through the sidebar or use the included simulated sample dataset.")
        st.dataframe(df.head(250), use_container_width=True, hide_index=True)
        st.download_button("Download processed data", df.to_csv(index=False).encode("utf-8"), "processed_energy_data.csv", "text/csv")
        st.caption("Required fields: timestamp, building, occupancy, temperature_c, electricity_kwh, water_liters. Optional evaluation field: ground_truth_anomaly.")

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 1 prototype | Demonstration using simulated or uploaded data.")

# -------------------------------------------------------------
# MODULE 2: PREDICTIVE MAINTENANCE & EQUIPMENT HEALTH
# -------------------------------------------------------------
elif active_module == "🛠️ Predictive Maintenance":
    st.title("🛠️ Predictive Maintenance & Equipment Health Intelligence")
    st.caption("Agentic FacilityOps AI Platform | Milestone 2 | Smart campus predictive intelligence")

    with st.sidebar:
        st.header("Campus Facility Controls")
        st.success("🟢 SQLite Database: Connected")
        a_stats = get_asset_stats()
        alt_stats = get_alert_stats()
        st.markdown(f"**Registered Assets:** `{a_stats['total_assets']}` (`{a_stats['operational']}` Operational)")
        st.markdown(f"**Active Alarms:** `{alt_stats['active']}` (`{alt_stats['critical_active']}` Critical)")
        st.divider()
        st.caption("Telemetry readings are simulated for demonstration; benchmark models trained on UCI AI4I 2020.")

    # Top Horizontal Tabs Navigation - Placed like Milestone 1 Energy Agent
    (
        tab_overview,
        tab_assets,
        tab_sensors,
        tab_health,
        tab_prediction,
        tab_diagnosis,
        tab_agent,
        tab_orders,
        tab_alerts,
        tab_reports
    ) = st.tabs([
        "Overview",
        "Asset Management",
        "Sensor Monitoring",
        "Equipment Health",
        "Failure Prediction",
        "Fault Diagnosis",
        "AI Maintenance Agent",
        "Work Orders",
        "Alerts & Notifications",
        "Reports"
    ])

    with tab_overview:
        render_maintenance_overview()

    with tab_assets:
        render_asset_management()

    with tab_sensors:
        render_sensor_monitoring()

    with tab_health:
        render_equipment_health()

    with tab_prediction:
        render_failure_prediction()

    with tab_diagnosis:
        render_fault_diagnosis()

    with tab_agent:
        render_maintenance_agent()

    with tab_orders:
        render_work_orders()

    with tab_alerts:
        render_alerts()

    with tab_reports:
        render_reports()

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 2 | Predictive Maintenance & Equipment Health Intelligence.")

# -------------------------------------------------------------
# MODULE 3A: OCCUPANCY INTELLIGENCE (MILESTONE 3)
# -------------------------------------------------------------
elif active_module == "👥 Occupancy Intelligence":
    st.title("👥 Campus Occupancy & Space Intelligence")
    st.caption("Agentic FacilityOps AI Platform | Milestone 3 | Smart campus occupancy analytics & space optimization")

    with st.sidebar:
        st.header("Space & Occupancy Controls")
        st.success("🟢 Occupancy Telemetry: Active")
        occ_snap = get_current_occupancy_snapshot(mode="active")
        st.markdown(f"**Campus Headcount:** `{occ_snap['total_occupancy']:,}` / `{occ_snap['total_capacity']:,}` ({occ_snap['occupancy_rate_pct']}%)")
        st.caption("Peak active weekday business hours. Weekend off-hours baseline: ~111 (5.4%).")
        st.divider()
        st.caption("Telemetry readings are simulated demonstration data.")

    tab_occ_overview, tab_occ_analytics, tab_occ_agent = st.tabs([
        "Occupancy Overview",
        "Occupancy Analytics",
        "Occupancy Agent"
    ])

    with tab_occ_overview:
        render_occupancy_overview()
    with tab_occ_analytics:
        render_occupancy_analytics()
    with tab_occ_agent:
        render_occupancy_agent()

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 3 | Occupancy Intelligence.")

# -------------------------------------------------------------
# MODULE 3B: PHYSICAL SECURITY INTELLIGENCE (MILESTONE 3)
# -------------------------------------------------------------
elif active_module == "🛡️ Physical Security":
    st.title("🛡️ Physical Security & Access Intelligence")
    st.caption("Agentic FacilityOps AI Platform | Milestone 3 | Physical access control monitoring & incident audit trails")

    with st.sidebar:
        st.header("Security Operations Controls")
        st.success("🟢 Security Intelligence: Active")
        sec_m_stats = get_security_alert_stats()
        st.markdown(f"**Active Security Alarms:** `{sec_m_stats['active_alerts']}` (`{sec_m_stats['critical_active']}` Critical)")
        st.markdown(f"**Under Investigation:** `{sec_m_stats['under_investigation']}`")
        st.divider()
        st.caption("Access logs use strict privacy-preserving pseudonyms (`USER-XXXX`, `CONT-XXXX`).")

    tab_access_monitoring, tab_sec_alerts, tab_sec_agent, tab_sec_reports = st.tabs([
        "Access Monitoring",
        "Security Alerts",
        "Security Agent",
        "Security Reports"
    ])

    with tab_access_monitoring:
        render_access_monitoring()
    with tab_sec_alerts:
        render_security_alerts()
    with tab_sec_agent:
        render_security_agent()
    with tab_sec_reports:
        render_security_reports()

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 3 | Physical Security Intelligence.")

# -------------------------------------------------------------
# MODULE 4A: COST OPTIMIZATION AGENT (MILESTONE 4)
# -------------------------------------------------------------
elif active_module == "💰 Cost Optimization":
    st.title("💰 Cost Optimization & Financial ROI Intelligence")
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Configurable tariffs, breakdown avoidance & savings projections")

    with st.sidebar:
        st.header("Cost Intelligence Controls")
        st.success("🟢 Cost Optimization Agent: Active")
        st.caption("All financial savings and payback projections are ESTIMATED / SIMULATED based on configurable tariffs.")

    render_cost_optimization()

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Cost Optimization Intelligence.")

# -------------------------------------------------------------
# MODULE 4B: CROSS-AGENT INTELLIGENCE ORCHESTRATOR (MILESTONE 4)
# -------------------------------------------------------------
elif active_module == "🧠 Cross-Agent Intelligence":
    st.title("🧠 Cross-Agent Intelligence & Unified Orchestration")
    st.caption("Unified Operations: Coordinating Energy, Maintenance, Occupancy, Security & Cost Optimization Agents")

    tab_orch, tab_bridge = st.tabs([
        "Central Cross-Agent Orchestrator",
        "4-Quadrant Domain Bridge"
    ])

    with tab_orch:
        render_cross_agent_intelligence()

    with tab_bridge:
        m1_df = load_sample_energy()
        render_cross_milestone(m1_df)

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Cross-Agent Intelligence & Unified Operations Bridge.")

# -------------------------------------------------------------
# MODULE 4C: CENTRALIZED FACILITY INTELLIGENCE REPORTS (MILESTONE 4)
# -------------------------------------------------------------
elif active_module == "📄 Facility Intelligence Reports":
    st.title("📄 Centralized Facility Intelligence Reports")
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Branded Executive PDF Reports & Multi-Domain CSV Exports")

    render_facility_reports()

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Facility Intelligence Reporting Center.")

# -------------------------------------------------------------
# MODULE 4D: SYSTEM ADMINISTRATION & DEPLOYMENT (MILESTONE 4)
# -------------------------------------------------------------
elif active_module == "⚙️ System Administration":
    st.title("⚙️ System Administration & Enterprise Deployment")
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Database health, environment configuration & deployment posture")

    render_system_admin()

    st.divider()
    st.caption("Agentic FacilityOps AI Platform | Milestone 4 | Enterprise System Administration.")
