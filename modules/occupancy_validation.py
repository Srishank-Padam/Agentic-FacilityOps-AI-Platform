"""
Occupancy & Security Data Validation Module.
Provides schema validation, timestamp verification, numerical boundary checks,
duplicate detection, credential pseudonymity verification, and diagnostic reporting
for occupancy sensor streams and physical access control telemetry feeds.
"""

from typing import Tuple, Dict, Any, List
import re
import pandas as pd
import numpy as np

REQUIRED_OCCUPANCY_FIELDS = [
    "timestamp",
    "building",
    "floor",
    "zone",
    "occupancy_count",
    "capacity",
    "occupancy_source"
]

REQUIRED_ACCESS_EVENT_FIELDS = [
    "event_id",
    "timestamp",
    "building",
    "floor",
    "zone",
    "credential_ref",
    "access_point",
    "direction",
    "access_result",
    "door_state",
    "event_source"
]

ALLOWED_BUILDINGS = [
    "Infosys Tower A",
    "Infosys Tower B",
    "Infosys Tower C"
]

ALLOWED_DIRECTIONS = ["Entry", "Exit"]
ALLOWED_ACCESS_RESULTS = ["Granted", "Denied"]
ALLOWED_DOOR_STATES = ["Normal", "Forced Open", "Door Held Open"]

# Regex pattern enforcing pseudonymous credentials (USER-1001, CONT-8001, SEC-001, VIS-9001, etc.)
# Disallows email addresses, phone numbers, SSNs, or plain personal names
CREDENTIAL_PATTERN = re.compile(r"^[A-Z0-9_\-]+$", re.IGNORECASE)


def validate_occupancy_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Validate occupancy sensor data against schema, capacity rules, and engineering limits.
    
    Returns:
        valid_df: Cleaned and validated DataFrame ready for SQLite insertion.
        invalid_df: DataFrame containing rejected rows with reason for rejection.
        summary: Diagnostic summary dictionary.
    """
    if df is None or df.empty:
        return pd.DataFrame(), pd.DataFrame(), {
            "status": "error",
            "message": "Occupancy dataset is empty.",
            "total_records": 0,
            "valid_records": 0,
            "invalid_records": 0,
            "issues": ["No records provided."]
        }

    summary = {
        "status": "success",
        "total_records": len(df),
        "valid_records": 0,
        "invalid_records": 0,
        "missing_columns": [],
        "duplicates_removed": 0,
        "capacity_breaches": 0,
        "invalid_timestamps": 0,
        "unrecognized_buildings": 0,
        "issues": []
    }

    # 1. Schema check
    missing_cols = [c for c in REQUIRED_OCCUPANCY_FIELDS if c not in df.columns]
    if missing_cols:
        summary["status"] = "error"
        summary["missing_columns"] = missing_cols
        summary["issues"].append(f"Missing required columns: {', '.join(missing_cols)}")
        return pd.DataFrame(), df, summary

    clean_df = df.copy()

    # 2. Timestamp check
    clean_df["timestamp_parsed"] = pd.to_datetime(clean_df["timestamp"], errors="coerce")
    invalid_ts = clean_df["timestamp_parsed"].isna()
    if invalid_ts.any():
        summary["invalid_timestamps"] = int(invalid_ts.sum())
        summary["issues"].append(f"Found {invalid_ts.sum()} invalid or unparseable timestamps.")

    # 3. Numeric conversions & non-negativity
    clean_df["occupancy_count"] = pd.to_numeric(clean_df["occupancy_count"], errors="coerce")
    clean_df["capacity"] = pd.to_numeric(clean_df["capacity"], errors="coerce")

    # 4. Building checks
    building_mask = clean_df["building"].isin(ALLOWED_BUILDINGS)
    if not building_mask.all():
        bad_count = int((~building_mask).sum())
        summary["unrecognized_buildings"] = bad_count
        summary["issues"].append(f"Found {bad_count} records with unlisted campus buildings.")

    # 5. Validity filter
    valid_mask = (
        (~invalid_ts) &
        (building_mask) &
        clean_df["occupancy_count"].notna() &
        (clean_df["occupancy_count"] >= 0) &
        clean_df["capacity"].notna() &
        (clean_df["capacity"] > 0)
    )

    invalid_df = clean_df[~valid_mask].copy()
    valid_df = clean_df[valid_mask].copy()

    # 6. Duplicate detection on (timestamp, building, floor, zone)
    initial_valid = len(valid_df)
    valid_df = valid_df.drop_duplicates(subset=["timestamp", "building", "floor", "zone"], keep="last")
    dups_removed = initial_valid - len(valid_df)
    summary["duplicates_removed"] = dups_removed
    if dups_removed > 0:
        summary["issues"].append(f"Deduplicated {dups_removed} overlapping zone readings.")

    # 7. Check for capacity breaches (records where occupancy > capacity)
    overcap = valid_df["occupancy_count"] > valid_df["capacity"]
    summary["capacity_breaches"] = int(overcap.sum())
    if summary["capacity_breaches"] > 0:
        summary["issues"].append(f"Detected {summary['capacity_breaches']} occupancy readings exceeding maximum rated capacity.")

    # Standardize data types
    valid_df["occupancy_count"] = valid_df["occupancy_count"].astype(int)
    valid_df["capacity"] = valid_df["capacity"].astype(int)
    valid_df["timestamp"] = valid_df["timestamp_parsed"].dt.strftime("%Y-%m-%d %H:%M:%S")
    valid_df = valid_df.drop(columns=["timestamp_parsed"])

    summary["valid_records"] = len(valid_df)
    summary["invalid_records"] = len(invalid_df)

    return valid_df, invalid_df, summary


def validate_access_events_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Validate physical access control event logs.
    Enforces pseudonymous credential references (privacy preservation) and valid event states.
    
    Returns:
        valid_df: Cleaned and validated DataFrame ready for SQLite insertion.
        invalid_df: DataFrame containing rejected rows with reason for rejection.
        summary: Diagnostic summary dictionary.
    """
    if df is None or df.empty:
        return pd.DataFrame(), pd.DataFrame(), {
            "status": "error",
            "message": "Access event dataset is empty.",
            "total_records": 0,
            "valid_records": 0,
            "invalid_records": 0,
            "issues": ["No access events provided."]
        }

    summary = {
        "status": "success",
        "total_records": len(df),
        "valid_records": 0,
        "invalid_records": 0,
        "missing_columns": [],
        "duplicates_removed": 0,
        "privacy_violations": 0,
        "invalid_directions": 0,
        "invalid_results": 0,
        "invalid_door_states": 0,
        "issues": []
    }

    # 1. Schema Check
    missing_cols = [c for c in REQUIRED_ACCESS_EVENT_FIELDS if c not in df.columns]
    if missing_cols:
        summary["status"] = "error"
        summary["missing_columns"] = missing_cols
        summary["issues"].append(f"Missing required access event columns: {', '.join(missing_cols)}")
        return pd.DataFrame(), df, summary

    clean_df = df.copy()

    # 2. Timestamp check
    clean_df["timestamp_parsed"] = pd.to_datetime(clean_df["timestamp"], errors="coerce")
    invalid_ts = clean_df["timestamp_parsed"].isna()
    if invalid_ts.any():
        summary["issues"].append(f"Found {invalid_ts.sum()} invalid timestamps in access logs.")

    # 3. Privacy & Pseudonymity Check on credential_ref
    def is_pseudonymous(cred: Any) -> bool:
        if not isinstance(cred, str) or not cred.strip():
            return False
        # Disallow emails or spaces
        if "@" in cred or " " in cred or "+" in cred:
            return False
        return bool(CREDENTIAL_PATTERN.match(cred.strip()))

    privacy_mask = clean_df["credential_ref"].astype(str).apply(is_pseudonymous)
    if not privacy_mask.all():
        bad_creds = int((~privacy_mask).sum())
        summary["privacy_violations"] = bad_creds
        summary["issues"].append(f"Rejected {bad_creds} access records failing pseudonymous credential policy (contains PII/format violations).")

    # 4. Direction, Access Result, Door State checks
    dir_mask = clean_df["direction"].isin(ALLOWED_DIRECTIONS)
    res_mask = clean_df["access_result"].isin(ALLOWED_ACCESS_RESULTS)
    door_mask = clean_df["door_state"].isin(ALLOWED_DOOR_STATES)

    if not dir_mask.all():
        summary["invalid_directions"] = int((~dir_mask).sum())
    if not res_mask.all():
        summary["invalid_results"] = int((~res_mask).sum())
    if not door_mask.all():
        summary["invalid_door_states"] = int((~door_mask).sum())

    # 5. Composite valid mask
    valid_mask = (
        (~invalid_ts) &
        privacy_mask &
        dir_mask &
        res_mask &
        door_mask &
        clean_df["event_id"].notna() &
        (clean_df["event_id"].astype(str).str.strip() != "")
    )

    invalid_df = clean_df[~valid_mask].copy()
    valid_df = clean_df[valid_mask].copy()

    # 6. Duplicate detection on event_id
    initial_valid = len(valid_df)
    valid_df = valid_df.drop_duplicates(subset=["event_id"], keep="last")
    dups_removed = initial_valid - len(valid_df)
    summary["duplicates_removed"] = dups_removed
    if dups_removed > 0:
        summary["issues"].append(f"Removed {dups_removed} duplicate access event records.")

    valid_df["timestamp"] = valid_df["timestamp_parsed"].dt.strftime("%Y-%m-%d %H:%M:%S")
    valid_df = valid_df.drop(columns=["timestamp_parsed"])

    summary["valid_records"] = len(valid_df)
    summary["invalid_records"] = len(invalid_df)

    return valid_df, invalid_df, summary
