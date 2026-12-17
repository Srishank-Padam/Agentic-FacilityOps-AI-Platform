"""
Access Monitoring & Physical Security Rules Engine Module.
Analyzes door contact telemetry and card badge events to detect:
  1. Repeated denied access attempts (>=3 failures in 15 min)
  2. After-hours access attempts to sensitive areas
  3. Restricted-zone access attempts (Server Room, Substation)
  4. Forced-open door alarms
  5. Door held open alarms (>60s)
  6. Occupancy capacity breaches
  7. Unusual / impossible travel access patterns
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from database.database import get_connection

RESTRICTED_ZONES = [
    "Tier-3 Server Room (Restricted)",
    "Power Substation & Electrical Switchgear (Restricted)"
]

RESTRICTED_ACCESS_POINTS = [
    "Tower B Tier-3 Server Room Door",
    "Tower C Power Substation Door"
]


def evaluate_security_rules(events_df: pd.DataFrame, occupancy_df: Optional[pd.DataFrame] = None) -> List[Dict[str, Any]]:
    """
    Evaluate physical access telemetry and door states against the 7 security rules.
    Returns detected security incidents ready for triage or alert generation.
    """
    if events_df is None or events_df.empty:
        return []

    incidents = []
    df = events_df.copy()
    df["dt"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("dt", ascending=True)

    # -------------------------------------------------------------
    # RULE 1: Repeated Denied Access (>=3 denials within 15 min)
    # -------------------------------------------------------------
    denied_df = df[df["access_result"] == "Denied"].copy()
    if not denied_df.empty:
        # Group by credential_ref and door
        for (cred, ap), group in denied_df.groupby(["credential_ref", "access_point"]):
            if len(group) >= 3:
                # Check 15-minute sliding window
                group = group.sort_values("dt")
                times = group["dt"].tolist()
                for i in range(len(times) - 2):
                    if (times[i + 2] - times[i]).total_seconds() <= 900:  # 15 minutes
                        row = group.iloc[i + 2]
                        incidents.append({
                            "rule_name": "Repeated Denied Access",
                            "severity": "High",
                            "event_id": row["event_id"],
                            "timestamp": row["timestamp"],
                            "building": row["building"],
                            "floor": row["floor"],
                            "zone": row["zone"],
                            "credential_ref": cred,
                            "access_point": ap,
                            "description": f"Credential {cred} recorded {len(group)} access denials at {ap} within a 15-minute window.",
                            "recommended_action": f"Verify credential permissions for {cred}. Review access log audit trail and contact user sponsor.",
                            "evidence": f"{len(group)} failed badge swipes recorded between {times[0].strftime('%H:%M:%S')} and {times[-1].strftime('%H:%M:%S')}."
                        })
                        break

    # -------------------------------------------------------------
    # RULE 2: After-Hours Access Attempts (20:00 - 06:00 or weekends in sensitive zones)
    # -------------------------------------------------------------
    for _, row in df.iterrows():
        hour = row["dt"].hour
        is_weekend = row["dt"].weekday() >= 5
        is_after_hours = (hour >= 20 or hour < 6) or is_weekend

        # Sensitive zones: executive suites, restricted zones, IT corridors
        is_sensitive = (
            any(rz in row["zone"] for rz in RESTRICTED_ZONES) or
            "Executive Meeting Suite" in row["zone"]
        )

        if is_after_hours and is_sensitive:
            incidents.append({
                "rule_name": "After-Hours Access",
                "severity": "High" if any(rz in row["zone"] for rz in RESTRICTED_ZONES) else "Medium",
                "event_id": row["event_id"],
                "timestamp": row["timestamp"],
                "building": row["building"],
                "floor": row["floor"],
                "zone": row["zone"],
                "credential_ref": row["credential_ref"],
                "access_point": row["access_point"],
                "description": f"After-hours access attempt ({row['dt'].strftime('%A %H:%M')}) in sensitive area {row['zone']}.",
                "recommended_action": f"Check after-hours work authorization permit for {row['credential_ref']}. Review CCTV coverage at {row['access_point']}.",
                "evidence": f"Timestamp {row['timestamp']} is outside standard working hours (20:00–06:00 / weekend)."
            })

    # -------------------------------------------------------------
    # RULE 3: Restricted-Zone Access Attempts (Server Room, Substation)
    # -------------------------------------------------------------
    for _, row in df.iterrows():
        if (
            row["zone"] in RESTRICTED_ZONES or
            row["access_point"] in RESTRICTED_ACCESS_POINTS
        ):
            # Check if badge was denied or if visitor/contractor badge attempted entry
            is_visitor = str(row["credential_ref"]).startswith("VIS-")
            if row["access_result"] == "Denied" or is_visitor:
                incidents.append({
                    "rule_name": "Restricted Zone Attempt",
                    "severity": "High",
                    "event_id": row["event_id"],
                    "timestamp": row["timestamp"],
                    "building": row["building"],
                    "floor": row["floor"],
                    "zone": row["zone"],
                    "credential_ref": row["credential_ref"],
                    "access_point": row["access_point"],
                    "description": f"Restricted zone security challenge: {row['credential_ref']} attempted entry at {row['access_point']} (Result: {row['access_result']}).",
                    "recommended_action": f"Escort individual from {row['zone']}. Audit visitor badge authorization rules at reception.",
                    "evidence": f"Access Point '{row['access_point']}' is classified as High-Security Tier-3 infrastructure."
                })

    # -------------------------------------------------------------
    # RULE 4: Forced-Open Door Alarms
    # -------------------------------------------------------------
    forced_df = df[df["door_state"] == "Forced Open"]
    for _, row in forced_df.iterrows():
        incidents.append({
            "rule_name": "Forced Open Door",
            "severity": "Critical",
            "event_id": row["event_id"],
            "timestamp": row["timestamp"],
            "building": row["building"],
            "floor": row["floor"],
            "zone": row["zone"],
            "credential_ref": row["credential_ref"],
            "access_point": row["access_point"],
            "description": f"Door contact sensor breached without valid card read at {row['access_point']}.",
            "recommended_action": f"Dispatch immediate security patrol to {row['building']} {row['floor']}. Lock down perimeter exit if necessary.",
            "evidence": f"Door sensor state signaled 'Forced Open' at {row['timestamp']}."
        })

    # -------------------------------------------------------------
    # RULE 5: Door Held Open Alarms (>60 seconds)
    # -------------------------------------------------------------
    held_df = df[df["door_state"] == "Door Held Open"]
    for _, row in held_df.iterrows():
        incidents.append({
            "rule_name": "Door Held Open",
            "severity": "Medium",
            "event_id": row["event_id"],
            "timestamp": row["timestamp"],
            "building": row["building"],
            "floor": row["floor"],
            "zone": row["zone"],
            "credential_ref": row["credential_ref"],
            "access_point": row["access_point"],
            "description": f"Door sensor indicates {row['access_point']} has been propped open beyond permitted duration threshold.",
            "recommended_action": f"Direct nearby security or facilities personnel to clear door obstruction at {row['access_point']}.",
            "evidence": f"Door contact timer alarm registered 'Door Held Open' at {row['timestamp']}."
        })

    # -------------------------------------------------------------
    # RULE 6: Capacity Breaches (from Occupancy Data)
    # -------------------------------------------------------------
    if occupancy_df is not None and not occupancy_df.empty:
        overcap = occupancy_df[occupancy_df["occupancy_count"] > occupancy_df["capacity"]].copy()
        for _, row in overcap.head(10).iterrows():
            incidents.append({
                "rule_name": "Capacity Breach",
                "severity": "High",
                "event_id": f"OCC-BREACH-{row.get('id', '0')}",
                "timestamp": row["timestamp"],
                "building": row["building"],
                "floor": row["floor"],
                "zone": row["zone"],
                "credential_ref": "ZONE_HEADCOUNT",
                "access_point": f"{row['zone']} Entryway",
                "description": f"Safety capacity breach: {row['occupancy_count']} occupants detected in {row['zone']} (Rated capacity: {row['capacity']}).",
                "recommended_action": f"Deploy marshals to manage access turnstiles and restrict entry until headcount recedes below safety limits.",
                "evidence": f"Occupancy exceeded rated capacity by {row['occupancy_count'] - row['capacity']} persons ({round(row['occupancy_count'] / row['capacity'] * 100, 1)}%)."
            })

    # -------------------------------------------------------------
    # RULE 7: Unusual Access Patterns (Impossible travel between buildings within <5 min)
    # -------------------------------------------------------------
    for cred, group in df.groupby("credential_ref"):
        if cred not in ["UNAUTHORIZED_ALARM", "ZONE_HEADCOUNT"] and len(group) >= 2:
            group = group.sort_values("dt")
            for i in range(len(group) - 1):
                r1 = group.iloc[i]
                r2 = group.iloc[i + 1]
                delta_mins = (r2["dt"] - r1["dt"]).total_seconds() / 60.0
                if r1["building"] != r2["building"] and 0 < delta_mins < 5.0:
                    incidents.append({
                        "rule_name": "Unusual Access Pattern",
                        "severity": "Medium",
                        "event_id": r2["event_id"],
                        "timestamp": r2["timestamp"],
                        "building": r2["building"],
                        "floor": r2["floor"],
                        "zone": r2["zone"],
                        "credential_ref": cred,
                        "access_point": r2["access_point"],
                        "description": f"Impossible travel velocity: Credential {cred} presented at {r1['building']} and then {r2['building']} within {delta_mins:.1f} minutes.",
                        "recommended_action": f"Investigate potential credential cloning or pass-back sharing for {cred}.",
                        "evidence": f"Swiped at {r1['access_point']} ({r1['timestamp']}) and {r2['access_point']} ({r2['timestamp']}) within {delta_mins:.1f} min."
                    })

    return incidents


def get_access_point_activity_summary(events_df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize throughput, denial rates, and alarm occurrences by access point.
    """
    if events_df.empty:
        return pd.DataFrame()

    summary = events_df.groupby(["building", "access_point"]).agg(
        total_swipes=("event_id", "count"),
        granted=("access_result", lambda s: (s == "Granted").sum()),
        denied=("access_result", lambda s: (s == "Denied").sum()),
        forced_alarms=("door_state", lambda s: (s == "Forced Open").sum()),
        held_alarms=("door_state", lambda s: (s == "Door Held Open").sum())
    ).reset_index()

    summary["denial_rate_pct"] = (summary["denied"] / summary["total_swipes"] * 100.0).round(1)
    return summary.sort_values("total_swipes", ascending=False)
