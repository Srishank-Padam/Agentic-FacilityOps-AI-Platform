"""
Equipment Health Monitoring View.
Displays deterministic, explainable equipment health scores (0-100),
health categories (Healthy, Good, Warning, Critical), detailed deduction calculators,
and 48-hour condition trends.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from modules.equipment_health import (
    get_latest_fleet_health, get_asset_health_history,
    calculate_equipment_health, EQUIPMENT_BASELINES
)


def render_equipment_health():
    st.subheader("🩺 Equipment Health Monitoring & Scoring")
    st.caption("Deterministic, physics-informed health scoring engine with transparent deduction explanations.")

    tab_fleet, tab_calc, tab_trend = st.tabs([
        "Fleet Health Matrix",
        "Explainable Health Score Calculator",
        "48-Hour Health Score History"
    ])

    fleet_df = get_latest_fleet_health()

    # --- TAB 1: FLEET HEALTH MATRIX ---
    with tab_fleet:
        st.markdown("#### Overall Equipment Condition Index")
        h_col1, h_col2, h_col3, h_col4 = st.columns(4)

        healthy_cnt = len(fleet_df[fleet_df["health_category"] == "Healthy"])
        good_cnt = len(fleet_df[fleet_df["health_category"] == "Good"])
        warn_cnt = len(fleet_df[fleet_df["health_category"] == "Warning"])
        crit_cnt = len(fleet_df[fleet_df["health_category"] == "Critical"])

        h_col1.metric("🟢 Healthy", f"{healthy_cnt}", "Score 90-100")
        h_col2.metric("🔵 Good", f"{good_cnt}", "Score 75-89")
        h_col3.metric("🟡 Warning", f"{warn_cnt}", "Score 50-74" if warn_cnt == 0 else f"{warn_cnt} Machinery", delta_color="inverse" if warn_cnt > 0 else "off")
        h_col4.metric("🔴 Critical", f"{crit_cnt}", "Score 0-49" if crit_cnt == 0 else f"{crit_cnt} Immediate", delta_color="inverse" if crit_cnt > 0 else "off")

        st.divider()

        # Fleet Ranking Table
        st.markdown("#### Asset Health Score Leaderboard")
        st.dataframe(
            fleet_df[[
                "asset_id", "name", "category", "building", "floor",
                "health_score", "health_category", "primary_risk",
                "temperature_c", "vibration_mm_s", "pressure_bar", "operating_hours"
            ]].sort_values("health_score", ascending=True),
            column_config={
                "health_score": st.column_config.ProgressColumn(
                    "Health Score (0-100)", min_value=0, max_value=100, format="%.1f"
                ),
                "temperature_c": st.column_config.NumberColumn("Temp (°C)", format="%.1f"),
                "vibration_mm_s": st.column_config.NumberColumn("Vib (mm/s)", format="%.2f"),
                "pressure_bar": st.column_config.NumberColumn("Pressure (bar)", format="%.2f"),
                "operating_hours": st.column_config.NumberColumn("Hours", format="%.0f"),
            },
            hide_index=True,
            use_container_width=True
        )

    # --- TAB 2: EXPLAINABLE SCORE CALCULATOR ---
    with tab_calc:
        st.markdown("#### Transparent Health Score Calculation Breakdown")
        st.write("Inspect how the algorithm calculates the health score for any asset using engineering deviation penalties.")

        asset_ids = fleet_df["asset_id"].tolist()
        sel_asset_id = st.selectbox("Select Asset to Audit", asset_ids, key="health_audit_asset")
        asset_row = fleet_df[fleet_df["asset_id"] == sel_asset_id].iloc[0]

        # Calculate breakdown
        calc_result = calculate_equipment_health(
            category=asset_row["category"],
            temp_c=asset_row["temperature_c"],
            vib_mm_s=asset_row["vibration_mm_s"],
            pres_bar=asset_row["pressure_bar"],
            curr_a=asset_row["current_a"],
            volt_v=415.0,
            operating_hours=asset_row["operating_hours"]
        )

        left_g, right_d = st.columns([1, 1.8])

        with left_g:
            # Health Score Gauge
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=calc_result["health_score"],
                title={'text': f"{sel_asset_id} Health Score", 'font': {'size': 18}},
                gauge={
                    'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                    'bar': {'color': calc_result["color"]},
                    'bgcolor': "white",
                    'borderwidth': 2,
                    'bordercolor': "gray",
                    'steps': [
                        {'range': [0, 50], 'color': 'rgba(220, 53, 69, 0.25)'},
                        {'range': [50, 75], 'color': 'rgba(255, 193, 7, 0.25)'},
                        {'range': [75, 90], 'color': 'rgba(23, 162, 184, 0.25)'},
                        {'range': [90, 100], 'color': 'rgba(40, 167, 69, 0.25)'}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 3},
                        'thickness': 0.75,
                        'value': 50
                    }
                }
            ))
            fig_gauge.update_layout(height=260, margin=dict(t=30, b=10, l=10, r=10))
            st.plotly_chart(fig_gauge, use_container_width=True)
            st.markdown(f"**Classification:** <span style='color:{calc_result['color']}; font-weight:bold; font-size:18px;'>{calc_result['health_category']}</span>", unsafe_allow_html=True)
            st.markdown(f"**Total Deductions Applied:** `{calc_result['total_deduction']} points`")

        with right_d:
            st.markdown("##### Mathematical Deduction Breakdown")
            st.write("Formula: `Health Score = 100 - sum(parameter_penalties)`")

            if calc_result["deductions"]:
                deduct_df = pd.DataFrame(calc_result["deductions"])
                st.dataframe(
                    deduct_df[["parameter", "observed", "threshold", "deduction", "severity", "impact"]],
                    column_config={
                        "deduction": st.column_config.NumberColumn("Points Deducted", format="-%.1f"),
                    },
                    hide_index=True,
                    use_container_width=True
                )
            else:
                st.success("✅ Zero deductions applied. All sensor parameters are within baseline engineering safety bounds.")

            st.markdown(f"**Primary Engineering Diagnosis:** {calc_result['primary_risk']}")

    # --- TAB 3: 48-HOUR HEALTH SCORE TREND ---
    with tab_trend:
        st.markdown("#### 48-Hour Equipment Health Score Timeline")
        trend_aid = st.selectbox("Select Asset for Health History", fleet_df["asset_id"].tolist(), key="trend_aid_sel")
        trend_df = get_asset_health_history(trend_aid, limit=48)

        if not trend_df.empty:
            trend_df["timestamp"] = pd.to_datetime(trend_df["timestamp"])
            fig_trend = px.line(
                trend_df, x="timestamp", y="health_score",
                title=f"{trend_aid} — Health Score Trend (Past 48 Hours)",
                markers=True,
                labels={"health_score": "Health Score", "timestamp": "Timestamp"}
            )
            # Add threshold reference bands
            fig_trend.add_hrect(y0=0, y1=50, fillcolor="red", opacity=0.1, line_width=0, annotation_text="Critical Region (<50)")
            fig_trend.add_hrect(y0=50, y1=75, fillcolor="orange", opacity=0.1, line_width=0, annotation_text="Warning Region (50-74)")
            fig_trend.add_hrect(y0=75, y1=100, fillcolor="green", opacity=0.1, line_width=0, annotation_text="Healthy/Good Region (75-100)")
            fig_trend.update_layout(height=340, margin=dict(t=30, b=20, l=10, r=10), yaxis_range=[0, 105])
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            st.info("No historical readings found for this asset.")
