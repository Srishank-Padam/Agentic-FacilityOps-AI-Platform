# Agentic FacilityOps AI Platform
## Enterprise Energy Intelligence (M1), Predictive Maintenance (M2), Occupancy & Security (M3), and Cost Optimization & Enterprise Deployment (M4)

An enterprise-grade smart facility operations platform designed for large commercial office campuses (such as **Infosys**). It unifies four operational intelligence domains (**Energy**, **Predictive Maintenance**, **Occupancy**, and **Physical Security**) with a **Cost Optimization Agent**, a **Central Cross-Agent Orchestrator**, an **Executive Dashboard**, **7 Branded PDF Intelligence Reports**, and container/cloud deployment readiness.

---

## 📑 Table of Contents
1. [Executive Summary & Enterprise Vision](#-executive-summary--enterprise-vision)
2. [Platform Architecture & Technology Stack](#-platform-architecture--technology-stack)
3. [Milestone 1: Energy Intelligence & Monitoring](#-milestone-1-energy-intelligence--monitoring)
4. [Milestone 2: Predictive Maintenance & Equipment Health](#-milestone-2-predictive-maintenance--equipment-health)
5. [Milestone 3: Occupancy & Physical Security Intelligence](#-milestone-3-occupancy--physical-security-intelligence)
6. [Milestone 4: Cost Optimization, Cross-Agent Orchestration & Deployment](#-milestone-4-cost-optimization-cross-agent-orchestration--deployment)
7. [Complete 16-Slide Enterprise PPT Presentation Blueprint (Milestones 1–4)](#-complete-16-slide-enterprise-ppt-presentation-blueprint-milestones-14)
8. [Step-by-Step Execution & Enterprise Deployment Guide](#-step-by-step-execution--enterprise-deployment-guide)
9. [Automated Testing & QA Verification](#-automated-testing--qa-verification)
10. [Repository File Structure](#-repository-file-structure)
11. [Scientific Integrity & Privacy by Design](#-scientific-integrity--privacy-by-design)

---

## 🏢 Executive Summary & Enterprise Vision

Large corporate office campuses (such as Infosys Towers A, B, and C) operate hundreds of mission-critical machines and host thousands of employees and contractors daily:
- **Central Air Conditioning & Chilled Water Systems (HVAC)**
- **Primary Potable & Chilled Water Circulation Pumps**
- **Emergency & Backup Diesel Generators**
- **High-Rise Passenger & Service Traction Elevators**
- **Air Handling Units (AHUs) & Ventilation Exhaust Systems**
- **16 Campus Zones:** Workstations, Collaborative Spaces, Meeting Suites, Cafeterias, Lobbies, Server Rooms, and Parking Areas.
- **Physical Access Infrastructure:** Optical turnstiles, badge readers, door contact sensors, and emergency exits.

### The Operational Challenge:
1. **Isolated System Silos:** Building Energy Management (BMS), Computerized Maintenance (CMMS), Space Utilization, and Physical Security (PACS) operate in disconnected software silos.
2. **Reactive Maintenance:** Equipment is serviced only after breakdown, leading to expensive downtime, tenant disruption, and emergency vendor callout fees.
3. **Unchecked Energy Waste:** HVAC and lighting run on rigid calendar timers, conditioning empty wings during off-hours and weekends.
4. **Physical Security Vulnerabilities:** Door contact alarms, tailgating, repeated denied swipes, and forced perimeter exits are lost in raw log feeds without contextual threat correlation.

### The Agentic FacilityOps Solution:
The **Agentic FacilityOps AI Platform** establishes a unified 4-milestone campus operations platform:
- Ingests and validates utility energy/water logs, multi-sensor machinery telemetry, hourly occupancy streams, and pseudonymous physical access logs.
- Calculates transparent **Equipment Health Scores (0–100)** with exact engineering penalty deductions.
- Predicts machinery failure risk using a **Random Forest Classifier** trained on the UCI AI4I 2020 benchmark ($98.85\%$ test accuracy, $0.976$ ROC-AUC).
- Detects physical security anomalies using a **7-Rule Physical Security Engine** with responsible human-in-the-loop investigation workflows.
- Coordinates **5 Explainable Rule-Based Agents** (Energy, Maintenance, Occupancy, Security, and Cost Optimization) through a **Central Cross-Agent Orchestrator**.
- Quantifies **ESTIMATED / SIMULATED** monthly & annual financial ROI (`₹861,693/mo` baseline OpEx with `₹133,020/mo` / `₹1,596,241/yr` estimated savings potential under default tariffs), compiles **7 Branded PDF Reports**, and packages cleanly for Docker/cloud deployment.

---

## 🏛️ Platform Architecture & Technology Stack

```mermaid
flowchart TD
    subgraph UI_Layer ["Presentation Layer (Streamlit 9-Module Enterprise Shell)"]
        EXEC_UI["📊 Executive Dashboard (10 KPIs & 6 Sections)"]
        M1_UI["⚡ Energy Intelligence (Milestone 1)"]
        M2_UI["🛠️ Predictive Maintenance (10 Tabs - M2)"]
        M3_UI["👥 Occupancy & 🛡️ Security Intelligence (M3)"]
        COST_UI["💰 Cost Optimization Agent & ROI (M4)"]
        ORCH_UI["🧠 Cross-Agent Orchestrator & Bridge (M4)"]
        RPT_UI["📄 7 Facility Intelligence PDF Reports (M4)"]
        ADM_UI["⚙️ System Administration (M4)"]
    end

    subgraph Core_Engine ["Intelligence Layer (5 Agents + ML & Rule Engines)"]
        EngAgent["Energy Agent + Isolation Forest"]
        MaintAgent["Maintenance Agent + Health (0-100) + RF Failure Risk + FDD"]
        OccAgent["Occupancy Agent + Diurnal & Utilization Analytics"]
        SecAgent["Security Agent + 7 Access Rules & Audit Lifecycle"]
        CostAgent["Cost Optimization Agent (Tariffs, Breakdown ROI, Cross-Domain)"]
        Orchestrator["Central Cross-Agent Orchestrator (5 Scenarios & Normalization)"]
    end

    subgraph Data_Pipeline ["Ingestion, Validation & Config Layer"]
        Val["Schema, Bounds, De-duplication & Pseudonymity Validators"]
        Cfg["Environment Config (.env) & Structured Logging"]
    end

    subgraph Persistence ["Persistence Layer (SQLite Database & Disk)"]
        DB[("SQLite: facilityops_maintenance.db (14 Tables)")]
        ModelsDir[("Serialized ML Models: ai4i_rf_model.joblib")]
        CSV_Data[("Simulated Campus & UCI AI4I Benchmark Datasets")]
    end

    CSV_Data --> Val --> DB
    Cfg --> Orchestrator
    DB --> EngAgent & MaintAgent & OccAgent & SecAgent & CostAgent
    ModelsDir --> MaintAgent
    EngAgent & MaintAgent & OccAgent & SecAgent & CostAgent --> Orchestrator
    Orchestrator --> EXEC_UI & ORCH_UI & RPT_UI
    CostAgent --> COST_UI
    EngAgent --> M1_UI
    MaintAgent --> M2_UI
    OccAgent & SecAgent --> M3_UI
    DB --> ADM_UI
```

### Technology Stack Mapping

| Component | Technology | Role & Enterprise Purpose |
| :--- | :--- | :--- |
| **Language & Runtime** | Python 3.11 | High performance, rich ML ecosystem, standard enterprise runtime |
| **Frontend UI Shell** | Streamlit | Responsive 9-module enterprise web UI with dark-slate theme & horizontal tabs |
| **Data Processing** | Pandas, NumPy | Vectorized telemetry transformation & mathematical validation |
| **Machine Learning** | Scikit-learn, Joblib | Supervised Random Forest Classifier (UCI AI4I) & Unsupervised Isolation Forest |
| **Visualizations** | Plotly Express & Graph Objects | Interactive time-series, ROI scatter/bar charts, confusion matrix, gauges |
| **Persistent Storage** | SQLite (`facilityops_maintenance.db`) | ACID relational storage across 14 tables (assets, telemetry, occupancy, security, cost ROI, orchestration runs, reports) |
| **AI Agents & Orchestrator** | 5 Deterministic Rule Engines + Central Orchestrator | Transparent, audit-compliant offline reasoning; optional future LLM hook via env vars |
| **Executive Reporting** | ReportLab | 7 branded PDF reports with headers, footers, page numbers & vector bar charts |
| **Deployment & Config** | Docker, `.streamlit/config.toml`, `.env.example` | Container-ready packaging with healthcheck and persistent volume guidance |
| **Automated Testing** | Pytest | 76 automated unit & integration tests verifying 100% of Milestones 1–4 |

---

## ⚡ Milestone 1: Energy Intelligence & Monitoring

Milestone 1 establishes campus-wide utility tracking across Infosys Towers A, B, and C:
- **Multi-Utility Telemetry:** Continuous recording of electricity (kWh), water (liters), ambient temperature (°C), and floor occupancy.
- **Diurnal Consumption Analytics:** Hourly average profiles, daily cumulative area curves, and inter-tower energy intensity benchmarks.
- **Unsupervised Anomaly Detection:** Scikit-learn **Isolation Forest** flags off-nominal after-hours spikes without requiring prior labeled fault datasets.
- **Rule-Based Energy AI Agent:** Generates explainable energy conservation advice (thermostat setbacks, lighting schedule trimming).
- **Interactive Data Explorer:** Live table inspection and processed CSV export capabilities.

---

## 🛠️ Milestone 2: Predictive Maintenance & Equipment Health

Milestone 2 extends the platform into mechanical equipment reliability, organized into 10 horizontal tabs:
1. **Maintenance Overview:** High-contrast KPI cards (10 monitored assets, fleet average health $87.1\%$, active critical alarms) and equipment risk matrix.
2. **Asset Management:** Full CRUD operations and technical lifecycle metadata stored persistently in SQLite.
3. **Sensor Monitoring:** Real-time multi-sensor telemetry feeds (temperature, vibration, pressure, current, voltage, operating hours, RPM, energy) with bounds validation.
4. **Equipment Health Scoring:** Deterministic mathematical deductions against ISO-10816 vibration and thermal baselines, classifying machinery into Healthy ($90-100$), Good ($75-89$), Warning ($50-74$), and Critical ($0-49$).
5. **Failure Prediction:** Supervised Random Forest model trained on the public **UCI AI4I 2020** benchmark ($98.85\%$ test accuracy, $0.976$ ROC-AUC).
6. **Fault Detection & Diagnosis (FDD):** Matches physical sensor signatures to isolate compressor bearing degradation, pump cavitation, and filter blockages.
7. **Maintenance AI Agent:** Prioritized maintenance advice and offline Natural Language Q&A.
8. **Work Order Management:** End-to-end ticketing lifecycle (`Open` → `Assigned` → `In Progress` → `Completed`) with 1-click dispatch.
9. **Alerts & Notifications:** Equipment threshold alarms with technician acknowledgement.
10. **Executive Reports:** On-the-fly ReportLab PDF generator and CSV data exporters.

---

## 🛡️ Milestone 3: Occupancy & Physical Security Intelligence

Milestone 3 introduces deep spatial utilization analytics and physical security monitoring across campus facilities, organized into 7 horizontal tabs:

### 1. Occupancy Overview
- **Campus Headcount KPIs:** Total campus occupants ($1,480+$), rated capacity ($2,000+$ seats), utilization rate ($74.0\%$), available capacity ($520$ seats), capacity warnings, and active security alarms.
- **Building Capacity vs. Headcount:** Visual grouped bar charts comparing real-time headcount to rated room design capacity across Towers A, B, and C.
- **Real-Time Zone Telemetry:** Complete floor-by-floor occupancy status with interactive progress bars.

### 2. Occupancy Analytics & Ingestion
- **Diurnal Time Trends:** Hourly arrival surges ($08:30$), lunch peaks ($12:30-14:00$), and evening taper ($18:00$), contrasting weekday and weekend curves.
- **Space Utilization Ranking:** Identifies chronically underutilized zones ($<25\%$ average utilization) and heavily congested spaces.
- **Capacity Monitoring & Breaches:** Identifies historical room safety limit breaches ($>100\%$ capacity).
- **Custom CSV Upload:** Ingestion pipeline validating schema, non-negativity, capacity boundaries, and deduplication.

### 3. Explainable Occupancy AI Agent
- **Automated Space Recommendations:**
  - *Cafeteria Staggering:* Recommends 30-minute staggered lunch schedules across Towers A, B, and C to eliminate queue congestion.
  - *Desk Consolidation:* Recommends rezoning underutilized workstation wings on Tower A Floor 1 ($18\%$ avg utilization).
  - *HVAC Setbacks:* Prescribes automatic BMS temperature setbacks ($+2.5^\circ\text{C}$) on empty floors during off-hours, saving an estimated $160-220\text{ kWh/day}$.
- **Natural Language Q&A Engine:** Deterministic pattern responder answering questions on overcrowding, underutilized floors, peak times, and energy savings.

### 4. Access Control & Physical Monitoring
- **Real-Time Access Log Feed:** Live stream of turnstile and door reads across 13 access points.
- **Privacy by Design:** Enforces strict pseudonymous credential tags (`USER-XXXX`, `CONT-XXXX`, `VIS-XXXX`) with zero collection of personal identity or biometric data.
- **Door Contact Telemetry:** Visual tracking of door states: `Normal`, `Door Held Open` ($>60\text{s}$), and `Forced Open` alarms.

### 5. The 7 Security Rules Engine
1. **Repeated Denied Access:** Flags $\ge 3$ badge denials within a 15-minute sliding window.
2. **After-Hours Access Attempts:** Monitors access to sensitive areas (Server Room, Executive Suite) between 20:00 and 06:00 or weekends.
3. **Restricted-Zone Attempts:** Challenges unauthorized credentials or visitors at Tier-3 Server Rooms and High-Voltage Substations.
4. **Forced-Open Door Alarms:** Detects magnetic perimeter door contact breaches occurring without valid badge swipe authorization.
5. **Door Held Open Alarms:** Flags doors propped open beyond 60 seconds (preventing fire door compromise and conditioned air loss).
6. **Capacity Breaches:** Detects zone headcount exceeding 100% rated room safety limits.
7. **Impossible Travel Velocity:** Flags the same credential presented across different campus buildings within $<5$ minutes.

### 6. Security Alert Lifecycle & Investigation Workflow
- **5-Stage State Machine:** `New` → `Acknowledged` → `Under Investigation` → `Resolved` → `Escalated`.
- **Officer Assignment & Audit Logging:** Security operators assign patrol officers, log timestamped investigation findings, and append notes to an immutable audit trail.
- **Explainable Security AI Agent:** Synthesizes threats with objective labels (*"Suspicious access event - requires security investigation"*) and interactive Q&A.

### 7. Security Reports & Data Exports
- **Executive PDF Brief:** Generates publication-ready ReportLab PDF reports synthesizing headcount, space utilization, active security alerts, and officer notes.
- **4 CSV Exporters:** Download verified relational tables for `occupancy_readings`, `access_events`, `security_alerts`, and `security_investigations`.

---

## 💰 Milestone 4: Cost Optimization, Cross-Agent Orchestration & Deployment

Milestone 4 transforms the platform into a unified enterprise decision system organized into 5 major capabilities:

### 1. Cost Optimization Agent (`modules/cost_optimization.py`)
- **Configurable Tariffs & Assumptions:** Administrators configure electricity tariffs (`₹/kWh`), water tariffs (`₹/kL`), preventive maintenance costs, emergency breakdown exposure, security hourly monitoring rates, working hours, and HVAC setback factors (persisted in `financial_assumptions`).
- **4 Optimization Categories:** Energy Cost Optimization, Predictive Maintenance ROI (preventive vs emergency breakdown avoidance), Occupancy-Based Consolidation & HVAC Setbacks, and Cross-Domain Cost Optimization.
- **Transparent Financial Projections:** Every recommendation outputs `recommendation_id`, `affected_target`, `domain`, `problem_identified`, `supporting_evidence`, `recommended_action`, `estimated_implementation_cost`, `estimated_monthly_savings`, `estimated_annual_savings`, `estimated_payback_months`, `priority`, `confidence_level`, and `assumptions_used`. All estimates are explicitly labeled **ESTIMATED / SIMULATED**.

### 2. Enterprise Executive Dashboard (`views/executive_dashboard_view.py`)
- Displays **10 executive KPIs** across 2 clean rows: Total Energy Cost, Est. Monthly OpEx, Potential Monthly Savings, Potential Annual Savings, Cost Opportunities, Avg Equipment Health, High-Risk Equipment, Campus Occupancy, Active Security Alerts, and Pending Work Orders.
- Includes interactive **Building**, **Date Range**, and **Domain** filters plus 6 analytical sections with Plotly charts.

### 3. Central Cross-Agent Orchestrator (`modules/cross_agent_orchestrator.py`)
```
User / Executive Dashboard
          │
Central Cross-Agent Orchestrator
   ┌──────┴──────┬──────────┬──────────┬──────────────────┐
Energy     Maintenance   Occupancy  Security     Cost Optimization
Agent         Agent        Agent      Agent            Agent
   └──────┬──────┴──────────┴──────────┴──────────────────┘
          ▼
   5 Cross-Domain Scenarios & Normalized Prioritized Findings
          ▼
   Orchestration History (SQLite) & Executive PDF Reports
```
- Safely invokes all 5 domain agents (isolating individual agent failures so the platform never crashes).
- Executes 5 deterministic cross-domain scenarios:
  1. **Energy + Maintenance:** Correlates equipment power inefficiency with sensor degradation & suspected faults.
  2. **Energy + Occupancy:** Detects low-occupancy floors consuming continuous conditioning power.
  3. **Maintenance + Occupancy:** Escalates repair priority based on dependent building headcount.
  4. **Security + Occupancy:** Correlates restricted-zone access challenges with occupancy readings, strictly recommending human verification without making automated accusations.
  5. **All-Domains Summary:** Campus-wide OpEx, reliability, occupancy, security, and savings synthesis.

### 4. Centralized Facility Intelligence Reports (`reports/report_generator.py`)
Generates **7 branded ReportLab PDF reports** with consistent headers, footers, `Page X of Y` numbering, generation timestamps, tables, embedded vector bar charts, and filters (`Building`, `Domain`, `Priority`, `Date Range`):
1. `Executive Facility Intelligence Report`
2. `Energy Cost Optimization Report`
3. `Predictive Maintenance and Asset Health Report`
4. `Occupancy Optimization Report`
5. `Physical Security Intelligence Report`
6. `Cross-Agent Intelligence Report`
7. `Cost Savings and ROI Report`

### 5. Enterprise Deployment & Administration (`views/system_admin_view.py`, `utils/config.py`)
- Environment-variable configuration via `.env.example` (no hardcoded secrets).
- Structured logging via Python `logging`.
- `.streamlit/config.toml`, `Dockerfile`, and `.dockerignore` for reproducible container deployment.

---

## 🔗 4-Quadrant Unified FacilityOps Intelligence Matrix

The platform connects Energy, Maintenance, Occupancy, and Security into a holistic operational matrix:

```
┌──────────────────────────────────────────────┬──────────────────────────────────────────────┐
│  ⚡ QUADRANT 1: ENERGY & SUSTAINABILITY (M1) │ 🛠️ QUADRANT 2: PREDICTIVE MAINTENANCE (M2)  │
│  • Continuous utility power & water tracking │  • Multi-sensor rotating machinery telemetry │
│  • Unsupervised Isolation Forest anomalies   │  • Deterministic Health Scoring (0–100)      │
│  • Building-level consumption baselines      │  • Random Forest ML Failure Risk (AI4I)      │
├──────────────────────────────────────────────┼──────────────────────────────────────────────┤
│  👥 QUADRANT 3: OCCUPANCY & SPACE (M3)       │ 🛡️ QUADRANT 4: PHYSICAL SECURITY (M3)        │
│  • Headcount telemetry & capacity thresholds │  • Badge access readers & turnstile gates    │
│  • Diurnal arrival, meal & departure curves  │  • Door magnetic contact state monitoring    │
│  • Dynamic BMS HVAC & lighting setbacks      │  • 7 Security Rules & Incident Audit Trail   │
└──────────────────────────────────────────────┴──────────────────────────────────────────────┘
```

### High-Impact Cross-Domain Insights:
1. **Energy (M1) + Maintenance (M2):** Tower A's after-hours electricity spike is directly linked to mechanical bearing unbalance and compressor drag in `HVAC-002`, saving **₹33,660/month** upon repair.
2. **Energy (M1) + Occupancy (M3):** Identifies phantom cooling loads in low-occupancy wings during weekends, generating **₹36,000/month** in energy savings through automated BMS setbacks.
3. **Maintenance (M2) + Occupancy (M3):** Elevates the repair priority of `PUMP-002` (Chilled Water Pump) because it supplies the Central Cafeteria, where a failure would disrupt 200+ employees simultaneously.
4. **Occupancy (M3) + Security (M3):** Correlates headcount sensor telemetry with card access logs to detect tailgating and perimeter door breaches.

---

## 📊 Complete 16-Slide Enterprise PPT Presentation Blueprint (Milestones 1–4)

This section is structured directly for **automated PPT generation** (Gamma, Canva, Copilot, ChatGPT, or manual PowerPoint). Each slide includes the exact title, concise bullet points, verified metrics, visual suggestion, and speaker notes covering all 4 milestones.

---

### Slide 1: Title & Executive Vision
- **Slide Title:** Agentic FacilityOps AI Platform
- **Subtitle:** Unified Energy, Predictive Maintenance, Occupancy, Physical Security & Cost Optimization Intelligence
- **Context:** Infosys Smart Campus Operations Prototype (Milestones 1–4 | Weeks 1–8)
- **Key Takeaways:**
  - Transforms siloed campus facility operations into a unified, agentic decision platform.
  - Combines ML failure prediction, deterministic health scoring, privacy-preserving security monitoring, cross-agent orchestration, and financial ROI modeling.
- **Visual Suggestion:** Platform hero banner + 4-domain icon strip (Energy, Maintenance, Occupancy & Security, Cost Optimization).
- **Speaker Notes:** Welcome leadership. Today we present the complete Agentic FacilityOps AI Platform spanning all four milestones—moving smart campus operations from reactive troubleshooting to explainable cross-domain optimization.

### Slide 2: The Enterprise Campus Problem Statement
- **Slide Title:** Why Traditional Campus Operations Fail
- **Key Bullets:**
  - **Siloed Software:** Building Energy (BMS), Maintenance (CMMS), Space Planning, and Physical Security (PACS) do not talk to each other.
  - **Energy Waste:** Cooling and lighting run on rigid schedules, conditioning empty wings after hours and weekends.
  - **Reactive Breakdowns:** Critical HVAC chillers and water pumps run until failure, causing occupant disruption and costly emergency repairs.
  - **Delayed Financial Visibility:** Facility managers lack unified ROI metrics linking mechanical wear or empty rooms to monthly utility spend.
- **Visual Suggestion:** 4 disconnected silo boxes with red warning arrows vs. a unified FacilityOps hub.
- **Speaker Notes:** In large corporate campuses, high electricity bills, mechanical wear, empty office floors, and door alarms are treated separately even though they directly cause one another.

### Slide 3: Unified 4-Layer System Architecture
- **Slide Title:** Modular 4-Layer Enterprise Architecture
- **Key Bullets:**
  - **Layer 1 — Presentation Layer:** 9-module Streamlit web interface (`📊 Executive Dashboard`, M1 Energy, M2 Maintenance, M3 Occupancy & Security, M4 Cost, Cross-Agent, Reports, System Admin).
  - **Layer 2 — Intelligence Layer:** 5 coordinated AI agents + Central Cross-Agent Orchestrator + Scikit-learn ML models.
  - **Layer 3 — Ingestion & Validation Layer:** CSV/telemetry schema validation, sensor bounds, duplicate removal, and strict credential pseudonymity.
  - **Layer 4 — Persistence Layer:** Thread-safe SQLite database (`facilityops_maintenance.db`) with 14 normalized tables and serialized ML artifacts.
- **Visual Suggestion:** Insert the Mermaid 4-Layer Architecture Diagram from Section 2.
- **Speaker Notes:** Notice we built one extensible, modular platform rather than four separate apps—preserving every Milestone 1, 2, and 3 workflow while layering Milestone 4 intelligence on top.

### Slide 4: Milestone 1 — Energy Intelligence & Anomaly Detection
- **Slide Title:** Milestone 1: Campus Utility Monitoring & Energy Agent
- **Key Bullets:**
  - **Scope:** Tracks electricity (`87,965.6 kWh` across `2,160` simulated hourly logs), water usage, occupancy, and ambient temperature across campus buildings (`Infosys Tower A`, `Infosys Tower B`, `Infosys Training Centre`).
  - **Unsupervised ML:** Isolation Forest detects off-nominal consumption spikes without requiring labeled utility fault history.
  - **Explainable Energy Agent:** Flags high after-hours baseline loads, peak demand windows, warm cooling stress, and inter-building imbalances.
- **Visual Suggestion:** Screenshot of Energy Overview KPI cards and Isolation Forest Anomaly Detection scatter plot.
- **Speaker Notes:** Milestone 1 establishes the utility baseline and flags unusual spikes, forming the foundation for our energy cost calculations in Milestone 4.

### Slide 5: Milestone 2 — Asset Management & Explainable Health Scoring
- **Slide Title:** Milestone 2: Asset Registry & Deterministic Health Engine (0–100)
- **Key Bullets:**
  - **Persistent Asset Inventory:** Tracks HVAC units, Water Pumps, Generators, Elevators, AHUs, and Ventilation fans in SQLite (`10` monitored campus assets).
  - **Deterministic Health Tiers:** Healthy (`90–100`), Good (`75–89`), Warning (`50–74`), Critical (`0–49`).
  - **Audit-Ready Deductions:** Transparently computes penalties from vibration, temperature, pressure, current, and operating hours rather than arbitrary random scores.
- **Visual Suggestion:** Screenshot of the Equipment Health Gauge and Mathematical Deduction Breakdown table.
- **Speaker Notes:** Every health score point deducted is backed by ISO-grounded threshold logic so engineers know exactly why an asset dropped to Warning or Critical.

### Slide 6: Milestone 2 — ML Failure Prediction & Fault Diagnosis (FDD)
- **Slide Title:** Milestone 2: UCI AI4I Random Forest Risk & Physics FDD
- **Key Bullets:**
  - **Benchmark ML Model:** Scikit-learn Random Forest Classifier trained on the public UCI AI4I 2020 dataset (`10,000` records, 80/20 stratified split, pre-trained via `joblib`).
  - **Verified Benchmark Metrics:** **98.85% Accuracy** | **89.47% Precision** | **75.00% Recall** | **81.60% F1-Score** | **0.976 ROC-AUC**.
  - **Fault Detection & Diagnosis (FDD):** Matches multi-sensor signatures (`HVAC-002` compressor bearing unbalance, `PUMP-002` suction cavitation) labeled strictly as *Suspected Faults (requires field validation)*.
- **Visual Suggestion:** Confusion matrix heatmap, ROC curve, and FDD diagnosis card with sensor evidence.
- **Speaker Notes:** We maintain scientific integrity: we evaluate the Random Forest rigorously on the UCI AI4I benchmark and label campus diagnoses as suspected faults until field engineers verify them.

### Slide 7: Milestone 2 — Maintenance Agent & Work Order Lifecycle
- **Slide Title:** Milestone 2: Autonomous Maintenance Agent & CMMS Workflow
- **Key Bullets:**
  - **Multi-Factor Synthesis:** Combines Health Score, ML Failure Risk, FDD root causes, operating hours, and criticality.
  - **Offline Q&A Engine:** Facility managers query urgent assets, specific equipment IDs, and overdue oil/filter intervals with zero paid API dependency.
  - **Work Order & Alert Lifecycles:** 1-click work order creation (`Open` → `Assigned` → `In Progress` → `Completed`) and maintenance alert tracking in SQLite.
- **Visual Suggestion:** Maintenance AI Agent recommendation cards and Work Order management table.
- **Speaker Notes:** The Maintenance Agent bridges diagnostics to execution by turning sensor drift directly into prioritized technician work orders.

### Slide 8: Milestone 3 — Occupancy Analytics & Space Utilization
- **Slide Title:** Milestone 3: Diurnal Occupancy Tracking & Capacity Monitoring
- **Key Bullets:**
  - **Campus Telemetry:** 14-day hourly occupancy dataset across **16 campus zones** (`2,058` total rated capacity across `Infosys Tower A`, `B`, and `C`).
  - **Diurnal Curves:** Captures weekday arrival surges (`08:30`), cafeteria lunch peaks (`12:00–14:00`), active load (`~78.8%` peak weekday), and weekend drop (`~5.4%`).
  - **Occupancy AI Agent:** Recommends staggered lunch schedules to resolve cafeteria congestion breaches (`>100%` capacity), desk consolidation, and empty-zone HVAC setbacks.
- **Visual Suggestion:** Weekday vs. Weekend diurnal line curve and Specific Location Zone Utilization bar chart.
- **Speaker Notes:** Separating specific tower/floor zones reveals exact bottlenecks like cafeteria lunch surges and empty weekend wings ripe for energy setbacks.

### Slide 9: Milestone 3 — Physical Security Monitoring & Alert Lifecycle
- **Slide Title:** Milestone 3: Privacy-Preserving Access Security & The 7 Rules
- **Key Bullets:**
  - **Privacy by Design:** Enforces strict pseudonymous badge references (`USER-XXXX`, `CONT-XXXX`, `VIS-XXXX`) and rejects PII/emails/biometrics during ingestion.
  - **7 Security Rules Engine:** Repeated denied attempts, after-hours sensitive access, restricted-zone attempts, forced-open door alarms, door held open (`>60s`), capacity breaches, and impossible travel velocity.
  - **Responsible Security Agent & Lifecycle:** `New` → `Acknowledged` → `Under Investigation` → `Resolved` → `Escalated` with immutable officer audit logs; flags events as *requires human security investigation* without automated accusations.
- **Visual Suggestion:** Door contact sensor state chart + Security Alert investigation trail card.
- **Speaker Notes:** Security teams get transparent evidence and audit trails while upholding strict employee privacy and human-in-the-loop accountability.

### Slide 10: Milestone 4 — Cost Optimization Agent & Configurable Tariffs
- **Slide Title:** Milestone 4: Cross-Domain Financial & ROI Optimization
- **Key Bullets:**
  - **Configurable Tariffs (SQLite):** Administrators adjust electricity (`₹8.50/kWh`), water (`₹65/kL`), preventive (`₹15,000`) vs. breakdown cost (`₹85,000`), security hourly rate (`₹450/hr`), and working hours (`08:00–19:00`).
  - **4 Optimization Pillars:** Energy waste reduction, preventive vs. emergency breakdown avoidance, occupancy-based HVAC setbacks, and multi-domain correlations.
  - **Full Financial Transparency:** Every recommendation outputs implementation cost, monthly & annual savings, payback months, confidence, and explicit assumptions—clearly labeled **ESTIMATED / SIMULATED**.
- **Visual Suggestion:** Screenshot of Cost Optimization ROI scatter matrix and Configurable Tariffs form.
- **Speaker Notes:** Instead of vague advice, the Cost Optimization Agent translates facility insights into transparent ROI estimates and payback timelines driven by real configurable tariffs.

### Slide 11: Milestone 4 — Enterprise Executive Dashboard
- **Slide Title:** Milestone 4: Consolidated C-Suite & Campus Leadership View
- **Key Bullets:**
  - **10 Executive KPIs:** Total Energy Cost, Est. Monthly OpEx (`₹861,693`), Potential Monthly Savings (`₹133,020`), Potential Annual Savings (`₹1,596,241`), Cost Opportunities (`9`), Avg Health, High-Risk Equipment, Campus Occupancy, Active Security Alerts, Pending Work Orders *(under default simulated tariffs)*.
  - **6 Analytical Sections:** Financial Overview, Energy Performance, Asset & Maintenance, Occupancy, Security, and Executive Insights.
  - **Interactive Filtering:** Filter dynamically by Building, Energy Date Range, and Intelligence Domain.
- **Visual Suggestion:** Top 10 KPI cards strip and Domain Cost vs. Savings bar chart from `Executive Dashboard`.
- **Speaker Notes:** Senior management gets one unified control tower showing cost exposure, operational risk, and savings potential across the entire campus.

### Slide 12: Milestone 4 — Central Cross-Agent Orchestrator
- **Slide Title:** Milestone 4: 5-Agent Coordination & Cross-Domain Reasoning
- **Key Bullets:**
  - **Unified Orchestration:** Coordinates `Energy Agent`, `Maintenance Agent`, `Occupancy Agent`, `Security Agent`, and `Cost Optimization Agent` into one normalized finding schema.
  - **Resilient Failure Isolation:** Executes each agent via `_safe_run_agent()`—if one agent fails, the remaining four still complete without crashing the platform.
  - **5 Cross-Domain Scenarios:** Energy + Maintenance (mechanical drag electricity waste), Energy + Occupancy (after-hours cooling waste), Maintenance + Occupancy (priority escalation for occupied zones), Security + Occupancy (human verification triggers), and All-Domains Campus Summary.
- **Visual Suggestion:** 5-Agent Orchestration diagram + Agent Execution Status cards (`Success` + latency ms).
- **Speaker Notes:** This orchestrator is the brain of Milestone 4—connecting insights across agents while remaining deterministic, auditable, and 100% functional offline.

### Slide 13: Milestone 4 — Centralized Facility Intelligence Reports
- **Slide Title:** Milestone 4: 7 Branded PDF Reports & Multi-Domain CSV Exports
- **Key Bullets:**
  - **7 ReportLab PDF Templates:** (1) Executive Facility Intelligence, (2) Energy Cost Optimization, (3) Predictive Maintenance & Asset Health, (4) Occupancy Optimization, (5) Physical Security Intelligence, (6) Cross-Agent Intelligence, (7) Cost Savings & ROI.
  - **Enterprise Formatting:** Branded headers/footers, generation timestamps, `Page X of Y` numbering, embedded vector bar charts, and simulated vs. recorded disclaimers.
  - **Audit & Exports:** Report filters (Building, Domain, Priority, Date Range), persistent report metadata history (`executive_reports`), and 11 relational CSV exporters.
- **Visual Suggestion:** Sample compiled Executive PDF page showing tables and embedded ReportLab bar chart.
- **Speaker Notes:** Facility managers can filter and export audit-ready executive PDF briefs for leadership meetings in one click.

### Slide 14: Milestone 4 — Enterprise Deployment & Administration
- **Slide Title:** Production Packaging, Configuration & Governance
- **Key Bullets:**
  - **Security & Configuration:** Zero hardcoded secrets; `.env.example` + `utils/config.py` + structured logging + optional future LLM environment hooks.
  - **Containerization Ready:** Includes `Dockerfile` (with `/_stcore/health` check), `.dockerignore`, and `.streamlit/config.toml`.
  - **System Administration Module:** Live inspection of all **14 SQLite tables**, runtime configuration posture, and cache management.
  - **Honest Cloud Advisory:** Explicitly documents SQLite ephemeral-host reset limitations and recommends mounting persistent volumes (`/app/data`) or managed PostgreSQL in production.
- **Visual Suggestion:** System Administration 14-table database health screenshot + Docker deployment command card.
- **Speaker Notes:** We prepared full container and configuration tooling while clearly documenting real-world persistence requirements for cloud hosting.

### Slide 15: End-to-End Quality Assurance & Verification
- **Slide Title:** Automated Testing & Full-Platform Verification
- **Key Bullets:**
  - **Automated Pytest Suite:** **76 / 76 tests passing in 32.90s** (`0` failures) across all 4 milestones with zero deleted or weakened regression tests.
  - **Milestone 4 Test Coverage (`19` new tests):** Tariff validation, cost & payback math, tariff sensitivity, prioritization, 5-agent orchestration, single-agent failure isolation, all 5 scenarios, and all 7 PDF reports.
  - **UI Verification (`AppTest`):** Verified all **9 Streamlit sidebar modules** render with **0 runtime exceptions** and live server returns `HTTP 200 OK`.
- **Visual Suggestion:** Pytest 76/76 pass summary table broken down by milestone test files.
- **Speaker Notes:** Every single calculation, failure isolation path, PDF generator, and dashboard view has been executed and verified programmatically.

### Slide 16: Limitations, Ethical AI & Future Roadmap
- **Slide Title:** Scientific Integrity, Limitations & Enterprise Next Steps
- **Key Bullets:**
  - **Simulated Data Disclosure:** Campus utility, telemetry, occupancy, and access logs are simulated/uploaded demonstration datasets, and financial projections are **ESTIMATED** (not live Infosys ERP/BMS data).
  - **Responsible Security & Maintenance:** Suspected mechanical faults require field inspection; suspicious access events require human officer investigation.
  - **Future Roadmap:** Live BACnet/Modbus IoT connectors, PostgreSQL multi-tenant backend, automated CMMS ERP sync, and optional LLM executive narrative synthesis layer.
- **Visual Suggestion:** 3-horizon roadmap timeline (Prototype Verified -> Pilot IoT Integration -> Enterprise Multi-Campus Scale).
- **Speaker Notes:** Honest reporting builds enterprise trust. Our architecture is ready to plug into live building protocols and optional LLMs whenever enterprise credentials and hardware feeds are connected.

---

## 🚀 Step-by-Step Execution & Enterprise Deployment Guide

### 1. Local Setup & Execution
```bash
# Navigate to project directory
cd Energy_Intelligence_Milestone1

# Create and activate virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # Linux/macOS

# Install pinned dependencies
pip install -r requirements.txt

# Optional: copy environment configuration template
copy .env.example .env      # Windows
# cp .env.example .env      # Linux/macOS

# Launch Streamlit platform
streamlit run app.py
```
Access locally at **`http://localhost:8501`**.

### 2. Docker Deployment
Build and run with a persistent `/app/data` volume so SQLite state survives container restarts:
```bash
docker build -t facilityops-ai:latest .
docker run -d -p 8501:8501 -v facilityops_data:/app/data --name facilityops facilityops-ai:latest
```

### 3. Cloud Deployment & Database Persistence Advisory
- **Streamlit Community Cloud / Render / Railway:** Point the entry command to `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0` (or deploy via `Dockerfile`).
- **Ephemeral Storage Limitation:** On free-tier or ephemeral container hosts without attached persistent volumes, local SQLite (`data/facilityops_maintenance.db`) resets back to initial seeded state whenever the container restarts or redeploys.
- **Production Recommendation:** Attach a persistent disk/volume to `/app/data` (or set `FACILITYOPS_DB_PATH` to a mounted volume), or migrate the persistence layer to a managed database (e.g., PostgreSQL) for multi-instance horizontal scaling.

### 4. Navigating the 9 Enterprise Modules
Select directly from the sidebar:
1. `📊 Executive Dashboard` (Consolidated KPIs, Financials & 4-Domain Insights)
2. `⚡ Energy Intelligence` (Milestone 1)
3. `🛠️ Predictive Maintenance` (Milestone 2 — 10 Horizontal Tabs)
4. `👥 Occupancy Intelligence` (Milestone 3 — 3 Horizontal Tabs)
5. `🛡️ Physical Security` (Milestone 3 — 4 Horizontal Tabs)
6. `💰 Cost Optimization` (Tariff Config, ROI Matrix & Cost Recommendations)
7. `🧠 Cross-Agent Intelligence` (5-Agent Orchestrator & 4-Quadrant Domain Bridge)
8. `📄 Facility Intelligence Reports` (7 PDF Reports, Filters & CSV Exports)
9. `⚙️ System Administration` (DB Health, Runtime Config & Deployment Advisory)

---

## ✅ Automated Testing & QA Verification (76 Tests Passed)

The platform is fortified by a comprehensive Pytest test suite covering all units, ML models, heuristic agents, cost calculations, cross-agent orchestration, failure isolation, 7 ReportLab PDF reports, and SQLite database persistence across Milestones 1–4.

### Run the Test Suite:
```bash
python -m pytest -v
```

### Summary of Verified Coverage:
- **Milestone 1 & 2 Tests (28 tests):** Assets CRUD, telemetry validation, deterministic health scoring, AI4I failure prediction, FDD fault diagnosis, Maintenance Agent, work orders & alerts.
- **Milestone 3 Tests (29 tests):** Occupancy validation & pseudonymity, occupancy analytics, Occupancy Agent, 7 access security rules, Security Agent, security alerts lifecycle, M3 PDF/CSV integration.
- **Milestone 4 Tests (19 tests):** `tests/test_cost_optimization.py` (6 tests: cost calculations, tariff validation, payback periods, tariff sensitivity, prioritization & persistence) + `tests/test_milestone4_orchestration_and_reports.py` (13 tests: reusable Energy Agent, 5-agent orchestration, all 5 cross-domain scenarios, graceful agent failure isolation, all 7 PDF reports, invalid report rejection, report history & M4 CSV exports).
- **Latest Execution Result:** **`76 passed in 32.90s`** (`0 failed`).

---

## 📁 Repository File Structure

```
Energy_Intelligence_Milestone1/
│
├── app.py                          # Streamlit 9-module enterprise entry point & router
├── requirements.txt                # Pinned production dependencies
├── README.md                       # Complete platform documentation & 16-slide PPT blueprint
├── DEMO_GUIDE.md                   # Step-by-step mentor demonstration guide
├── Dockerfile                      # Container build definition with healthcheck
├── .dockerignore                   # Container build exclusions
├── .env.example                    # Environment configuration template (no secrets)
│
├── .streamlit/
│   └── config.toml                 # Enterprise dark-slate Streamlit configuration
│
├── utils/                          # Runtime config & structured logging utilities
│   ├── __init__.py
│   └── config.py                   # .env loader, get_logger(), get_runtime_config()
│
├── data/                           # Relational SQLite database & CSV demonstration datasets
│   ├── facilityops_maintenance.db  # SQLite database (14 tables, relational FKs, indexes)
│   ├── ai4i2020.csv                # UCI AI4I 2020 predictive maintenance benchmark dataset
│   ├── predictive_maintenance_data.csv # 14-day simulated sensor telemetry
│   ├── sample_energy_data.csv      # Milestone 1 energy & water utility dataset
│   ├── sample_occupancy_data.csv   # Milestone 3 hourly zone occupancy dataset
│   └── sample_access_events.csv    # Milestone 3 physical access control events dataset
│
├── database/                       # Database initialization, schemas & connection factories
│   ├── __init__.py
│   └── database.py                 # 14-table SQLite creation, indexes & seeders
│
├── docs/                           # Technical documentation & architecture specifications
│   ├── MILESTONE_2_DOCUMENTATION.md # Technical documentation for Milestone 2
│   ├── MILESTONE_3_DOCUMENTATION.md # Technical documentation for Milestone 3
│   ├── MILESTONE_4_DOCUMENTATION.md # Technical documentation for Milestone 4
│   └── SYSTEM_ARCHITECTURE.md      # 4-layer architecture, Mermaid diagrams & 14-table schemas
│
├── models/                         # Serialized pre-trained machine learning artifacts
│   ├── ai4i_rf_model.joblib        # Scikit-learn Random Forest model (98.85% accuracy)
│   └── ai4i_metrics.json           # Serialized evaluation metrics & confusion matrix
│
├── modules/                        # Business logic, analytics, 5 AI agents & orchestrator
│   ├── energy_agent.py             # Milestone 1 reusable Energy Agent + Isolation Forest
│   ├── asset_management.py         # Equipment inventory CRUD & query helpers
│   ├── data_loader.py              # Sensor telemetry generator & SQLite ingester
│   ├── data_validation.py          # Telemetry boundary & schema validation engine
│   ├── equipment_health.py         # Deterministic health scoring engine (0-100)
│   ├── failure_prediction.py       # ML risk scoring & AI4I inference engine
│   ├── fault_diagnosis.py          # Fault Detection & Diagnosis (FDD) physics matcher
│   ├── maintenance_agent.py        # Explainable Maintenance AI Agent & offline Q&A
│   ├── work_order_manager.py       # Maintenance ticketing lifecycle engine
│   ├── alert_manager.py            # Equipment threshold alarms manager
│   ├── energy_integration.py       # 4-Quadrant Cross-Milestone Intelligence Bridge
│   ├── occupancy_validation.py     # Milestone 3 occupancy & access event validator
│   ├── occupancy_data_loader.py    # Milestone 3 14-day occupancy & access telemetry loader
│   ├── occupancy_analytics.py      # Milestone 3 space utilization & diurnal curves engine
│   ├── occupancy_agent.py          # Milestone 3 Explainable Occupancy AI Agent & Q&A
│   ├── access_monitoring.py        # Milestone 3 7-Rule physical security engine
│   ├── security_agent.py           # Milestone 3 Explainable Security AI Agent & Q&A
│   ├── security_alert_manager.py   # Milestone 3 security incident lifecycle state machine
│   ├── cost_optimization.py        # Milestone 4 Cost Optimization Agent, tariffs & ROI
│   └── cross_agent_orchestrator.py # Milestone 4 Central 5-Agent Orchestrator & 5 scenarios
│
├── reports/                        # ReportLab PDF generator & CSV export engines
│   └── report_generator.py         # 7 Facility Intelligence PDFs + M2/M3 PDFs + CSV exporters
│
├── tests/                          # 76 automated unit and integration tests
│   ├── test_assets.py              # Asset CRUD & stats tests
│   ├── test_data_validation.py     # Telemetry validation & bounds tests
│   ├── test_equipment_health.py    # Health score deduction & ISO baselines tests
│   ├── test_failure_prediction.py  # ML inference & AI4I metrics tests
│   ├── test_fault_diagnosis.py     # FDD signature matching tests
│   ├── test_maintenance_agent.py   # Maintenance agent recommendations & Q&A tests
│   ├── test_work_orders.py         # Work order lifecycle & alert tests
│   ├── test_occupancy_validation.py # Occupancy schema & privacy/pseudonymity tests
│   ├── test_occupancy_analytics.py  # Headcount snapshot, diurnal & breach tests
│   ├── test_occupancy_agent.py     # Occupancy agent recommendations & Q&A tests
│   ├── test_access_monitoring.py   # 7 Security rules & throughput summary tests
│   ├── test_security_agent.py      # Security threat synthesis & Q&A tests
│   ├── test_security_alerts.py     # 5-stage security alert lifecycle tests
│   ├── test_milestone3_integration.py # M3 PDF generation, CSV exports & integration tests
│   ├── test_cost_optimization.py   # Milestone 4 tariff, cost, payback & agent ROI tests
│   └── test_milestone4_orchestration_and_reports.py # Milestone 4 orchestration, failure isolation & 7 PDF tests
│
└── views/                          # Streamlit modular presentation components
    ├── executive_dashboard_view.py # Milestone 4 Executive Dashboard (10 KPIs & 6 sections)
    ├── cost_optimization_view.py   # Milestone 4 Cost Optimization & Tariff Configurator
    ├── cross_agent_view.py         # Milestone 4 Cross-Agent Orchestrator Hub
    ├── facility_reports_view.py    # Milestone 4 7-PDF Reporting & CSV Hub
    ├── system_admin_view.py        # Milestone 4 System Administration & Deployment Diagnostics
    ├── maintenance_overview_view.py # Milestone 2 Overview dashboard
    ├── asset_management_view.py     # Milestone 2 Asset inventory & technical details
    ├── sensor_monitoring_view.py    # Milestone 2 Sensor telemetry & CSV upload
    ├── equipment_health_view.py     # Milestone 2 Health calculator & deductions
    ├── failure_prediction_view.py   # Milestone 2 ML benchmark evaluation & risk tiers
    ├── fault_diagnosis_view.py      # Milestone 2 FDD diagnoses & work order triggers
    ├── maintenance_agent_view.py    # Milestone 2 Maintenance Agent & Q&A
    ├── work_orders_view.py          # Milestone 2 Work order management & lifecycle
    ├── alerts_view.py               # Milestone 2 Maintenance alerts & notifications
    ├── reports_view.py              # Milestone 2 Executive reports & CSV downloads
    ├── occupancy_overview_view.py   # Milestone 3 Occupancy overview & zone KPIs
    ├── occupancy_analytics_view.py  # Milestone 3 Diurnal curves & capacity monitoring
    ├── occupancy_agent_view.py      # Milestone 3 Occupancy Agent & Q&A
    ├── access_monitoring_view.py    # Milestone 3 Live access logs & door sensor feeds
    ├── security_alerts_view.py      # Milestone 3 Security alerts & incident triage
    ├── security_agent_view.py       # Milestone 3 Security Agent & Q&A
    ├── security_reports_view.py     # Milestone 3 Security PDF reports & CSV exports
    └── cross_milestone_view.py      # 4-Quadrant Unified Cross-Milestone Intelligence Matrix
```

---

## ⚖️ Scientific Integrity & Privacy by Design

### Scientific Integrity:
1. **Simulation Transparency:** All campus telemetry readings (energy, machinery sensors, occupancy counts, and card swipe events) are realistically simulated demonstration data reflecting typical commercial campus profiles. They are not captured directly from live physical Infosys building automation hardware.
2. **Benchmark Grounding:** ML failure prediction models are rigorously evaluated against the published **UCI AI4I 2020** dataset. Physical campus machinery mapping uses physics-grounded threshold mappings.
3. **No Fabricated Confirmations:** Algorithmic fault detections are categorized as *"Suspected Faults (requires field validation)"* and security events as *"Suspicious access events - requires security investigation"* to maintain engineering credibility.

### Privacy by Design:
1. **Pseudonymous Credentials:** Card access logs strictly utilize pseudonymous credential references (`USER-XXXX`, `CONT-XXXX`, `SEC-XXXX`, `VIS-XXXX`).
2. **Zero PII Collection:** The platform enforces strict automated rejection of email addresses, phone numbers, passwords, biometric records, or real personal identities.
3. **Audit Compliance:** All security alert transitions and investigation notes record officer timestamps to ensure tamper-proof enterprise auditability.
