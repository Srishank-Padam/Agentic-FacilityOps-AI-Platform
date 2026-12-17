"""
Explainable Rule-Based Energy AI Agent Module (Milestone 1 Reusable Service).
Encapsulates utility consumption analytics, Isolation Forest anomaly detection,
after-hours energy wastage quantification, and prioritized conservation recommendations.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from utils.config import get_logger

logger = get_logger("energy_agent")
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SAMPLE_ENERGY_CSV = DATA_DIR / "sample_energy_data.csv"


def load_energy_dataset(csv_path: Optional[Path] = None) -> pd.DataFrame:
    """Load and validate the campus energy & water utility dataset."""
    path = csv_path or SAMPLE_ENERGY_CSV
    if not Path(path).exists():
        logger.warning(f"Energy dataset not found at {path}")
        return pd.DataFrame()

    df = pd.read_csv(path)
    required = ["timestamp", "building", "occupancy", "temperature_c", "electricity_kwh", "water_liters"]
    if any(col not in df.columns for col in required):
        logger.error("Energy dataset missing required columns.")
        return pd.DataFrame()

    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    for col in ["occupancy", "temperature_c", "electricity_kwh", "water_liters"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required).copy()
    df = df[(df["electricity_kwh"] >= 0) & (df["water_liters"] >= 0)]
    if df.empty:
        return df

    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour
    df["energy_per_person"] = df["electricity_kwh"] / df["occupancy"].clip(lower=1)
    return df


class EnergyAgent:
    """
    Explainable Rule-Based Energy Agent with Isolation Forest Anomaly Detection.
    """

    def __init__(self, df: Optional[pd.DataFrame] = None, contamination: float = 0.045):
        self.contamination = contamination
        self.df = df if df is not None else load_energy_dataset()

    def run_analysis(
        self,
        df: Optional[pd.DataFrame] = None,
        work_start_hour: int = 8,
        work_end_hour: int = 19
    ) -> Dict[str, Any]:
        """
        Execute energy analytics, Isolation Forest anomaly detection,
        after-hours wastage detection, and structured recommendations.
        """
        data = df.copy() if df is not None else (self.df.copy() if self.df is not None else pd.DataFrame())
        if data.empty:
            return {
                "status": "empty",
                "metrics": {},
                "building_summary": pd.DataFrame(),
                "recommendations": [],
                "anomalies_df": pd.DataFrame(),
                "processed_df": data
            }

        if "hour" not in data.columns:
            data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce")
            data["date"] = data["timestamp"].dt.date
            data["hour"] = data["timestamp"].dt.hour
            data["energy_per_person"] = data["electricity_kwh"] / data["occupancy"].clip(lower=1)

        # Unsupervised Isolation Forest anomaly detection
        features = data[["electricity_kwh", "water_liters", "occupancy", "temperature_c", "energy_per_person"]].replace(
            [np.inf, -np.inf], np.nan
        ).fillna(0)
        iso_model = IsolationForest(contamination=self.contamination, random_state=42, n_estimators=150)
        data["anomaly_prediction"] = (iso_model.fit_predict(features) == -1).astype(int)
        data["anomaly_score"] = -iso_model.decision_function(features)

        # Normalize to monthly equivalent based on dataset duration
        min_ts = data["timestamp"].min()
        max_ts = data["timestamp"].max()
        span_days = max(1.0, (max_ts - min_ts).total_seconds() / 86400.0 + (1.0 / 24.0))
        monthly_scale = 30.0 / span_days

        total_kwh = float(data["electricity_kwh"].sum())
        total_water_liters = float(data["water_liters"].sum())
        avg_hourly_kwh = float(data["electricity_kwh"].mean())
        anomaly_count = int(data["anomaly_prediction"].sum())

        # After-hours calculation (outside work_start_hour..work_end_hour)
        after_hours_mask = (data["hour"] < work_start_hour) | (data["hour"] >= work_end_hour)
        off_hours_df = data[after_hours_mask]
        on_hours_df = data[~after_hours_mask]

        off_hours_kwh = float(off_hours_df["electricity_kwh"].sum()) if not off_hours_df.empty else 0.0
        off_hours_avg = float(off_hours_df["electricity_kwh"].mean()) if not off_hours_df.empty else 0.0
        on_hours_avg = float(on_hours_df["electricity_kwh"].mean()) if not on_hours_df.empty else avg_hourly_kwh

        # Building-level aggregation
        bldg_summary = data.groupby("building").agg(
            total_kwh=("electricity_kwh", "sum"),
            avg_hourly_kwh=("electricity_kwh", "mean"),
            total_water_liters=("water_liters", "sum"),
            avg_occupancy=("occupancy", "mean"),
            anomalies=("anomaly_prediction", "sum"),
            records=("electricity_kwh", "count")
        ).reset_index()

        # Calculate after-hours per building
        off_bldg = off_hours_df.groupby("building")["electricity_kwh"].sum().rename("after_hours_kwh")
        bldg_summary = bldg_summary.merge(off_bldg, on="building", how="left")
        bldg_summary["after_hours_kwh"] = bldg_summary["after_hours_kwh"].fillna(0.0)
        bldg_summary["after_hours_share_pct"] = (
            bldg_summary["after_hours_kwh"] / bldg_summary["total_kwh"].clip(lower=1.0) * 100.0
        ).round(1)
        bldg_summary["monthly_est_kwh"] = (bldg_summary["total_kwh"] * monthly_scale).round(1)
        bldg_summary = bldg_summary.sort_values("total_kwh", ascending=False)

        recommendations: List[Dict[str, Any]] = []

        # Rule 1: After-hours energy consumption
        if not off_hours_df.empty and off_hours_avg > avg_hourly_kwh * 0.55:
            recommendations.append({
                "id": "ENG-REC-001",
                "title": "High After-Hours Campus Energy Baseline",
                "building": bldg_summary.iloc[0]["building"],
                "priority": "High",
                "detail": (
                    f"After-hours electricity averages {off_hours_avg:.1f} kWh/hr "
                    f"({off_hours_avg / max(1e-5, avg_hourly_kwh) * 100:.0f}% of overall average), "
                    f"totalling {off_hours_kwh:,.1f} kWh over {span_days:.0f} days."
                ),
                "evidence": f"Off-hours ({work_end_hour:02d}:00–{work_start_hour:02d}:00) total {off_hours_kwh:,.1f} kWh across {len(off_hours_df)} hourly logs.",
                "recommended_action": "Implement automated HVAC chillers/AHU shutdown schedules and corridor lighting dimming after office hours."
            })

        # Rule 2: Thermal cooling load stress
        warm_rows = data[data["temperature_c"] >= 28.0]
        if not warm_rows.empty:
            recommendations.append({
                "id": "ENG-REC-002",
                "title": "Elevated Ambient Thermal Cooling Demand",
                "building": warm_rows.groupby("building")["electricity_kwh"].mean().idxmax(),
                "priority": "Medium",
                "detail": (
                    f"{len(warm_rows)} hourly intervals recorded ambient temperatures >= 28°C, "
                    f"driving elevated chiller electrical load."
                ),
                "evidence": f"Peak temperature {data['temperature_c'].max():.1f}°C; warm-period avg load {warm_rows['electricity_kwh'].mean():.1f} kWh/hr.",
                "recommended_action": "Audit cooling tower setpoints, clean AHU intake filters, and optimize chiller staging."
            })

        # Rule 3: Peak demand hour management
        peak_hour = int(data.groupby("hour")["electricity_kwh"].mean().idxmax())
        peak_val = float(data.groupby("hour")["electricity_kwh"].mean().max())
        recommendations.append({
            "id": "ENG-REC-003",
            "title": f"Peak Electrical Demand Management ({peak_hour:02d}:00 Window)",
            "building": bldg_summary.iloc[0]["building"],
            "priority": "High",
            "detail": f"Campus demand consistently peaks at {peak_hour:02d}:00 averaging {peak_val:.1f} kWh/hr per building.",
            "evidence": f"Hourly profile peaks at hour {peak_hour:02d} ({peak_val:.1f} kWh vs campus avg {avg_hourly_kwh:.1f} kWh).",
            "recommended_action": "Stagger heavy equipment startup and pre-cool high-occupancy floors 45 minutes prior to peak tariff windows."
        })

        # Rule 4: Isolation Forest anomalies
        if anomaly_count > 0:
            flagged = data[data["anomaly_prediction"] == 1]
            top_anom_bldg = flagged["building"].value_counts().idxmax()
            recommendations.append({
                "id": "ENG-REC-004",
                "title": "Isolation Forest Consumption Anomalies Detected",
                "building": top_anom_bldg,
                "priority": "High",
                "detail": (
                    f"Unsupervised detector flagged {anomaly_count} abnormal consumption readings "
                    f"({anomaly_count / len(data) * 100:.1f}% of dataset), concentrated in {top_anom_bldg}."
                ),
                "evidence": f"Max flagged reading: {flagged['electricity_kwh'].max():.1f} kWh; {len(flagged[flagged['building'] == top_anom_bldg])} flags in {top_anom_bldg}.",
                "recommended_action": "Cross-examine flagged readings against occupancy logs and HVAC/pump equipment health telemetry."
            })

        # Rule 5: Inter-building disparity
        if len(bldg_summary) > 1 and bldg_summary["avg_hourly_kwh"].max() > bldg_summary["avg_hourly_kwh"].min() * 1.20:
            highest = bldg_summary.iloc[0]
            lowest = bldg_summary.iloc[-1]
            recommendations.append({
                "id": "ENG-REC-005",
                "title": f"Building Energy Intensity Imbalance ({highest['building']})",
                "building": highest["building"],
                "priority": "Medium",
                "detail": (
                    f"{highest['building']} consumes {highest['avg_hourly_kwh']:.1f} kWh/hr vs "
                    f"{lowest['building']} at {lowest['avg_hourly_kwh']:.1f} kWh/hr."
                ),
                "evidence": f"{highest['building']} total {highest['total_kwh']:,.0f} kWh ({highest['after_hours_share_pct']}% after-hours).",
                "recommended_action": "Benchmark chiller COP and AHU VFD schedules in top-consuming building against lower-intensity facilities."
            })

        metrics = {
            "total_kwh": round(total_kwh, 2),
            "monthly_est_kwh": round(total_kwh * monthly_scale, 2),
            "avg_hourly_kwh": round(avg_hourly_kwh, 2),
            "total_water_liters": round(total_water_liters, 2),
            "monthly_est_water_liters": round(total_water_liters * monthly_scale, 2),
            "after_hours_kwh": round(off_hours_kwh, 2),
            "monthly_est_after_hours_kwh": round(off_hours_kwh * monthly_scale, 2),
            "after_hours_avg_kwh": round(off_hours_avg, 2),
            "on_hours_avg_kwh": round(on_hours_avg, 2),
            "anomaly_count": anomaly_count,
            "anomaly_pct": round(anomaly_count / len(data) * 100.0, 2),
            "span_days": round(span_days, 1),
            "peak_hour": peak_hour,
            "building_count": int(data["building"].nunique()),
            "records_count": len(data)
        }

        anomalies_df = data[data["anomaly_prediction"] == 1].sort_values("anomaly_score", ascending=False)

        return {
            "status": "success",
            "metrics": metrics,
            "building_summary": bldg_summary,
            "recommendations": recommendations,
            "anomalies_df": anomalies_df,
            "processed_df": data
        }

    def answer_question(self, question: str) -> str:
        """Deterministic Q&A interface for energy intelligence."""
        q = question.lower().strip()
        analysis = self.run_analysis()
        if analysis["status"] != "success":
            return "No energy utility records available to analyze."

        m = analysis["metrics"]
        bs = analysis["building_summary"]

        if "building" in q or "tower" in q:
            top = bs.iloc[0]
            return f"{top['building']} has the highest electricity usage ({top['total_kwh']:,.1f} kWh over {m['span_days']} days, averaging {top['avg_hourly_kwh']:.1f} kWh/hr)."
        if "anomal" in q or "unusual" in q:
            return f"Isolation Forest flagged {m['anomaly_count']} anomalous readings ({m['anomaly_pct']}% of {m['records_count']:,} records)."
        if "water" in q:
            return f"Total recorded water consumption is {m['total_water_liters']:,.1f} liters (est. {m['monthly_est_water_liters']:,.0f} L/month)."
        if "after" in q or "night" in q or "waste" in q:
            return f"After-hours electricity accounts for {m['after_hours_kwh']:,.1f} kWh across the dataset (avg {m['after_hours_avg_kwh']:.1f} kWh/hr)."
        return (
            f"Recorded {m['records_count']:,} hourly utility records across {m['building_count']} buildings: "
            f"{m['total_kwh']:,.1f} kWh electricity and {m['total_water_liters']:,.1f} L water."
        )
