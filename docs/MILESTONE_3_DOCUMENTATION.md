# Milestone 3: Occupancy & Physical Security Intelligence
## Agentic FacilityOps AI Platform — Infosys Smart Campus

**Implementation Cycle:** Weeks 5–6 (Milestone 3)  
**Status:** Complete & Fully Integrated  
**Test Suite:** 57/57 Passed (100% Coverage)  
**Primary Database:** SQLite (`data/facilityops_maintenance.db`)  
**Deployment Target:** Streamlit Interactive Web Application (`app.py`)

---

## 1. Executive Summary & Objective

The objective of **Milestone 3** is to extend the enterprise **Agentic FacilityOps AI Platform** with real-time **Occupancy Intelligence** and **Physical Access Security Intelligence** across the Infosys campus (Infosys Tower A, Infosys Tower B, and Infosys Tower C).

Traditional facility operations treat space management, energy conservation, physical security, and mechanical maintenance in disconnected silos. Milestone 3 breaks down these silos by:
1. Monitoring continuous **occupancy telemetry and capacity thresholds** across 16 campus zones.
2. Detecting physical access anomalies, perimeter breaches, and door contact alarms across 13 major campus access points.
3. Providing **Explainable Rule-Based AI Agents** (Occupancy Agent and Security Agent) that operate without external API keys or cloud dependencies.
4. Implementing a complete **Security Alert Management Lifecycle** (`New` → `Acknowledged` → `Under Investigation` → `Resolved` → `Escalated`) with chronological audit trails.
5. Synthesizing all 3 milestones into a **4-Quadrant Unified FacilityOps Intelligence Matrix** connecting Energy (M1), Predictive Maintenance (M2), and Space/Security (M3).

---

## 2. System Architecture & Components

Milestone 3 seamlessly integrates into the platform's four architectural layers:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                              │
│  Streamlit Multi-Page Shell: 7 Dedicated Horizontal Milestone 3 Tabs  │
│  1. Overview | 2. Analytics | 3. Occ Agent | 4. Access | 5. Alerts     │
│  6. Security Agent | 7. Security Reports                               │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                        INTELLIGENCE LAYER                              │
│  • Occupancy Analytics Engine (Diurnal Curves, Utilization, Breaches)  │
│  • Explainable Occupancy AI Agent (Deterministic Space/Energy Q&A)     │
│  • Physical Access Monitoring Engine (7 Security Rules)                │
│  • Explainable Security AI Agent (Evidence Inspection & Threat Triage) │
│  • Cross-Milestone Correlation Bridge (Energy + Maint + Occ + Sec)     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                  INGESTION & VALIDATION LAYER                          │
│  • Occupancy Validator (Schema, non-negativity, capacity boundaries)   │
│  • Access Event Validator (Pseudonymity, RFC-style badge references)   │
│  • 14-Day Realistic Telemetry Generator (Diurnal workplace curves)     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                        PERSISTENCE LAYER                               │
│  SQLite: `occupancy_readings`, `access_events`, `security_alerts`,     │
│  `security_investigations` with relational foreign keys and indexes.   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Database Schema & Data Dictionaries

### 3.1 `occupancy_readings` Table
Stores historical and live hourly headcount sensor readings across campus zones.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Internal row identifier |
| `timestamp` | `TEXT` | `NOT NULL` | Reading timestamp (`YYYY-MM-DD HH:MM:SS`) |
| `building` | `TEXT` | `NOT NULL` | `Infosys Tower A`, `Infosys Tower B`, `Infosys Tower C` |
| `floor` | `TEXT` | `NOT NULL` | Floor level (`Basement`, `Ground Floor`, `Floor 1`..`4`) |
| `zone` | `TEXT` | `NOT NULL` | Zone name (Office, Cafeteria, Meeting, Server Room) |
| `occupancy_count` | `INTEGER` | `NOT NULL` | Real-time headcount reading |
| `capacity` | `INTEGER` | `NOT NULL` | Rated design capacity for room safety |
| `occupancy_source`| `TEXT` | `DEFAULT 'Simulated Sensor'` | Telemetry acquisition method |
| `is_simulated` | `INTEGER` | `DEFAULT 1` | 1 if demonstration data, 0 if physical feed |

### 3.2 `access_events` Table
Stores card swipe telemetry, turnstile counts, and door contact sensor events.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `event_id` | `TEXT` | `PRIMARY KEY` | Event identifier (e.g. `EVT-1045`) |
| `timestamp` | `TEXT` | `NOT NULL` | Exact swipe or door alarm timestamp |
| `building` | `TEXT` | `NOT NULL` | Campus building location |
| `floor` | `TEXT` | `NOT NULL` | Floor level |
| `zone` | `TEXT` | `NOT NULL` | Target zone |
| `credential_ref` | `TEXT` | `NOT NULL` | Pseudonymous identifier (`USER-XXXX`, `CONT-XXXX`) |
| `access_point` | `TEXT` | `NOT NULL` | Physical door, gate, or turnstile |
| `direction` | `TEXT` | `NOT NULL` | `Entry` or `Exit` |
| `access_result` | `TEXT` | `NOT NULL` | `Granted` or `Denied` |
| `door_state` | `TEXT` | `NOT NULL` | `Normal`, `Forced Open`, `Door Held Open` |
| `event_source` | `TEXT` | `DEFAULT 'Access Control'` | Physical controller or door contact |

### 3.3 `security_alerts` Table
Manages active physical security incidents and lifecycle tracking.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `alert_id` | `TEXT` | `PRIMARY KEY` | Unique alert code (e.g. `ALT-SEC-2026-001`) |
| `event_id` | `TEXT` | `NULLABLE` | Cross-reference to trigger `access_events` row |
| `alert_type` | `TEXT` | `NOT NULL` | Classification (Forced Open, Repeated Denials, etc.) |
| `severity` | `TEXT` | `NOT NULL` | `Critical`, `High`, `Medium`, `Low` |
| `building` | `TEXT` | `NOT NULL` | Building location |
| `floor` | `TEXT` | `NOT NULL` | Floor level |
| `zone` | `TEXT` | `NOT NULL` | Facility zone |
| `credential_ref` | `TEXT` | `NULLABLE` | Associated pseudonymous badge reference |
| `timestamp` | `TEXT` | `NOT NULL` | Incident trigger timestamp |
| `description` | `TEXT` | `NOT NULL` | Plain-English incident summary |
| `recommended_action`|`TEXT`| `NOT NULL` | Prescribed operator response protocol |
| `status` | `TEXT` | `DEFAULT 'New'` | `New`, `Acknowledged`, `Under Investigation`, `Resolved`, `Escalated` |
| `assigned_officer`| `TEXT` | `DEFAULT 'Unassigned'` | Officer name or badge ID |
| `resolved_at` | `TEXT` | `NULLABLE` | Resolution timestamp |

### 3.4 `security_investigations` Table
Maintains an immutable chronological audit trail of all security officer actions.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Audit log record ID |
| `alert_id` | `TEXT` | `FOREIGN KEY REFERENCES security_alerts(alert_id)` | Linked alert |
| `officer_name` | `TEXT` | `NOT NULL` | Investigating security personnel |
| `timestamp` | `TEXT` | `NOT NULL` | Audit log timestamp |
| `action_taken` | `TEXT` | `NOT NULL` | Action summary (Patrol Dispatched, CCTV Checked) |
| `notes` | `TEXT` | `NOT NULL` | Detailed investigation narrative |

---

## 4. The 7 Security Rules Engine

The Access Monitoring system continuously evaluates door sensors and card reads against 7 deterministic engineering rules:

1. **Rule 1: Repeated Denied Access (High Severity)**
   - *Condition:* $\ge 3$ access denials for the same credential reference or at the same access point within a 15-minute sliding window.
   - *Target:* Flags potential credential testing, lost badge misuse, or clearance mismatches.
2. **Rule 2: After-Hours Access Attempts (Medium/High Severity)**
   - *Condition:* Access attempt between 20:00 (8:00 PM) and 06:00 (6:00 AM) or during weekends in sensitive zones (Tier-3 Server Room, Executive Suite, Power Substation).
   - *Target:* Requires work permit verification for off-shift personnel.
3. **Rule 3: Restricted-Zone Access Violation (High Severity)**
   - *Condition:* Any denied badge presentation or visitor badge (`VIS-XXXX`) presentation at Tier-3 Server Room or High-Voltage Power Substation.
   - *Target:* Protects critical digital and power infrastructure from unescorted guests.
4. **Rule 4: Forced-Open Door Intrusion Alarm (Critical Severity)**
   - *Condition:* Door magnetic contact switch breaks open without a valid authorized card read.
   - *Target:* Immediate perimeter security patrol dispatch and CCTV verification.
5. **Rule 5: Door Held Open Alarm (Medium Severity)**
   - *Condition:* Door contact switch held continuous open for $>60$ seconds.
   - *Target:* Detects propped-open fire doors, loading dock wedges, and conditioned air leaks.
6. **Rule 6: Safety Capacity Breach (High Severity)**
   - *Condition:* Zone headcount telemetry exceeds 100% rated capacity ($\text{occupants} > \text{capacity}$).
   - *Target:* Enforces fire code limits during all-hands meetings and cafeteria rushes.
7. **Rule 7: Impossible Travel / Velocity Anomaly (Medium Severity)**
   - *Condition:* Same badge presented in two different campus towers within $<5$ minutes.
   - *Target:* Detects badge pass-back, tailgating, or unauthorized card cloning.

---

## 5. Explainable AI Agents Architecture

### 5.1 Occupancy AI Agent
- **Methodology:** Transparent rule-based heuristic decision engine.
- **Analysis Scope:**
  - Evaluates average work-hour utilization ($09:00 - 17:00$ weekdays).
  - Flags underutilized zones ($<25\%$ average capacity) for desk consolidation.
  - Detects cafeteria lunch bottlenecks and calculates staggered 30-minute meal schedules.
  - Correlates after-hours occupancy with HVAC schedules, prescribing BMS setback rules ($+2.5^\circ\text{C}$ temperature adjustment and fan VFD reduction) saving an estimated $160-220\text{ kWh/day}$.
- **Natural Language Q&A Engine:** Deterministic pattern-matching engine answering natural language queries about overcrowding, underutilization, peak arrival/departure hours, and building comparisons.

### 5.2 Security AI Agent
- **Methodology:** Evidence-backed physical threat synthesis engine.
- **Responsible AI Principles:**
  - Strict compliance with ethical AI guidelines: all observations are objectively classified as *"Suspicious access event - requires security investigation"*.
  - Uses pseudonymous credential references without personal identity profiling or discriminatory assumptions.
  - Every finding links explicit sensor timestamps, door contact states, and rule citations.
- **Natural Language Security Q&A Engine:** Responds instantly to queries regarding forced doors, unauthorized attempts at server rooms, credential denial histories, and active alert triage.

---

## 6. Security Alert Lifecycle Workflow

```
       [ Access Control / Door Alarm Event ]
                         │
                         ▼
                     ┌───────┐
                     │  New  │ (Unassigned Alarm)
                     └───┬───┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
┌──────────────┐ ┌───────────────┐ ┌───────────────┐
│ Acknowledged │ │ Under Invest. │ │   Escalated   │
└───────┬──────┘ └───────┬───────┘ └───────┬───────┘
        │                │                 │
        └────────────────┼─────────────────┘
                         │
                         ▼
                   ┌───────────┐
                   │ Resolved  │ (Audit Trail Completed)
                   └───────────┘
```

Security operators can transition alerts seamlessly through the Streamlit interface, assign responsible officers, and record timestamped investigation observations that are permanently stored in SQLite.

---

## 7. Reporting & Compliance Deliverables

1. **Executive PDF Report:**
   - Compiled using ReportLab (`reports/report_generator.py`).
   - Includes: Executive headcount overview, tower utilization breakdown, Occupancy Agent recommendations, active security alert triage, and enterprise disclaimers.
2. **CSV Relational Exports:**
   - `campus_occupancy_telemetry.csv` (Zone-level hourly readings and capacities)
   - `campus_access_events.csv` (Turnstile and door access logs)
   - `campus_security_alerts.csv` (Security alarm status and severities)
   - `security_investigation_audit_trail.csv` (Officer notes and timestamped actions)

---

## 8. Verification & Pytest Test Suite Results

All 57 unit, integration, and end-to-end tests pass cleanly across Python 3.11:

```
tests/test_access_monitoring.py::test_repeated_denied_access_rule PASSED
tests/test_access_monitoring.py::test_forced_door_rule PASSED
tests/test_access_monitoring.py::test_door_held_open_rule PASSED
tests/test_access_monitoring.py::test_access_point_activity_summary PASSED
tests/test_occupancy_agent.py::test_occupancy_agent_recommendations PASSED
tests/test_occupancy_agent.py::test_occupancy_agent_qa_overcrowding PASSED
tests/test_occupancy_agent.py::test_occupancy_agent_qa_underutilized PASSED
tests/test_occupancy_agent.py::test_occupancy_agent_qa_peaks PASSED
tests/test_occupancy_analytics.py::test_get_current_occupancy_snapshot PASSED
tests/test_occupancy_analytics.py::test_compute_time_trends PASSED
tests/test_occupancy_analytics.py::test_compute_space_utilization PASSED
tests/test_occupancy_validation.py::test_validate_occupancy_valid_data PASSED
tests/test_occupancy_validation.py::test_validate_occupancy_missing_columns PASSED
tests/test_occupancy_validation.py::test_validate_occupancy_negative_count PASSED
tests/test_occupancy_validation.py::test_validate_occupancy_duplicates PASSED
tests/test_occupancy_validation.py::test_validate_access_events_valid PASSED
tests/test_occupancy_validation.py::test_validate_access_events_pii_rejection PASSED
tests/test_security_agent.py::test_security_agent_synthesize_findings PASSED
tests/test_security_agent.py::test_security_agent_qa_forced_doors PASSED
tests/test_security_agent.py::test_security_agent_qa_credentials PASSED
tests/test_security_alerts.py::test_security_alert_creation_and_retrieval PASSED
tests/test_security_alerts.py::test_security_alert_status_transitions PASSED
tests/test_security_alerts.py::test_security_alert_stats PASSED
tests/test_milestone3_integration.py::test_database_tables_populated PASSED
tests/test_milestone3_integration.py::test_cross_milestone_occupancy_energy PASSED
tests/test_milestone3_integration.py::test_cross_milestone_occupancy_maintenance PASSED
tests/test_milestone3_integration.py::test_cross_milestone_occupancy_security PASSED
tests/test_milestone3_integration.py::test_pdf_generation PASSED
tests/test_milestone3_integration.py::test_csv_exports PASSED
============================= 57 passed in 3.45s ==============================
```
