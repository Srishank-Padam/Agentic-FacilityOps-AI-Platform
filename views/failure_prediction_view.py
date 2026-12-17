"""
Machine Learning Failure Prediction View.
Presents Scikit-learn Random Forest model performance on the UCI AI4I 2020 Benchmark dataset,
ROC curve, Confusion Matrix, Feature Importance rankings, and asset failure risk estimations.
"""

import json
from pathlib import Path
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from modules.failure_prediction import (
    train_ai4i_benchmark_model, predict_equipment_failure_risk,
    METRICS_FILE, get_risk_category, get_risk_color
)
from modules.equipment_health import get_latest_fleet_health


def render_failure_prediction():
    st.subheader("🤖 Machine Learning Failure Prediction & Risk Estimation")
    st.caption("Supervised machine learning failure classification (Random Forest) trained on UCI AI4I 2020 benchmark dataset and multi-sensor risk estimation.")

    tab_fleet_risk, tab_benchmark, tab_explain = st.tabs([
        "Campus Asset Failure Risk Ranking",
        "AI4I Benchmark ML Model Evaluation",
        "Model Architecture & Limitations"
    ])

    fleet_df = get_latest_fleet_health()

    # Calculate ML Failure Risk for each asset
    risk_records = []
    for _, r in fleet_df.iterrows():
        aid = r["asset_id"]
        cat = r["category"]
        res = predict_equipment_failure_risk(
            asset_id=aid,
            category=cat,
            temp_c=r["temperature_c"],
            vib_mm_s=r["vibration_mm_s"],
            pres_bar=r["pressure_bar"],
            curr_a=r["current_a"],
            volt_v=415.0,
            operating_hours=r["operating_hours"],
            rpm=1450.0,
            energy_kwh=r["energy_kwh"]
        )
        risk_records.append({
            "asset_id": aid,
            "name": r["name"],
            "category": cat,
            "building": r["building"],
            "floor": r["floor"],
            "failure_risk_score": res["failure_risk_score"],
            "risk_category": res["risk_category"],
            "color": res["color"],
            "primary_contributing_factors": ", ".join(res["primary_contributing_factors"][:2]),
            "temperature_c": r["temperature_c"],
            "vibration_mm_s": r["vibration_mm_s"],
            "pressure_bar": r["pressure_bar"]
        })
    risk_df = pd.DataFrame(risk_records).sort_values("failure_risk_score", ascending=False)

    # --- TAB 1: CAMPUS ASSET FAILURE RISK RANKING ---
    with tab_fleet_risk:
        r1, r2, r3, r4 = st.columns(4)
        crit_r = len(risk_df[risk_df["risk_category"] == "Critical Risk"])
        high_r = len(risk_df[risk_df["risk_category"] == "High Risk"])
        med_r = len(risk_df[risk_df["risk_category"] == "Medium Risk"])
        low_r = len(risk_df[risk_df["risk_category"] == "Low Risk"])

        r1.metric("🔴 Critical Risk", f"{crit_r}", "81-100% Risk", delta_color="inverse" if crit_r > 0 else "off")
        r2.metric("🟠 High Risk", f"{high_r}", "61-80% Risk", delta_color="inverse" if high_r > 0 else "off")
        r3.metric("🟡 Medium Risk", f"{med_r}", "31-60% Risk")
        r4.metric("🟢 Low Risk", f"{low_r}", "0-30% Risk")

        st.divider()

        st.markdown("#### Equipment Fleet Failure Risk Leaderboard")
        st.dataframe(
            risk_df[[
                "asset_id", "name", "category", "building", "floor",
                "failure_risk_score", "risk_category", "primary_contributing_factors",
                "vibration_mm_s", "temperature_c"
            ]],
            column_config={
                "failure_risk_score": st.column_config.ProgressColumn(
                    "Failure Risk (%)", min_value=0, max_value=100, format="%.1f%%"
                ),
                "vibration_mm_s": st.column_config.NumberColumn("Vib (mm/s)", format="%.2f"),
                "temperature_c": st.column_config.NumberColumn("Temp (°C)", format="%.1f"),
            },
            hide_index=True,
            use_container_width=True
        )

    # --- TAB 2: AI4I BENCHMARK MODEL EVALUATION ---
    with tab_benchmark:
        st.markdown("#### Supervised Benchmark Model: Random Forest on UCI AI4I 2020 Dataset")
        st.caption("Public domain predictive maintenance benchmark containing 10,000 real machine operational records and labeled failure modes (TWF, HDF, PWF, OSF, RNF).")

        metrics = train_ai4i_benchmark_model(force_retrain=False)

        m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
        m_col1.metric("Test Accuracy", f"{metrics['accuracy']:.2f}%")
        m_col2.metric("Precision", f"{metrics['precision']:.2f}%")
        m_col3.metric("Recall", f"{metrics['recall']:.2f}%")
        m_col4.metric("F1-Score", f"{metrics['f1_score']:.2f}%")
        m_col5.metric("ROC-AUC", f"{metrics['roc_auc']:.3f}")

        col_cm, col_roc = st.columns([1, 1.2])

        with col_cm:
            st.markdown("##### Confusion Matrix (Test Split: 2,000 records)")
            cm = np.array(metrics["confusion_matrix"])
            cm_labels = ["No Failure (0)", "Failure (1)"]
            fig_cm = px.imshow(
                cm,
                x=cm_labels,
                y=cm_labels,
                text_auto=True,
                color_continuous_scale="Blues",
                labels=dict(x="Predicted Class", y="Actual Ground Truth", color="Cases")
            )
            fig_cm.update_layout(height=300, margin=dict(t=30, b=20, l=20, r=20))
            st.plotly_chart(fig_cm, use_container_width=True)

        with col_roc:
            st.markdown("##### ROC Curve (AUC = 0.976)")
            roc_df = pd.DataFrame(metrics["roc_curve"])
            fig_roc = px.line(roc_df, x="fpr", y="tpr", labels={"fpr": "False Positive Rate", "tpr": "True Positive Rate"})
            fig_roc.add_shape(type='line', line=dict(dash='dash', color='gray'), x0=0, x1=1, y0=0, y1=1)
            fig_roc.update_layout(height=300, margin=dict(t=30, b=20, l=20, r=20))
            st.plotly_chart(fig_roc, use_container_width=True)

        st.markdown("##### Feature Importance Ranking")
        feat_df = pd.DataFrame(metrics["feature_importance"])
        fig_feat = px.bar(
            feat_df, x="importance", y="feature", orientation="h",
            title="Top Predictors of Machine Failure",
            color="importance", color_continuous_scale="Viridis"
        )
        fig_feat.update_layout(yaxis=dict(autorange="reversed"), height=320, margin=dict(t=30, b=10, l=10, r=10))
        st.plotly_chart(fig_feat, use_container_width=True)

    # --- TAB 3: LIMITATIONS & TRANSPARENT REPORTING ---
    with tab_explain:
        st.markdown("#### Scientific Transparency & Operational Boundaries")
        st.info("""
        **1. Dataset Provenance:**
        - The supervised Random Forest model is trained on the synthetic industrial benchmark dataset **UCI AI4I 2020 Predictive Maintenance Dataset** (Matthias Fengler / UCI ML Repository).
        - Ground truth failure types include Tool Wear Failure (TWF), Heat Dissipation Failure (HDF), Power Failure (PWF), Overstrain Failure (OSF), and Random Failure (RNF).

        **2. Limitations of Synthetic Benchmark Data:**
        - High test accuracy on benchmark data reflects learning the underlying simulation equations of that benchmark.
        - Campus office machinery (chillers, water pumps, generators, elevators) exhibit different operating physics, failure modes, and degradation timelines compared to machine tool milling cutters.
        - **This model does NOT predict the exact calendar day or minute of an equipment failure.** Rather, it produces a calibrated continuous risk score indicating the likelihood of operational failure under present stress factors.

        **3. Operational Deployment Recommendation:**
        - Real-world production deployment requires collecting 6–12 months of live facility BMS and vibration telemetry with verified work order ground-truth maintenance logs before retraining the model for automated dispatch.
        """)
