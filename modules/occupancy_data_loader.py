"""
Occupancy & Security Data Loader, Generator & Ingestion Module.
Generates realistic 14-day simulated occupancy telemetry and physical access control events
for Infosys Towers A, B, and C with deliberate capacity breaches and security patterns.
Provides SQLite persistence and CSV file ingestion.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import pandas as pd
import numpy as np

from database.database import get_connection
from modules.occupancy_validation import (
    validate_occupancy_dataframe,
    validate_access_events_dataframe,
    REQUIRED_OCCUPANCY_FIELDS,
    REQUIRED_ACCESS_EVENT_FIELDS
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OCCUPANCY_CSV_PATH = DATA_DIR / "sample_occupancy_data.csv"
ACCESS_EVENTS_CSV_PATH = DATA_DIR / "sample_access_events.csv"

# Zone definitions across campus buildings
CAMPUS_ZONES = [
    # Tower A
    {"building": "Infosys Tower A", "floor": "Basement", "zone": "Basement Parking Level P1", "capacity": 180, "type": "parking"},
    {"building": "Infosys Tower A", "floor": "Ground Floor", "zone": "Main Welcome Lobby", "capacity": 60, "type": "lobby"},
    {"building": "Infosys Tower A", "floor": "Floor 1", "zone": "Office Area A (Workstations)", "capacity": 150, "type": "office"},
    {"building": "Infosys Tower A", "floor": "Floor 2", "zone": "Office Area B (Collaborative)", "capacity": 120, "type": "office"},
    {"building": "Infosys Tower A", "floor": "Floor 3", "zone": "Executive Meeting Suite", "capacity": 35, "type": "meeting"},
    {"building": "Infosys Tower A", "floor": "Floor 4", "zone": "Office Area A (Workstations)", "capacity": 160, "type": "office"},

    # Tower B
    {"building": "Infosys Tower B", "floor": "Basement", "zone": "Basement Parking Level P2", "capacity": 160, "type": "parking"},
    {"building": "Infosys Tower B", "floor": "Ground Floor", "zone": "Main Welcome Lobby", "capacity": 60, "type": "lobby"},
    {"building": "Infosys Tower B", "floor": "Floor 1", "zone": "Conference Hall Alpha", "capacity": 80, "type": "meeting"},
    {"building": "Infosys Tower B", "floor": "Floor 2", "zone": "Office Area A (Workstations)", "capacity": 150, "type": "office"},
    {"building": "Infosys Tower B", "floor": "Floor 3", "zone": "Tier-3 Server Room (Restricted)", "capacity": 10, "type": "restricted_server"},
    {"building": "Infosys Tower B", "floor": "Floor 4", "zone": "Office Area B (Collaborative)", "capacity": 130, "type": "office"},

    # Tower C
    {"building": "Infosys Tower C", "floor": "Basement", "zone": "Basement Parking Level P1", "capacity": 180, "type": "parking"},
    {"building": "Infosys Tower C", "floor": "Ground Floor", "zone": "Central Cafeteria", "capacity": 250, "type": "cafeteria"},
    {"building": "Infosys Tower C", "floor": "Floor 1", "zone": "Office Area B (Collaborative)", "capacity": 140, "type": "office"},
    {"building": "Infosys Tower C", "floor": "Floor 2", "zone": "Executive Meeting Suite", "capacity": 35, "type": "meeting"},
    {"building": "Infosys Tower C", "floor": "Floor 3", "zone": "Office Area A (Workstations)", "capacity": 150, "type": "office"},
    {"building": "Infosys Tower C", "floor": "Floor 4", "zone": "Power Substation & Electrical Switchgear (Restricted)", "capacity": 8, "type": "restricted_substation"},
]


def generate_campus_occupancy_data(days: int = 14, interval_hours: int = 1, seed: int = 42) -> pd.DataFrame:
    """
    Generate realistic 14-day hourly simulated occupancy telemetry.
    Adheres to diurnal workplace curves, cafeteria meal peaks, server room baselines,
    and includes realistic capacity warnings & breaches for demonstration.
    """
    np.random.seed(seed)
    end_time = datetime.now().replace(minute=0, second=0, microsecond=0)
    start_time = end_time - timedelta(days=days)
    timestamps = pd.date_range(start=start_time, end=end_time, freq=f"{interval_hours}h")

    rows = []

    for ts in timestamps:
        hour = ts.hour
        is_weekend = ts.weekday() >= 5
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S")

        for z in CAMPUS_ZONES:
            bldg = z["building"]
            flr = z["floor"]
            zone_name = z["zone"]
            cap = z["capacity"]
            ztype = z["type"]

            # Calculate occupancy based on zone type and time of day
            if ztype == "office":
                if is_weekend:
                    # Minimal weekend skeleton staff (2-6% capacity)
                    occ_pct = np.random.uniform(0.01, 0.08)
                else:
                    if 8 <= hour <= 18:
                        # Work hours: bell curve peaking at 11 AM and 3 PM
                        base_curve = np.sin((hour - 8) / 10.0 * np.pi)
                        occ_pct = 0.55 + 0.32 * base_curve + np.random.normal(0, 0.04)
                    elif 19 <= hour <= 22 or 6 <= hour <= 7:
                        # Evening overtime / early birds
                        occ_pct = np.random.uniform(0.08, 0.22)
                    else:
                        # Night hours
                        occ_pct = np.random.uniform(0.01, 0.04)

            elif ztype == "cafeteria":
                if is_weekend:
                    occ_pct = np.random.uniform(0.02, 0.06)
                else:
                    if 12 <= hour <= 14:
                        # Lunch rush: high occupancy, reaching 85-95%
                        occ_pct = 0.82 + np.random.uniform(0.05, 0.14)
                        # Inject deliberate historical capacity breach on a specific weekday at 13:00
                        if ts.day % 4 == 0 and hour == 13:
                            occ_pct = 1.05  # Overcapacity: ~262 people vs 250 cap
                    elif 8 <= hour <= 10:
                        # Breakfast / coffee
                        occ_pct = np.random.uniform(0.20, 0.40)
                    elif 16 <= hour <= 18:
                        # Evening snacks
                        occ_pct = np.random.uniform(0.15, 0.35)
                    else:
                        occ_pct = np.random.uniform(0.01, 0.05)

            elif ztype == "meeting":
                if is_weekend:
                    occ_pct = np.random.uniform(0.0, 0.05)
                else:
                    if 9 <= hour <= 17:
                        # Scheduled meetings
                        occ_pct = np.random.choice([0.1, 0.4, 0.75, 0.95], p=[0.2, 0.3, 0.35, 0.15])
                        occ_pct += np.random.normal(0, 0.05)
                        # Inject occasional overcrowding in Conference Hall Alpha
                        if zone_name == "Conference Hall Alpha" and ts.day % 6 == 0 and hour == 15:
                            occ_pct = 1.08  # Overcrowded all-hands
                    else:
                        occ_pct = 0.0

            elif ztype == "lobby":
                if is_weekend:
                    occ_pct = np.random.uniform(0.02, 0.08)
                else:
                    if 8 <= hour <= 10 or 17 <= hour <= 19:
                        # Entry / exit surges
                        occ_pct = np.random.uniform(0.40, 0.75)
                    elif 11 <= hour <= 16:
                        occ_pct = np.random.uniform(0.15, 0.30)
                    else:
                        occ_pct = np.random.uniform(0.02, 0.05)

            elif ztype == "parking":
                if is_weekend:
                    occ_pct = np.random.uniform(0.05, 0.15)
                else:
                    if 9 <= hour <= 17:
                        occ_pct = np.random.uniform(0.70, 0.92)
                    elif 7 <= hour <= 8 or 18 <= hour <= 20:
                        occ_pct = np.random.uniform(0.35, 0.65)
                    else:
                        occ_pct = np.random.uniform(0.08, 0.20)

            elif ztype == "restricted_server":
                # Server room: strictly 1 to 4 authorized IT engineers
                occ_pct = np.random.choice([1, 2, 3]) / cap
                # Late night usually 1 person or 0
                if hour >= 22 or hour <= 5:
                    occ_pct = np.random.choice([0, 1]) / cap

            elif ztype == "restricted_substation":
                # Power substation: typically 0-2 electrical technicians during rounds
                if 10 <= hour <= 12 or 15 <= hour <= 17:
                    occ_pct = np.random.choice([1, 2]) / cap
                else:
                    occ_pct = 0.0

            else:
                occ_pct = np.random.uniform(0.1, 0.4)

            # Clamp and round
            occ_pct = max(0.0, occ_pct)
            count = int(round(occ_pct * cap))

            rows.append({
                "timestamp": ts_str,
                "building": bldg,
                "floor": flr,
                "zone": zone_name,
                "occupancy_count": count,
                "capacity": cap,
                "occupancy_source": "Simulated Sensor (IR/Camera Array)",
                "is_simulated": 1
            })

    df = pd.DataFrame(rows)
    return df


def generate_campus_access_events(days: int = 7, seed: int = 42) -> pd.DataFrame:
    """
    Generate realistic physical access control event logs.
    Includes pseudonymous credential IDs (USER-XXXX, CONT-XXXX, SEC-XXXX, VIS-XXXX),
    entry/exit flows, and deliberate security scenarios:
      1. Repeated denied attempts (USER-1042 at Tier-3 Server Room)
      2. After-hours access attempt (CONT-8024 at Executive Meeting Suite at 02:45 AM)
      3. Restricted zone attempt (VIS-5012 at Power Substation)
      4. Forced open door (Tower A Ground Floor Emergency Exit)
      5. Door held open > 90s (Tower A Basement Loading Bay & Substation Door)
      6. Capacity breach event
    """
    np.random.seed(seed)
    end_time = datetime.now()
    start_time = end_time - timedelta(days=days)

    credentials = [f"USER-{1000 + i}" for i in range(1, 40)] + \
                  [f"CONT-{8000 + i}" for i in range(1, 10)] + \
                  [f"SEC-{str(i).zfill(3)}" for i in range(1, 5)] + \
                  [f"VIS-{9000 + i}" for i in range(1, 8)]

    access_points = [
        {"bldg": "Infosys Tower A", "flr": "Ground Floor", "zone": "Main Welcome Lobby", "point": "Tower A Main Turnstile Bank 1"},
        {"bldg": "Infosys Tower A", "flr": "Ground Floor", "zone": "Main Welcome Lobby", "point": "Tower A Main Turnstile Bank 2"},
        {"bldg": "Infosys Tower A", "flr": "Ground Floor", "zone": "Main Welcome Lobby", "point": "Tower A Emergency Exit E-2"},
        {"bldg": "Infosys Tower A", "flr": "Floor 1", "zone": "Office Area A (Workstations)", "point": "Tower A Floor 1 Access Door"},
        {"bldg": "Infosys Tower A", "flr": "Floor 2", "zone": "Office Area B (Collaborative)", "point": "Tower A Floor 2 Access Door"},
        {"bldg": "Infosys Tower A", "flr": "Basement", "zone": "Basement Parking Level P1", "point": "Tower A Basement Loading Bay & Substation Door"},
        {"bldg": "Infosys Tower B", "flr": "Ground Floor", "zone": "Main Welcome Lobby", "point": "Tower B Main Turnstile Bank 1"},
        {"bldg": "Infosys Tower B", "flr": "Floor 1", "zone": "Conference Hall Alpha", "point": "Tower B Conference Alpha Entrance"},
        {"bldg": "Infosys Tower B", "flr": "Floor 3", "zone": "Tier-3 Server Room (Restricted)", "point": "Tower B Tier-3 Server Room Door"},
        {"bldg": "Infosys Tower C", "flr": "Ground Floor", "zone": "Central Cafeteria", "point": "Tower C Cafeteria North Gate"},
        {"bldg": "Infosys Tower C", "flr": "Ground Floor", "zone": "Central Cafeteria", "point": "Tower C Cafeteria South Gate"},
        {"bldg": "Infosys Tower C", "flr": "Floor 4", "zone": "Power Substation & Electrical Switchgear (Restricted)", "point": "Tower C Power Substation Door"},
        {"bldg": "Infosys Tower C", "flr": "Floor 2", "zone": "Executive Meeting Suite", "point": "Tower C Exec Suite Door"}
    ]

    events = []
    current_id = 1000

    # 1. Generate 350+ nominal normal access events
    for _ in range(380):
        random_minutes = np.random.randint(0, int((end_time - start_time).total_seconds() / 60))
        ev_time = start_time + timedelta(minutes=random_minutes)
        hour = ev_time.hour
        
        ap = np.random.choice(access_points)
        cred = np.random.choice(credentials)
        direction = "Entry" if (8 <= hour <= 12 or np.random.random() > 0.45) else "Exit"
        
        # Most events are normal granted
        result = "Granted"
        door_state = "Normal"
        
        # Occasional normal badge rejection (expired visitor or unassigned badge)
        if np.random.random() < 0.04:
            result = "Denied"
            
        current_id += 1
        events.append({
            "event_id": f"EVT-{current_id}",
            "timestamp": ev_time.strftime("%Y-%m-%d %H:%M:%S"),
            "building": ap["bldg"],
            "floor": ap["flr"],
            "zone": ap["zone"],
            "credential_ref": cred,
            "access_point": ap["point"],
            "direction": direction,
            "access_result": result,
            "door_state": door_state,
            "event_source": "Access Control System",
            "is_simulated": 1
        })

    # 2. Inject Scenario 1: Repeated Denied Access by USER-1042 at Tower B Tier-3 Server Room
    scenario1_time = end_time - timedelta(hours=14, minutes=20)
    for i in range(4):
        current_id += 1
        events.append({
            "event_id": f"EVT-{current_id}",
            "timestamp": (scenario1_time + timedelta(minutes=i * 2 + 1)).strftime("%Y-%m-%d %H:%M:%S"),
            "building": "Infosys Tower B",
            "floor": "Floor 3",
            "zone": "Tier-3 Server Room (Restricted)",
            "credential_ref": "USER-1042",
            "access_point": "Tower B Tier-3 Server Room Door",
            "direction": "Entry",
            "access_result": "Denied",
            "door_state": "Normal",
            "event_source": "Access Control System",
            "is_simulated": 1
        })

    # 3. Inject Scenario 2: After-Hours Access Attempt by CONT-8024 at Tower C Executive Meeting Suite (02:45 AM)
    scenario2_time = (end_time - timedelta(days=1)).replace(hour=2, minute=45, second=10)
    current_id += 1
    events.append({
        "event_id": f"EVT-{current_id}",
        "timestamp": scenario2_time.strftime("%Y-%m-%d %H:%M:%S"),
        "building": "Infosys Tower C",
        "floor": "Floor 2",
        "zone": "Executive Meeting Suite",
        "credential_ref": "CONT-8024",
        "access_point": "Tower C Exec Suite Door",
        "direction": "Entry",
        "access_result": "Denied",
        "door_state": "Normal",
        "event_source": "Access Control System",
        "is_simulated": 1
    })

    # 4. Inject Scenario 3: Restricted Zone Attempt by Visitor VIS-9003 at Power Substation
    scenario3_time = end_time - timedelta(hours=6, minutes=15)
    current_id += 1
    events.append({
        "event_id": f"EVT-{current_id}",
        "timestamp": scenario3_time.strftime("%Y-%m-%d %H:%M:%S"),
        "building": "Infosys Tower C",
        "floor": "Floor 4",
        "zone": "Power Substation & Electrical Switchgear (Restricted)",
        "credential_ref": "VIS-9003",
        "access_point": "Tower C Power Substation Door",
        "direction": "Entry",
        "access_result": "Denied",
        "door_state": "Normal",
        "event_source": "Access Control System",
        "is_simulated": 1
    })

    # 5. Inject Scenario 4: Forced Open Door at Emergency Exit E-2
    scenario4_time = end_time - timedelta(hours=3, minutes=40)
    current_id += 1
    events.append({
        "event_id": f"EVT-{current_id}",
        "timestamp": scenario4_time.strftime("%Y-%m-%d %H:%M:%S"),
        "building": "Infosys Tower A",
        "floor": "Ground Floor",
        "zone": "Main Welcome Lobby",
        "credential_ref": "UNAUTHORIZED_ALARM",
        "access_point": "Tower A Emergency Exit E-2",
        "direction": "Exit",
        "access_result": "Denied",
        "door_state": "Forced Open",
        "event_source": "Door Sensor / Contact Alarm",
        "is_simulated": 1
    })

    # 6. Inject Scenario 5: Door Held Open at Loading Bay
    scenario5_time = end_time - timedelta(hours=22, minutes=10)
    current_id += 1
    events.append({
        "event_id": f"EVT-{current_id}",
        "timestamp": scenario5_time.strftime("%Y-%m-%d %H:%M:%S"),
        "building": "Infosys Tower A",
        "floor": "Basement",
        "zone": "Basement Parking Level P1",
        "credential_ref": "CONT-8002",
        "access_point": "Tower A Basement Loading Bay & Substation Door",
        "direction": "Entry",
        "access_result": "Granted",
        "door_state": "Door Held Open",
        "event_source": "Door Contact Timer (>90s)",
        "is_simulated": 1
    })

    df = pd.DataFrame(events)
    df = df.sort_values("timestamp", ascending=True).reset_index(drop=True)
    return df


def ensure_occupancy_and_security_seeded():
    """
    Ensure SQLite has baseline occupancy readings, access events,
    security alerts, and investigation records initialized.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Seed Occupancy if empty
    cursor.execute("SELECT COUNT(*) FROM occupancy_readings;")
    occ_count = cursor.fetchone()[0]
    if occ_count == 0:
        occ_df = generate_campus_occupancy_data(days=14, interval_hours=1)
        valid_occ, _, _ = validate_occupancy_dataframe(occ_df)
        valid_occ.to_sql("occupancy_readings", conn, if_exists="append", index=False)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        valid_occ.to_csv(OCCUPANCY_CSV_PATH, index=False)

    # 2. Seed Access Events if empty
    cursor.execute("SELECT COUNT(*) FROM access_events;")
    access_count = cursor.fetchone()[0]
    if access_count == 0:
        evt_df = generate_campus_access_events(days=7)
        valid_evts, _, _ = validate_access_events_dataframe(evt_df)
        valid_evts.to_sql("access_events", conn, if_exists="append", index=False)
        valid_evts.to_csv(ACCESS_EVENTS_CSV_PATH, index=False)

    # 3. Seed Default Security Alerts if empty
    cursor.execute("SELECT COUNT(*) FROM security_alerts;")
    alert_count = cursor.fetchone()[0]
    if alert_count == 0:
        seed_default_security_alerts(cursor)
        conn.commit()

    conn.close()


def seed_default_security_alerts(cursor):
    """Seed initial campus security alerts with full lifecycle status."""
    now = datetime.now()
    alerts = [
        (
            "ALT-SEC-2026-001",
            "EVT-1384",
            "Forced Open Door",
            "Critical",
            "Infosys Tower A",
            "Ground Floor",
            "Main Welcome Lobby",
            "UNAUTHORIZED_ALARM",
            (now - timedelta(hours=3, minutes=40)).strftime("%Y-%m-%d %H:%M:%S"),
            "Emergency Exit E-2 opened without badge authorization. Door sensor triggered alarm.",
            "Dispatch campus patrol unit to Ground Floor perimeter immediately. Verify CCTV camera CAM-A-04.",
            "Under Investigation",
            "Inspector V. Sharma (Lead SecOps)",
            None
        ),
        (
            "ALT-SEC-2026-002",
            "EVT-1381",
            "Repeated Denied Access",
            "High",
            "Infosys Tower B",
            "Floor 3",
            "Tier-3 Server Room (Restricted)",
            "USER-1042",
            (now - timedelta(hours=14, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
            "Credential USER-1042 triggered 4 consecutive access rejections in 10 minutes at Tier-3 Server Room Door.",
            "Contact department manager for USER-1042. Audit badge clearance permissions and review access logs.",
            "New",
            "Unassigned",
            None
        ),
        (
            "ALT-SEC-2026-003",
            "EVT-1383",
            "Restricted Zone Attempt",
            "High",
            "Infosys Tower C",
            "Floor 4",
            "Power Substation & Electrical Switchgear (Restricted)",
            "VIS-9003",
            (now - timedelta(hours=6, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
            "Visitor badge VIS-9003 attempted unauthorized entry to High-Voltage Power Substation door.",
            "Intercept visitor host at Reception Desk C. Escort visitor away from electrical distribution plant.",
            "Acknowledged",
            "Officer K. Raman",
            None
        ),
        (
            "ALT-SEC-2026-004",
            "EVT-1385",
            "Door Held Open",
            "Medium",
            "Infosys Tower A",
            "Basement",
            "Basement Parking Level P1",
            "CONT-8002",
            (now - timedelta(hours=22, minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
            "Loading Bay & Substation Door propped open beyond 90-second safety threshold.",
            "Inspect basement loading bay for door wedges or obstruction. Verify contractor unloading authorization.",
            "Resolved",
            "Officer S. Patel",
            (now - timedelta(hours=21, minutes=30)).strftime("%Y-%m-%d %H:%M:%S")
        ),
        (
            "ALT-SEC-2026-005",
            "EVT-1382",
            "After-Hours Access",
            "Medium",
            "Infosys Tower C",
            "Floor 2",
            "Executive Meeting Suite",
            "CONT-8024",
            (now - timedelta(days=1)).replace(hour=2, minute=45).strftime("%Y-%m-%d %H:%M:%S"),
            "Contractor credential CONT-8024 attempted access to Executive Suite at 02:45 AM during closed campus hours.",
            "Review contractor work permit validity. Check CCTV recording at Tower C Floor 2 corridor.",
            "New",
            "Unassigned",
            None
        )
    ]
    cursor.executemany("""
    INSERT INTO security_alerts (
        alert_id, event_id, alert_type, severity, building, floor, zone,
        credential_ref, timestamp, description, recommended_action,
        status, assigned_officer, resolved_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, alerts)

    # Seed initial investigation audit notes
    investigations = [
        (
            "ALT-SEC-2026-001",
            "Inspector V. Sharma (Lead SecOps)",
            (now - timedelta(hours=3, minutes=20)).strftime("%Y-%m-%d %H:%M:%S"),
            "Dispatched Patrol & CCTV Review",
            "Officer dispatched to Emergency Exit E-2. Door magnetic lock inspected; latch mechanism found loose. Facilities team alerted to tighten closure bracket. Camera CAM-A-04 shows exterior maintenance contractor leaning against emergency push bar."
        ),
        (
            "ALT-SEC-2026-004",
            "Officer S. Patel",
            (now - timedelta(hours=21, minutes=45)).strftime("%Y-%m-%d %H:%M:%S"),
            "Physical Inspection",
            "Arrived at Basement Loading Bay. HVAC air filter pallet delivery verified. Contractor CONT-8002 removed wooden door wedge and completed unloading. Door verified securely latched and alarm cleared."
        )
    ]
    cursor.executemany("""
    INSERT INTO security_investigations (
        alert_id, officer_name, timestamp, action_taken, notes
    ) VALUES (?, ?, ?, ?, ?);
    """, investigations)


def load_occupancy_from_db(
    building: Optional[str] = None,
    floor: Optional[str] = None,
    zone: Optional[str] = None,
    limit: Optional[int] = None
) -> pd.DataFrame:
    """Retrieve occupancy sensor records from SQLite with optional filters."""
    conn = get_connection()
    query = "SELECT * FROM occupancy_readings WHERE 1=1"
    params = []

    if building and building != "All Buildings":
        query += " AND building = ?"
        params.append(building)
    if floor and floor != "All Floors":
        query += " AND floor = ?"
        params.append(floor)
    if zone and zone != "All Zones":
        query += " AND zone = ?"
        params.append(zone)

    query += " ORDER BY timestamp DESC"
    if limit:
        query += f" LIMIT {int(limit)}"

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def load_access_events_from_db(
    building: Optional[str] = None,
    access_result: Optional[str] = None,
    door_state: Optional[str] = None,
    limit: int = 500
) -> pd.DataFrame:
    """Retrieve access control logs from SQLite with optional filters."""
    conn = get_connection()
    query = "SELECT * FROM access_events WHERE 1=1"
    params = []

    if building and building != "All Buildings":
        query += " AND building = ?"
        params.append(building)
    if access_result and access_result != "All Results":
        query += " AND access_result = ?"
        params.append(access_result)
    if door_state and door_state != "All States":
        query += " AND door_state = ?"
        params.append(door_state)

    query += f" ORDER BY timestamp DESC LIMIT {int(limit)}"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df
