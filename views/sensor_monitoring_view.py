"""
Sensor Data Integration & Telemetry Monitoring View.
Visualizes multi-parameter telemetry streams, supports CSV uploads with comprehensive validation,
and generates realistic simulated telemetry with deliberate abnormal patterns.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from database.database import get_connection
from modules.asset_management import get_all_assets
from modules.data_loader import load_latest_telemetry, generate_campus_sensor_data, ingest_telemetry_to_db
from modules.data_validation import validate_telemetry_dataframe, REQUIRED_TELEMETRY_FIELDS


def render_sensor_monitoring():
    st.subheader("📡 Sensor Telemetry Integration & Monitoring")
    st.caption("Real-time telemetry ingestion, validation, and multi-sensor operational time-series analysis.")

    tab_charts, tab_upload, tab_table, tab_gen = st.tabs([
        "Multi-Parameter Telemetry Charts",
        "Upload Telemetry CSV",
        "Raw Telemetry Feed Explorer",
        "Simulated Telemetry Generator"
    ])

    # --- TAB 1: TELEMETRY CHARTS ---
    with tab_charts:
        assets_df = get_all_assets()
        asset_list = assets_df["asset_id"].tolist()

        c1, c2 = st.columns([1.5, 1])
        selected_aid = c1.selectbox("Select Equipment Asset", asset_list, key="telemetry_asset_select")
        limit_pts = c2.slider("Telemetry History (Readings)", min_value=24, max_value=336, value=72, step=24)

        conn = get_connection()
        query = """
        SELECT timestamp, temperature_c, vibration_mm_s, pressure_bar, current_a, voltage_v, operating_hours, rpm, energy_kwh
        FROM sensor_readings
        WHERE asset_id = ?
        ORDER BY timestamp DESC LIMIT ?;
        """
        hist_df = pd.read_sql_query(query, conn, params=[selected_aid, limit_pts])
        conn.close()

        if not hist_df.empty:
            hist_df = hist_df.iloc[::-1].reset_index(drop=True)
            hist_df["timestamp"] = pd.to_datetime(hist_df["timestamp"])

            # Latest Telemetry Snapshot Metrics
            latest = hist_df.iloc[-1]
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Temperature", f"{latest['temperature_c']:.1f} °C")
            m2.metric("Vibration", f"{latest['vibration_mm_s']:.2f} mm/s")
            m3.metric("Pressure", f"{latest['pressure_bar']:.2f} bar")
            m4.metric("Motor Current", f"{latest['current_a']:.1f} A")
            m5.metric("Energy Draw", f"{latest['energy_kwh']:.1f} kWh")

            st.divider()

            # Plot 1: Temperature & Vibration
            st.markdown("##### Thermal & Mechanical Vibration Profile")
            fig1 = px.line(
                hist_df, x="timestamp", y=["temperature_c", "vibration_mm_s"],
                title=f"{selected_aid} — Temperature (°C) & Vibration (mm/s)",
                color_discrete_map={"temperature_c": "#e76f51", "vibration_mm_s": "#2a9d8f"}
            )
            fig1.update_layout(height=280, margin=dict(t=30, b=10, l=10, r=10), legend_title_text="Sensor")
            st.plotly_chart(fig1, use_container_width=True)

            # Plot 2: Pressure & Motor Current
            st.markdown("##### Hydraulic Pressure & Electrical Current Profile")
            fig2 = px.line(
                hist_df, x="timestamp", y=["pressure_bar", "current_a"],
                title=f"{selected_aid} — Discharge Pressure (bar) & Motor Current (A)",
                color_discrete_map={"pressure_bar": "#3a86ff", "current_a": "#8338ec"}
            )
            fig2.update_layout(height=280, margin=dict(t=30, b=10, l=10, r=10), legend_title_text="Sensor")
            st.plotly_chart(fig2, use_container_width=True)

            # Plot 3: Energy & Voltage
            st.markdown("##### Energy Consumption & Power Quality Profile")
            fig3 = px.line(
                hist_df, x="timestamp", y=["energy_kwh", "voltage_v"],
                title=f"{selected_aid} — Energy Consumption (kWh) & Supply Voltage (V)",
                color_discrete_map={"energy_kwh": "#f4a261", "voltage_v": "#457b9d"}
            )
            fig3.update_layout(height=280, margin=dict(t=30, b=10, l=10, r=10), legend_title_text="Sensor")
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.warning(f"No telemetry readings recorded for asset '{selected_aid}'.")

    # --- TAB 2: CSV UPLOAD & VALIDATION ---
    with tab_upload:
        st.markdown("#### Ingest External Telemetry CSV")
        st.write("Upload a CSV file containing machine sensor telemetry. The file will undergo automated validation.")
        st.info(f"**Required Fields:** `{', '.join(REQUIRED_TELEMETRY_FIELDS)}`")

        uploaded_telemetry = st.file_uploader("Upload Telemetry CSV", type=["csv"], key="telemetry_csv_uploader")
        if uploaded_telemetry is not None:
            raw_upload = pd.read_csv(uploaded_telemetry)
            st.markdown("##### Validation Diagnostics")
            valid_df, invalid_df, summary = validate_telemetry_dataframe(raw_upload, check_registered_assets=True)

            c_v1, c_v2, c_v3, c_v4 = st.columns(4)
            c_v1.metric("Total Submitted", f"{summary['total_records']:,}")
            c_v2.metric("Valid Clean Records", f"{summary['valid_records']:,}", delta="Ready to Ingest" if summary['valid_records'] > 0 else "None")
            c_v3.metric("Invalid / Rejected", f"{summary['invalid_records']:,}", delta_color="inverse")
            c_v4.metric("Duplicates Dropped", f"{summary['duplicates_removed']:,}")

            if summary["issues"]:
                for iss in summary["issues"]:
                    st.warning(f"⚠️ {iss}")

            if not valid_df.empty:
                st.markdown("##### Preview of Validated Records")
                st.dataframe(valid_df.head(20), use_container_width=True, hide_index=True)

                if st.button("💾 Ingest Validated Readings into SQLite Database", type="primary"):
                    ingested_count = ingest_telemetry_to_db(valid_df, is_simulated=0)
                    st.success(f"Successfully ingested {ingested_count} records into SQLite `sensor_readings` table!")
                    st.rerun()

            if not invalid_df.empty:
                with st.expander("Inspect Rejected Records"):
                    st.dataframe(invalid_df.head(50), use_container_width=True, hide_index=True)

    # --- TAB 3: RAW TELEMETRY FEED ---
    with tab_table:
        st.markdown("#### Database Telemetry Stream")
        recent_telemetry = load_latest_telemetry(limit=250)
        st.caption(f"Showing latest {len(recent_telemetry)} records from SQLite database.")
        st.dataframe(recent_telemetry, use_container_width=True, hide_index=True)

    # --- TAB 4: SIMULATED TELEMETRY GENERATOR ---
    with tab_gen:
        st.markdown("#### Realistic Campus Telemetry Generator")
        st.write("Generates multi-sensor time-series telemetry representing 10 Infosys campus equipment units across Towers A, B, and C.")
        st.write("Introduces deliberate mechanical anomalies for system demonstration:")
        st.markdown("""
        - **HVAC-002**: Progressive bearing raceway spalling (vibration rises to 4.8 mm/s, discharge temp to 34°C).
        - **PUMP-002**: Suction line cavitation and strainer blockage (suction pressure collapse, current oscillations).
        - **GEN-001**: Running hours nearing 500h preventive maintenance overhaul threshold.
        - **ELEV-002**: Guide rail friction and roller guide tire wear (intermittent vibration surges).
        """)

        g1, g2 = st.columns(2)
        gen_days = g1.slider("Simulation Duration (Days)", 3, 30, 14)
        gen_interval = g2.selectbox("Telemetry Sampling Interval", [60, 30, 15], format_func=lambda x: f"{x} Minutes")

        if st.button("🚀 Re-Generate Campus Telemetry Dataset", type="primary"):
            with st.spinner("Simulating multi-sensor physical telemetry..."):
                sim_df = generate_campus_sensor_data(days=gen_days, interval_minutes=gen_interval)
                valid_sim, _, _ = validate_telemetry_dataframe(sim_df, check_registered_assets=False)
                ingest_telemetry_to_db(valid_sim, is_simulated=1)
                st.success(f"Generated and ingested {len(valid_sim):,} simulated telemetry records across 10 assets!")
                st.rerun()

        st.caption("Transparency notice: All generated readings are simulated for demonstration and not collected from live Infosys campus BMS or IoT sensors.")
