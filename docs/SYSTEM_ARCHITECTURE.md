# System Architecture: Agentic FacilityOps AI Platform

This document details the software architecture, data pipelines, cognitive intelligence engines, and persistent data storage schemas powering the **Agentic FacilityOps AI Platform** across **Milestone 1 (Energy Intelligence)**, **Milestone 2 (Predictive Maintenance)**, and **Milestone 3 (Occupancy & Security Intelligence)**.

---

## 1. High-Level 4-Layer Architecture

```mermaid
flowchart TD
    subgraph UI_Layer ["Presentation Layer (Streamlit Multi-Page Shell)"]
        M1_UI["⚡ Milestone 1: Energy Monitoring Dashboard"]
        M2_UI["🛠️ Milestone 2: Predictive Maintenance Dashboard"]
        M3_UI["🛡️ Milestone 3: Occupancy & Security Intelligence"]
        XM_UI["🔗 Unified Cross-Milestone Intelligence Matrix"]
    end

    subgraph Core_Engine ["Intelligence Layer (Cognitive AI, ML & Rule Engines)"]
        FDD["Fault Detection & Diagnosis (FDD Engine)"]
        HealthEngine["Equipment Health Scoring Engine (0-100)"]
        ML_Model["ML Failure Predictor (Random Forest & Isolation Forest)"]
        MaintAgent["Explainable Maintenance AI Agent"]
        OccAnalytics["Occupancy Analytics Engine (Diurnal & Space Utilization)"]
        OccAgent["Explainable Occupancy AI Agent (Space & Energy Setbacks)"]
        SecRules["Physical Access Rules Engine (7 Security Rules)"]
        SecAgent["Explainable Security AI Agent (Threat Triage & Audit Trail)"]
    end

    subgraph Data_Pipeline ["Ingestion & Validation Layer"]
        Val["Telemetry Data Validator (Schema, Bounds, De-duplication)"]
        OccVal["Occupancy & Access Validator (Schema, Boundaries, Pseudonymity)"]
        Loader["Data Loader & Realistic Telemetry Simulator (14 Days)"]
    end

    subgraph Persistence ["Persistence Layer (SQLite DB & Disk)"]
        DB[("SQLite: facilityops_maintenance.db (10 Tables)")]
        ModelsDir[("Serialized Models: ai4i_rf_model.joblib")]
        CSV_Data[("Demonstration Datasets: Energy, Maintenance, Occupancy, Access")]
    end

    CSV_Data --> Loader
    Loader --> Val
    Loader --> OccVal
    Val --> DB
    OccVal --> DB

    DB --> HealthEngine
    DB --> FDD
    DB --> OccAnalytics
    DB --> SecRules
    ModelsDir --> ML_Model
    DB --> ML_Model

    HealthEngine --> MaintAgent
    FDD --> MaintAgent
    ML_Model --> MaintAgent

    OccAnalytics --> OccAgent
    SecRules --> SecAgent

    MaintAgent --> M2_UI
    OccAnalytics --> M3_UI
    OccAgent --> M3_UI
    SecRules --> M3_UI
    SecAgent --> M3_UI

    MaintAgent --> XM_UI
    OccAgent --> XM_UI
    SecAgent --> XM_UI
```

---

## 2. Ingestion & Security Evaluation Sequence

```mermaid
sequenceDiagram
    autonumber
    actor FM as Facility & Security Operations
    participant UI as Streamlit UI Shell
    participant Val as Occupancy & Access Validator
    participant DB as SQLite DB (facilityops_maintenance.db)
    participant Rules as Security Rules Engine (7 Rules)
    participant SecAgent as Explainable Security Agent
    participant OccAgent as Explainable Occupancy Agent

    FM->>UI: View Milestone 3 Dashboard or Upload Custom CSV
    UI->>Val: validate_occupancy_dataframe() & validate_access_events_dataframe()
    Val->>Val: Enforce Schema, Capacity Bounds, Timestamps, Privacy/Pseudonymity
    Val-->>DB: Persist Validated Readings & Access Events
    DB-->>Rules: Stream Recent Access Swipes & Door Sensor Alarms
    Rules->>Rules: Check Forced Doors, Repeated Denials, After-Hours, Capacity Breaches
    Rules-->>SecAgent: Emit Verified Security Incidents
    SecAgent-->>UI: Render Threat Triage with Evidence & Operator Instructions
    DB-->>OccAgent: Stream Zone Headcounts vs Capacity
    OccAgent-->>UI: Render Space Consolidation & HVAC Setback Guidance
```

---

## 3. SQLite Database Relational Schema (All 10 Tables)

The persistent database `data/facilityops_maintenance.db` houses 10 structured tables:

### Milestone 1 & 2 Tables:
1. `assets`: Master registry for campus machinery (`asset_id`, `name`, `category`, `building`, `floor`, `installation_date`, `manufacturer`, `operating_status`, `last_maintenance_date`, `next_maintenance_date`, `criticality`, `expected_lifespan_years`).
2. `sensor_readings`: Equipment sensor telemetry (`id`, `timestamp`, `asset_id`, `temperature_c`, `vibration_mm_s`, `pressure_bar`, `current_a`, `voltage_v`, `operating_hours`, `rpm`, `energy_kwh`, `is_simulated`).
3. `failure_predictions`: ML failure inferences (`id`, `asset_id`, `timestamp`, `failure_risk_score`, `risk_category`, `primary_contributing_factors`, `anomaly_score`, `model_version`).
4. `work_orders`: Maintenance dispatch lifecycle (`work_order_id`, `asset_id`, `equipment_name`, `reported_issue`, `priority`, `assigned_technician`, `creation_date`, `scheduled_date`, `status`, `resolution_notes`).
5. `alerts`: Mechanical threshold alarms (`alert_id`, `asset_id`, `category`, `severity`, `timestamp`, `description`, `recommended_action`, `status`, `resolved_at`).
6. `maintenance_history`: Service logs (`id`, `asset_id`, `service_date`, `service_type`, `technician`, `cost_inr`, `description`).

### Milestone 3 Tables:
7. `occupancy_readings`: Zone headcount & capacity records (`id`, `timestamp`, `building`, `floor`, `zone`, `occupancy_count`, `capacity`, `occupancy_source`, `is_simulated`).
8. `access_events`: Badge swipes and door contact telemetry (`event_id`, `timestamp`, `building`, `floor`, `zone`, `credential_ref`, `access_point`, `direction`, `access_result`, `door_state`, `event_source`, `is_simulated`).
9. `security_alerts`: Active security alarm management (`alert_id`, `event_id`, `alert_type`, `severity`, `building`, `floor`, `zone`, `credential_ref`, `timestamp`, `description`, `recommended_action`, `status`, `assigned_officer`, `resolved_at`).
10. `security_investigations`: Immutable chronological audit log (`id`, `alert_id`, `officer_name`, `timestamp`, `action_taken`, `notes`).

### Milestone 4 Tables:
11. `financial_assumptions`: Configurable electricity/water tariffs, maintenance vs breakdown costs, working hours, and savings percentages.
12. `cost_recommendations`: ROI-backed optimization initiatives across all domains (`recommendation_id`, `estimated_implementation_cost`, `estimated_monthly_savings`, `estimated_annual_savings`, `estimated_payback_months`, `assumptions_used`, `status`).
13. `orchestration_runs`: Persistent cross-agent execution audit trail (`run_id`, `timestamp`, `overall_status`, `agents_executed`, `total_findings`, `cross_domain_correlations`, `summary_json`).
14. `executive_reports`: Compiled ReportLab PDF report metadata (`report_id`, `report_type`, `building_filter`, `domain_filter`, `priority_filter`, `file_size_bytes`, `generated_at`).

---

## 4. Cross-Milestone Intelligence Synthesis

The platform achieves holistic operational integration through four feedback channels:
1. **Energy (M1) ↔ Maintenance (M2):** Connects off-nominal building kWh spikes to mechanical friction and compressor bearing degradation.
2. **Energy (M1) ↔ Occupancy (M3):** Identifies unoccupied floors consuming full cooling and lighting power, driving automated BMS thermostat setbacks ($+2.5^\circ\text{C}$).
3. **Maintenance (M2) ↔ Occupancy (M3):** Prioritizes machinery repair based on the headcount density of spaces served (e.g. chilled water pumps serving 250-seat cafeterias).
4. **Occupancy (M3) ↔ Security (M3):** Correlates zone headcount sensors with door access card reads to detect tailgating and perimeter breaches.
