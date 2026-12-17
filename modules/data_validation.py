"""
Sensor Data Validation Module.
Performs rigorous schema checks, timestamp verification, numerical bounds checking,
duplicate detection, and missing-value diagnostics for telemetry feeds.
"""

from typing import Tuple, Dict, Any, List
import pandas as pd
import numpy as np
from database.database import get_connection

REQUIRED_TELEMETRY_FIELDS = [
    "timestamp",
    "asset_id",
    "temperature_c",
    "vibration_mm_s",
    "pressure_bar",
    "current_a",
    "voltage_v",
    "operating_hours",
    "rpm",
    "energy_kwh"
]

SENSOR_BOUNDS = {
    "temperature_c": (-20.0, 180.0),
    "vibration_mm_s": (0.0, 50.0),
    "pressure_bar": (0.0, 50.0),
    "current_a": (0.0, 500.0),
    "voltage_v": (0.0, 600.0),
    "operating_hours": (0.0, 150000.0),
    "rpm": (0.0, 12000.0),
    "energy_kwh": (0.0, 1000.0)
}


def validate_telemetry_dataframe(df: pd.DataFrame, check_registered_assets: bool = True) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Validate telemetry data against engineering limits, schema requirements,
    and database integrity.
    
    Returns:
        valid_df: Cleaned and validated DataFrame ready for database insertion.
        invalid_df: DataFrame of rejected rows with failure reasons.
        summary: Diagnostic summary dictionary.
    """
    if df.empty:
        return df, pd.DataFrame(), {"status": "error", "message": "Telemetry DataFrame is empty."}

    summary = {
        "total_records": len(df),
        "valid_records": 0,
        "invalid_records": 0,
        "missing_columns": [],
        "missing_values_handled": 0,
        "duplicates_removed": 0,
        "out_of_bounds_count": 0,
        "unrecognized_assets": [],
        "issues": []
    }

    # 1. Schema Check
    missing_cols = [c for c in REQUIRED_TELEMETRY_FIELDS if c not in df.columns]
    if missing_cols:
        summary["missing_columns"] = missing_cols
        summary["issues"].append(f"Missing required columns: {', '.join(missing_cols)}")
        return pd.DataFrame(), df, summary

    clean_df = df.copy()

    # 2. Timestamp Validation
    clean_df["timestamp_parsed"] = pd.to_datetime(clean_df["timestamp"], errors="coerce")
    invalid_ts_mask = clean_df["timestamp_parsed"].isna()
    if invalid_ts_mask.any():
        summary["issues"].append(f"Found {invalid_ts_mask.sum()} invalid timestamp formats.")

    # 3. Numeric Conversions
    numeric_cols = [c for c in REQUIRED_TELEMETRY_FIELDS if c not in ["timestamp", "asset_id"]]
    for col in numeric_cols:
        clean_df[col] = pd.to_numeric(clean_df[col], errors="coerce")

    # 4. Missing Values
    null_mask = clean_df[REQUIRED_TELEMETRY_FIELDS].isna().any(axis=1) | invalid_ts_mask
    summary["missing_values_handled"] = int(null_mask.sum())

    # 5. Out-of-bounds Check
    bounds_mask = pd.Series(False, index=clean_df.index)
    for col, (low, high) in SENSOR_BOUNDS.items():
        oob = (clean_df[col] < low) | (clean_df[col] > high)
        if oob.any():
            summary["out_of_bounds_count"] += int(oob.sum())
            bounds_mask = bounds_mask | oob

    # 6. Registered Asset Verification
    unregistered_mask = pd.Series(False, index=clean_df.index)
    if check_registered_assets:
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT asset_id FROM assets;")
            valid_asset_ids = set(r[0] for r in cursor.fetchall())
            conn.close()

            clean_df["asset_id"] = clean_df["asset_id"].astype(str).str.strip()
            unregistered_mask = ~clean_df["asset_id"].isin(valid_asset_ids)
            if unregistered_mask.any():
                unrec = sorted(clean_df.loc[unregistered_mask, "asset_id"].unique().tolist())
                summary["unrecognized_assets"] = unrec
                summary["issues"].append(f"Unrecognized asset IDs not found in inventory: {', '.join(unrec)}")
        except Exception as e:
            summary["issues"].append(f"Database asset verification skipped: {e}")

    # Combine all validity criteria
    rejection_mask = null_mask | bounds_mask | unregistered_mask
    valid_df = clean_df[~rejection_mask].copy()
    invalid_df = clean_df[rejection_mask].copy()

    # 7. Duplicate Detection on valid records (timestamp + asset_id)
    dup_mask = valid_df.duplicated(subset=["asset_id", "timestamp"], keep="last")
    summary["duplicates_removed"] = int(dup_mask.sum())
    valid_df = valid_df[~dup_mask].copy()

    # Format timestamps cleanly
    valid_df["timestamp"] = valid_df["timestamp_parsed"].dt.strftime("%Y-%m-%d %H:%M:%S")
    valid_df = valid_df.drop(columns=["timestamp_parsed"])

    summary["valid_records"] = len(valid_df)
    summary["invalid_records"] = len(df) - len(valid_df)
    summary["status"] = "success" if len(valid_df) > 0 else "warning"

    return valid_df, invalid_df, summary
