# Milestone 2: Predictive Maintenance & Equipment Health Intelligence
## Agentic FacilityOps AI Platform — Enterprise Implementation Documentation

---

## 1. Executive Summary & Objective

Modern commercial campus facilities, such as the large office campuses of **Infosys**, rely on continuous operation of heavy mechanical and electrical infrastructure:
- Central Chilled Water & Air Conditioning (HVAC) systems
- Primary Potable & Chilled Water Circulation Pumps
- Mission-Critical Backup Diesel Generators
- Passenger and Service Traction Elevators
- Air Handling Units (AHUs) & Basement Ventilation Exhaust Fans

Traditional facility operations rely either on **reactive maintenance** (servicing machinery after catastrophic failure, causing tenant disruption and severe emergency costs) or **scheduled preventive maintenance** (servicing machines at fixed calendar intervals regardless of actual mechanical health, leading to unnecessary downtime and replacement of healthy parts).

**Milestone 2: Predictive Maintenance & Equipment Health Intelligence** transforms facility operations by extending the **Agentic FacilityOps AI Platform** with continuous multi-sensor telemetry monitoring, physics-grounded deterministic health scoring (0–100), supervised and unsupervised machine learning failure risk estimation, fault detection and diagnosis (FDD), autonomous agentic preventive work recommendations, and end-to-end work order dispatching.

---

## 2. Technology Stack & Design Decisions

| Layer | Technology | Rationale & Enterprise Role |
| :--- | :--- | :--- |
| **Language & Runtime** | Python 3.11 | High performance, rich scientific ML ecosystem, enterprise standard |
| **Frontend Framework** | Streamlit | Responsive, unified single-page dashboard with zero browser lock-in |
| **Data Processing** | Pandas, NumPy | Vectorized multi-sensor telemetry transformation and bounds checking |
| **Machine Learning** | Scikit-learn, Joblib | Random Forest Classifier, Isolation Forest, model serialization |
| **Interactive Visualizations**| Plotly Express & Graph Objects | Dynamic time-series telemetry charts, ROC curve, Confusion Matrix, Gauges |
| **Persistent Storage** | SQLite (`facilityops_maintenance.db`)| Thread-safe ACID storage for assets, telemetry, predictions, tickets, alarms |
| **Autonomous AI Agent** | Explainable Rule & Synthesis Engine | Transparent, audit-compliant deterministic reasoning; optional LLM integration |
| **Executive Reporting** | ReportLab | Production-grade PDF document generation with styled tables and KPIs |
| **Automated Testing** | Pytest | 28 automated test cases verifying CRUD, scoring, ML, and FDD logic |

---

## 3. Database Schema & Architecture

Persistent storage is implemented in SQLite at `data/facilityops_maintenance.db` with foreign key enforcement and indexed telemetry:

```mermaid
erDiagram
    ASSETS ||--o{ SENSOR_READINGS : emits
    ASSETS ||--o{ FAILURE_PREDICTIONS : evaluated_for
    ASSETS ||--o{ WORK_ORDERS : assigned_to
    ASSETS ||--o{ ALERTS : triggers
    ASSETS ||--o{ MAINTENANCE_HISTORY : records

    ASSETS {
        string asset_id PK
        string name
        string category
        string building
        string floor
        string manufacturer
        string operating_status
        string criticality
        int expected_lifespan_years
    }

    SENSOR_READINGS {
        int id PK
        string timestamp
        string asset_id FK
        float temperature_c
        float vibration_mm_s
        float pressure_bar
        float current_a
        float voltage_v
        float operating_hours
        float rpm
        float energy_kwh
        int is_simulated
    }

    WORK_ORDERS {
        string work_order_id PK
        string asset_id FK
        string reported_issue
        string priority
        string assigned_technician
        string status
        string scheduled_date
        string resolution_notes
    }

    ALERTS {
        string alert_id PK
        string asset_id FK
        string category
        string severity
        string description
        string recommended_action
        string status
    }
```

---

## 4. Multi-Sensor Telemetry Integration & Validation

The platform processes 10 fundamental telemetry parameters conforming to mechanical standards:
1. `timestamp` (ISO-8601 standardized format)
2. `asset_id` (Registered campus equipment ID)
3. `temperature_c` (Bearing / jacket temperature, nominal -20°C to 180°C)
4. `vibration_mm_s` (ISO-10816 vibration velocity, nominal 0 to 50 mm/s)
5. `pressure_bar` (Hydraulic suction/discharge pressure, 0 to 50 bar)
6. `current_a` (Motor phase current, 0 to 500 A)
7. `voltage_v` (Supply line voltage, 0 to 600 V)
8. `operating_hours` (Cumulative run-time counter, 0 to 150,000 hrs)
9. `rpm` (Shaft rotational speed, 0 to 12,000 RPM)
10. `energy_kwh` (Hourly electrical consumption, 0 to 1,000 kWh)

### Automated Data Validation Pipeline:
- **Schema Conformity:** Rejects files missing required telemetry headers.
- **Timestamp Parsing:** Coerces and validates date strings.
- **Range & Plausibility Enforcement:** Drops or flags unphysical values (e.g., negative vibrations or >180°C bearings).
- **Duplicate Removal:** Identifies and eliminates redundant `(asset_id, timestamp)` readings.
- **Inventory Cross-Reference:** Verifies incoming `asset_id` against registered assets.

---

## 5. Equipment Health Scoring Engine

The platform calculates a deterministic, explainable Equipment Health Score on a **0 to 100 scale**:

$$\text{Health Score} = 100 - \sum \text{Deductions}$$

### Health Categories:
- **90–100: Healthy (Green)** — Nominal operating conditions.
- **75–89: Good (Blue)** — Minor drift within acceptable tolerance.
- **50–74: Warning (Yellow)** — Developing mechanical or electrical degradation.
- **0–49: Critical (Red)** — Immediate intervention required to prevent catastrophic failure.

### Mathematical Penalty Derivations:
1. **Vibration Penalty (Up to 35 pts):** Vibration is the foremost mechanical indicator of bearing spalling, shaft unbalance, and looseness. Penalties scale linearly between Warning threshold and Critical threshold (based on ISO 10816 standards).
2. **Temperature Penalty (Up to 25 pts):** Thermal stress indicates cooling failure, lubrication breakdown, or electrical winding overload.
3. **Pressure Penalty (Up to 20 pts):** Pressure collapse indicates pump suction starvation, cavitation, or line clogging.
4. **Current Variation Penalty (Up to 15 pts):** Overcurrent indicates mechanical resistance, bound bearings, or voltage sag.
5. **Operating Hours Penalty (Up to 15 pts):** Run time nearing or exceeding manufacturer service ceilings (e.g. 500h for diesel generators).
6. **Historical Anomaly Penalty (Up to 10 pts):** Recurrent intermittent faults in past operating cycles.

Every deduction includes the **exact threshold breached**, the **points deducted**, and the **physical engineering impact**.

---

## 6. Machine Learning Failure Prediction Pipeline

### 6.1 Supervised Benchmark Model (UCI AI4I 2020)
To establish realistic failure probability mapping without fabricating operational telemetry:
- **Dataset:** UCI AI4I 2020 Predictive Maintenance Dataset (10,000 records).
- **Target:** `Machine failure` (incorporating Tool Wear Failure, Heat Dissipation Failure, Power Failure, Overstrain Failure, Random Failure).
- **Physics Feature Engineering:**
  - Temperature Delta: $\Delta T = T_{\text{process}} - T_{\text{air}}$
  - Mechanical Power: $P = \tau \cdot \left(\frac{2\pi \cdot \text{RPM}}{60}\right)$
  - Strain Index: $S = \tau \cdot \text{Tool Wear}$
- **Model:** `RandomForestClassifier(n_estimators=120, max_depth=12, class_weight='balanced_subsample')`
- **Validation:** 80/20 Stratified Train/Test Split (8,000 train / 2,000 test).
- **Performance:**
  - **Accuracy:** `98.85%`
  - **Precision:** `89.47%`
  - **Recall:** `75.00%`
  - **F1-Score:** `81.60%`
  - **ROC-AUC:** `0.976`

### 6.2 Pre-Trained Model Persistence
Trained model weights and evaluation metadata are serialized to disk (`models/ai4i_rf_model.joblib` and `models/ai4i_metrics.json`), guaranteeing instant sub-second dashboard loading without repeated training.

### 6.3 Risk Categories:
- **0–30%:** Low Risk (Green)
- **31–60%:** Medium Risk (Yellow)
- **61–80%:** High Risk (Orange)
- **81–100%:** Critical Risk (Red)

---

## 7. Fault Detection & Diagnosis (FDD)

The FDD engine detects specific failure mode signatures across campus equipment:
- **HVAC Compressor Bearing Wear:** Elevated vibration (>3.8 mm/s) + high discharge temp (>28°C) + current surge.
- **HVAC Condenser Coil Fouling:** Low delta-T, elevated energy consumption (+35%), normal vibration.
- **Water Pump Cavitation:** Suction pressure collapse (<3.0 bar) + vibration surge (>3.5 mm/s) + current hunting.
- **Generator Thermal Overload & Service Overdue:** Running hours >450 hrs + jacket water temp >80°C.
- **Elevator Guide Rail Friction:** Cabin travel vibration >1.8 mm/s + motor current spike >24A.

> [!IMPORTANT]
> **Diagnostic Transparency:** The system explicitly flags all algorithmic findings as **"Suspected Fault (requires field validation)"** to distinguish preliminary automated hypotheses from confirmed field physical failures.

---

## 8. Maintenance AI Agent

The Maintenance Agent is an explainable cognitive component that synthesizes:
- Equipment Health Scores
- ML Failure Risk Percentages
- Diagnosed Fault Signatures
- Asset Criticality Tiers (Critical, High, Medium, Low)
- Run-time Hours vs. Maintenance Calendars

### Outputs:
- Prioritized Action Items (Critical, High, Medium, Low)
- Recommended Inspection Urgency (e.g. *Immediate within 24 hours*, *Urgent within 72 hours*, *Scheduled within 14 days*)
- Supporting Sensor Evidence
- 1-Click Work Order Dispatching
- Interactive Natural Language Q&A Interface (Query urgent issues, machine health, or work order status). Works fully offline without paid APIs.

---

## 9. Cross-Milestone Intelligence (M1 + M2 Integration)

A core innovation of the Agentic FacilityOps platform is unifying **Energy Intelligence (Milestone 1)** and **Predictive Maintenance (Milestone 2)**:
- **Observation in Milestone 1:** Tower A exhibits an anomalous after-hours electricity spike of +40%.
- **Diagnosis in Milestone 2:** Telemetry reveals `HVAC-002` on Floor 4 is running with elevated motor current (32A vs 22A nominal), drawing +38% excess energy due to compressor bearing drag and clogged condenser coils.
- **Quantified Impact:** The bridge quantifies 3,960 kWh/month of excess electrical waste, saving an estimated **₹33,660/month** by addressing the mechanical root cause!

---

## 10. Verification & Automated Testing

The complete test suite runs in 1.90 seconds with **28 passing unit tests (100% pass rate)**:
- `test_assets.py`: CRUD operations, filtering by building/category, search, stats.
- `test_data_validation.py`: Clean telemetry ingestion, missing column rejection, out-of-bounds rejection, duplicate removal.
- `test_equipment_health.py`: Nominal scoring, vibration penalties, multi-parameter critical degradation, category thresholds.
- `test_failure_prediction.py`: Risk scoring, category boundaries, AI4I model metrics verification.
- `test_fault_diagnosis.py`: HVAC bearing wear signature, pump cavitation signature, active fleet diagnoses.
- `test_maintenance_agent.py`: Recommendation generation, priority ordering, interactive query responses.
- `test_work_orders.py`: Work order lifecycle (Open -> In Progress -> Completed), alert acknowledgment, and resolution.
