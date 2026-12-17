"""
Occupancy Analytics Engine Module.
Computes comprehensive facility occupancy statistics, space utilization metrics,
time-series trend curves, zone capacity monitoring, and overcrowding diagnostics.
"""

from typing import Dict, Any, List, Optional, Tuple
import pandas as pd
import numpy as np
from database.database import get_connection


def get_current_occupancy_snapshot(
    df: Optional[Any] = None,
    mode: str = "active",
    *args,
    **kwargs
) -> Dict[str, Any]:
    """
    Extract a representative snapshot of occupancy across all campus zones.
    
    Parameters:
        df: Optional DataFrame of occupancy readings (or mode string if passed as first arg).
        mode: 
          - "active": Selects the latest active business hours timestamp (weekday midday),
                      reflecting representative campus headcount (~1,622 / 2,058, 78.8%).
          - "latest": Selects the literal latest record in the database (which on Sunday evening is 111 / 2,058, 5.4%).
    """
    # Robust argument handling
    if isinstance(df, str):
        mode = df
        df = None
    if "mode" in kwargs:
        mode = kwargs["mode"]
    if "df" in kwargs:
        df = kwargs["df"]

    if df is None or (hasattr(df, "empty") and df.empty):
        conn = get_connection()
        query = "SELECT * FROM occupancy_readings ORDER BY timestamp DESC LIMIT 4000;"
        work_df = pd.read_sql_query(query, conn)
        conn.close()
    else:
        work_df = df.copy()

    if work_df.empty:
        return {
            "timestamp": "N/A",
            "mode": mode,
            "total_occupancy": 0,
            "total_capacity": 0,
            "occupancy_rate_pct": 0.0,
            "available_capacity": 0,
            "building_breakdown": {},
            "zones_snapshot": pd.DataFrame(),
            "overcrowded_zones_count": 0,
            "warning_zones_count": 0
        }

    work_df["dt"] = pd.to_datetime(work_df["timestamp"])

    if mode == "active":
        # Target active weekday business hours (11:00 to 15:00)
        active_mask = (work_df["dt"].dt.day_of_week < 5) & (work_df["dt"].dt.hour.isin([11, 12, 13, 14, 15]))
        active_subset = work_df[active_mask]
        if not active_subset.empty:
            target_ts = active_subset["timestamp"].max()
            snapshot_df = work_df[work_df["timestamp"] == target_ts].copy()
        else:
            target_ts = work_df["timestamp"].max()
            snapshot_df = work_df[work_df["timestamp"] == target_ts].copy()
    else:
        target_ts = work_df["timestamp"].max()
        snapshot_df = work_df[work_df["timestamp"] == target_ts].copy()

    if snapshot_df.empty:
        idx = work_df.groupby(["building", "floor", "zone"])["timestamp"].idxmax()
        snapshot_df = work_df.loc[idx].copy()
        target_ts = snapshot_df["timestamp"].max()

    if snapshot_df.empty:
        return {
            "timestamp": "N/A",
            "total_occupancy": 0,
            "total_capacity": 0,
            "occupancy_rate_pct": 0.0,
            "available_capacity": 0,
            "building_breakdown": {},
            "zones_snapshot": pd.DataFrame(),
            "overcrowded_zones_count": 0,
            "warning_zones_count": 0
        }

    snapshot_df["utilization_pct"] = (snapshot_df["occupancy_count"] / snapshot_df["capacity"] * 100.0).round(1)

    total_occ = int(snapshot_df["occupancy_count"].sum())
    total_cap = int(snapshot_df["capacity"].sum())
    occ_rate = round((total_occ / total_cap * 100.0), 1) if total_cap > 0 else 0.0
    avail_cap = max(0, total_cap - total_occ)

    # Building breakdown
    bldg_group = snapshot_df.groupby("building").agg(
        occupancy=("occupancy_count", "sum"),
        capacity=("capacity", "sum")
    ).reset_index()
    bldg_group["utilization_pct"] = (bldg_group["occupancy"] / bldg_group["capacity"] * 100.0).round(1)

    # Status classification
    # Normal: <80%, Warning: 80-99%, Critical/Overcrowded: >=100%
    def classify_status(row):
        if row["occupancy_count"] >= row["capacity"]:
            return "Overcrowded (>=100%)"
        elif row["occupancy_count"] >= row["capacity"] * 0.8:
            return "Warning (>=80%)"
        elif row["utilization_pct"] < 25.0:
            return "Underutilized (<25%)"
        else:
            return "Optimal (25-79%)"

    snapshot_df["status"] = snapshot_df.apply(classify_status, axis=1)

    overcrowded = snapshot_df[snapshot_df["occupancy_count"] >= snapshot_df["capacity"]]
    warning_zones = snapshot_df[(snapshot_df["occupancy_count"] >= snapshot_df["capacity"] * 0.8) & 
                                (snapshot_df["occupancy_count"] < snapshot_df["capacity"])]

    latest_ts = snapshot_df["timestamp"].max()

    return {
        "timestamp": latest_ts,
        "total_occupancy": total_occ,
        "total_capacity": total_cap,
        "occupancy_rate_pct": occ_rate,
        "available_capacity": avail_cap,
        "building_breakdown": bldg_group.to_dict(orient="records"),
        "zones_snapshot": snapshot_df.sort_values("utilization_pct", ascending=False),
        "overcrowded_zones_count": len(overcrowded),
        "warning_zones_count": len(warning_zones)
    }


def compute_time_trends(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute time-based analytics: hourly curves, daily totals, weekday vs weekend patterns,
    and identify peak occupancy hours.
    """
    if df.empty:
        return {}

    work_df = df.copy()
    work_df["timestamp"] = pd.to_datetime(work_df["timestamp"])
    work_df["hour"] = work_df["timestamp"].dt.hour
    work_df["date"] = work_df["timestamp"].dt.date
    work_df["day_name"] = work_df["timestamp"].dt.day_name()
    work_df["is_weekend"] = work_df["timestamp"].dt.day_of_week >= 5
    work_df["day_type"] = work_df["is_weekend"].map({True: "Weekend", False: "Weekday"})

    # 1. Hourly campus occupancy by day_type
    hourly_trend = work_df.groupby(["hour", "day_type"])["occupancy_count"].mean().reset_index()
    hourly_trend["occupancy_count"] = hourly_trend["occupancy_count"].round(1)

    # 2. Hourly by building
    hourly_bldg = work_df.groupby(["hour", "building"])["occupancy_count"].mean().reset_index()
    hourly_bldg["occupancy_count"] = hourly_bldg["occupancy_count"].round(1)

    # 3. Daily trends
    daily_trend = work_df.groupby(["date", "building"])["occupancy_count"].mean().reset_index()
    daily_trend["occupancy_count"] = daily_trend["occupancy_count"].round(1)
    daily_trend["date"] = daily_trend["date"].astype(str)

    # 4. Weekday vs Weekend aggregation
    day_type_summary = work_df.groupby("day_type")["occupancy_count"].agg(["mean", "max", "min"]).round(1).to_dict(orient="index")

    # 5. Peak Hours Calculation (on weekdays)
    weekday_hourly = work_df[~work_df["is_weekend"]].groupby("hour")["occupancy_count"].mean().sort_values(ascending=False)
    peak_hours = weekday_hourly.head(3).index.tolist()

    return {
        "hourly_trend": hourly_trend,
        "hourly_by_building": hourly_bldg,
        "daily_trend": daily_trend,
        "day_type_summary": day_type_summary,
        "peak_hours": peak_hours,
        "avg_weekday_occupancy": round(float(work_df[~work_df["is_weekend"]]["occupancy_count"].mean()), 1),
        "avg_weekend_occupancy": round(float(work_df[work_df["is_weekend"]]["occupancy_count"].mean()), 1)
    }


def compute_space_utilization(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute space utilization metrics across towers, floors, and specific zones.
    Identifies chronically underutilized areas and high-utilization hot spots.
    """
    if df.empty:
        return {}

    work_df = df.copy()
    work_df["timestamp"] = pd.to_datetime(work_df["timestamp"])
    work_df["is_work_hours"] = (work_df["timestamp"].dt.day_of_week < 5) & (work_df["timestamp"].dt.hour.between(9, 17))

    # Zone-level metrics during core business hours (9 AM - 5 PM weekdays)
    work_hours_df = work_df[work_df["is_work_hours"]]
    if work_hours_df.empty:
        work_hours_df = work_df

    zone_metrics = work_hours_df.groupby(["building", "floor", "zone"]).agg(
        avg_occupancy=("occupancy_count", "mean"),
        max_occupancy=("occupancy_count", "max"),
        capacity=("capacity", "first")
    ).reset_index()

    zone_metrics["avg_utilization_pct"] = (zone_metrics["avg_occupancy"] / zone_metrics["capacity"] * 100.0).round(1)
    zone_metrics["max_utilization_pct"] = (zone_metrics["max_occupancy"] / zone_metrics["capacity"] * 100.0).round(1)

    # Floor-level metrics
    floor_metrics = work_hours_df.groupby(["building", "floor"]).agg(
        avg_occupancy=("occupancy_count", "sum"),
        total_capacity=("capacity", "sum")
    ).reset_index()
    # Average across timestamps for each floor
    floor_ts = work_hours_df.groupby(["timestamp", "building", "floor"]).agg(
        occ=("occupancy_count", "sum"),
        cap=("capacity", "sum")
    ).reset_index()
    floor_summary = floor_ts.groupby(["building", "floor"]).agg(
        avg_occupancy=("occ", "mean"),
        total_capacity=("cap", "first")
    ).reset_index()
    floor_summary["utilization_pct"] = (floor_summary["avg_occupancy"] / floor_summary["total_capacity"] * 100.0).round(1)

    # Underutilized spaces (< 25% avg work-hour utilization)
    underutilized = zone_metrics[zone_metrics["avg_utilization_pct"] < 25.0].sort_values("avg_utilization_pct", ascending=True)

    # High utilization zones (> 75% avg work-hour utilization)
    high_utilization = zone_metrics[zone_metrics["avg_utilization_pct"] >= 75.0].sort_values("avg_utilization_pct", ascending=False)

    # Historical Overcrowding breaches (where occupancy_count > capacity)
    breaches_df = work_df[work_df["occupancy_count"] > work_df["capacity"]].copy()
    breaches_df["over_by"] = breaches_df["occupancy_count"] - breaches_df["capacity"]
    breaches_df["breach_pct"] = (breaches_df["occupancy_count"] / breaches_df["capacity"] * 100.0).round(1)

    return {
        "zone_metrics": zone_metrics.sort_values("avg_utilization_pct", ascending=False),
        "floor_metrics": floor_summary.sort_values("utilization_pct", ascending=False),
        "underutilized_zones": underutilized,
        "high_utilization_zones": high_utilization,
        "historical_breaches": breaches_df.sort_values("timestamp", ascending=False)
    }
