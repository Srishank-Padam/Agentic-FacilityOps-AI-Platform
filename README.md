<div align="center">

# 🏢 Agentic FacilityOps AI Platform

**Unified intelligence for smart-campus energy, predictive maintenance, occupancy, physical security and cost optimization.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![SQLite](https://img.shields.io/badge/DB-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?style=flat-square&logo=docker&logoColor=white)](#docker)
[![Tests](https://img.shields.io/badge/tests-76%20passing-10B981?style=flat-square&logo=pytest&logoColor=white)](#testing)
![Status](https://img.shields.io/badge/status-prototype-blue?style=flat-square)
![Data](https://img.shields.io/badge/data-simulated-lightgrey?style=flat-square)

[Overview](#overview) · [Features](#features) · [Architecture](#architecture) · [Quick start](#quick-start) · [Docker](#docker) · [Testing](#testing) · [Project structure](#project-structure) · [Roadmap](#roadmap)

</div>

---

## Table of contents

- [Overview](#overview)
- [Platform snapshot](#platform-snapshot)
- [Features](#features)
- [Architecture](#architecture)
- [Quick start](#quick-start)
- [Docker](#docker)
- [Configuration](#configuration)
- [The nine modules](#the-nine-modules)
- [Testing](#testing)
- [Project structure](#project-structure)
- [Responsible AI and privacy](#responsible-ai-and-privacy)
- [Limitations](#limitations)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Overview

Large office campuses run mission-critical HVAC chillers, pumps, generators, elevators and air handling units while hosting thousands of people a day. The software that manages them usually sits in separate silos, so problems that cause one another are never seen together.

**Agentic FacilityOps AI Platform** is a four-milestone prototype, modeled on a multi-tower Infosys campus (Towers A and B and the Training Centre). It brings five explainable, rule-based agents, machine-learning failure prediction, privacy-preserving access monitoring and financial ROI modeling into a single nine-module Streamlit application.

| Legacy problem | How the platform responds |
| :--- | :--- |
| BMS, CMMS, space planning and access control run in isolated tools. | A central **cross-agent orchestrator** coordinates five domain agents and normalizes their findings. |
| Equipment fails unexpectedly, causing emergency callouts and disruption. | A deterministic **health score (0–100)**, physics-based fault diagnosis and a Random Forest failure classifier. |
| HVAC and lighting run on static schedules and condition empty wings. | **Occupancy-linked cost optimization** estimates savings and payback. |
| Raw badge and door logs create alert fatigue and privacy risk. | A **seven-rule security engine** with pseudonymous IDs and a human-in-the-loop audit trail. |

> [!IMPORTANT]
> Campus telemetry (energy, machinery sensors, occupancy and access events) uses **simulated demonstration data**, not live Infosys BMS or PACS feeds. All financial figures and payback timelines are **ESTIMATED / SIMULATED** projections under configurable tariff assumptions.

---

## Platform snapshot

Verified baseline figures from the simulated campus dataset and default tariff configuration (`₹8.50/kWh`, `₹65.00/kL`, `08:00–19:00` operating window):

| Domain | Scope & verified metrics |
| :--- | :--- |
| **Energy (Milestone 1)** | `87,965.6 kWh` across `2,160` simulated hourly logs (`Infosys Tower A`, `Infosys Tower B`, `Infosys Training Centre`) with Isolation Forest anomaly detection |
| **Maintenance (Milestone 2)** | `10` monitored campus assets • `87.1 / 100` average fleet health • UCI AI4I 2020 Random Forest (`98.85%` accuracy, `0.976` ROC-AUC) |
| **Occupancy (Milestone 3)** | `16` campus zones • `2,058` rated seats • `63.3%` active weekday occupancy (`1,303` occupants) vs. `~5.4%` weekend baseline |
| **Physical security (Milestone 3)** | `13` access points • `7` deterministic security rules • `12` active alerts (`1` critical) • 5-stage investigation audit trail |
| **Cost & ROI (Milestone 4)** | `₹861,693/mo` est. baseline OpEx • `₹133,020/mo` (`₹1,596,241/yr`) est. savings across `9` prioritized recommendations |
| **Reporting & QA** | `7` branded ReportLab PDF reports • `14` SQLite tables • `9` Streamlit modules • `76 / 76` pytest checks passing |

---

## Features

### Milestone 1 — Energy intelligence and monitoring
- Tracks electricity (`kWh`), water (`liters`), ambient temperature (`°C`) and floor occupancy across campus buildings.
- Computes diurnal hourly profiles, daily cumulative trends and building-level intensity benchmarks.
- Flags unusual after-hours or off-nominal usage with an unsupervised **Isolation Forest** model (`contamination` configurable in UI).
- Generates rule-based energy recommendations and supports custom utility CSV uploads and processed CSV exports.

### Milestone 2 — Predictive maintenance and equipment health
- **Asset registry & telemetry:** Full CRUD asset management and multi-sensor monitoring (temperature, vibration, pressure, current, voltage, RPM, operating hours, energy) backed by SQLite and boundary validation.
- **Deterministic health scoring (`0–100`):** Applies ISO-10816 vibration and thermal penalty deductions, classifying assets as `Healthy` (`90–100`), `Good` (`75–89`), `Warning` (`50–74`) or `Critical` (`0–49`).
- **Failure prediction:** Pre-trained Scikit-learn Random Forest classifier on the public **UCI AI4I 2020** dataset (`10,000` records, 80/20 stratified split) achieving `98.85%` accuracy, `89.47%` precision, `75.00%` recall, `81.60%` F1-score and `0.976` ROC-AUC.
- **Fault detection and diagnosis (FDD):** Matches multi-sensor signatures (such as compressor bearing wear on `HVAC-002` and suction cavitation on `PUMP-002`), labeled strictly as *Suspected Faults (requires field validation)*.
- **Work orders & alerts:** Offline Maintenance AI Agent with Q&A, threshold alarms and 1-click work order lifecycle (`Open` → `Assigned` → `In Progress` → `Completed`).

### Milestone 3 — Occupancy and physical security intelligence
- **Diurnal occupancy & space utilization:** Tracks weekday arrival surges (`08:30`), lunch peaks (`12:00–14:00`), underutilized wings (`<25%`) and safety capacity breaches (`>100%`).
- **Explainable Occupancy Agent:** Prescribes staggered lunch schedules, workstation wing consolidation and empty-zone HVAC setbacks (`+2.5°C`), alongside deterministic Q&A.
- **Seven physical security rules:** Detects repeated denied attempts (`≥ 3` in 15 min), after-hours sensitive area access (`20:00–06:00` or weekends), unauthorized restricted-zone attempts, forced-open perimeter doors, door held open (`> 60s`), zone capacity breaches and impossible travel velocity (`< 5 min` across buildings).
- **Security alert lifecycle:** 5-stage state machine (`New` → `Acknowledged` → `Under Investigation` → `Resolved` → `Escalated`) with officer assignment and an immutable `security_investigations` audit log.

### Milestone 4 — Cost optimization, cross-agent orchestration and reporting
- **Cost Optimization Agent (`modules/cost_optimization.py`):** Uses SQLite-persisted tariffs (`financial_assumptions`) to estimate monthly/annual savings, implementation cost and simple payback months across energy, preventive vs. emergency breakdown avoidance, occupancy setbacks and cross-domain opportunities.
- **Executive Dashboard (`views/executive_dashboard_view.py`):** Consolidates 10 KPIs, dynamic Building / Date Range / Domain filters and 6 analytical sections.
- **Central Cross-Agent Orchestrator (`modules/cross_agent_orchestrator.py`):** Executes all five domain agents via `_safe_run_agent()` for fault isolation and runs 5 deterministic cross-domain scenarios:
  1. **Energy + Maintenance:** Links abnormal HVAC/pump power draw to mechanical wear (`HVAC-002` repair saves est. `₹33,660/mo`).
  2. **Energy + Occupancy:** Links low-occupancy/weekend wings to avoidable HVAC conditioning waste (setbacks save est. `₹36,000/mo`).
  3. **Maintenance + Occupancy:** Escalates `PUMP-002` repair priority because it serves `200+` occupants in the Central Cafeteria.
  4. **Security + Occupancy:** Cross-checks restricted-zone access events against zone headcounts and triggers human verification.
  5. **All-Domains Summary:** Synthesizes campus OpEx, equipment reliability, space utilization, security posture and total estimated savings.
- **Seven branded PDF reports (`reports/report_generator.py`):** Filterable by Building, Domain, Priority and Date Range with headers, footers, `Page X of Y` numbering, tables and embedded ReportLab vector bar charts:
  - `Executive Facility Intelligence Report`
  - `Energy Cost Optimization Report`
  - `Predictive Maintenance and Asset Health Report`
  - `Occupancy Optimization Report`
  - `Physical Security Intelligence Report`
  - `Cross-Agent Intelligence Report`
  - `Cost Savings and ROI Report`

---

## Architecture

```mermaid
flowchart TD
    subgraph UI_Layer ["Presentation Layer (Streamlit 9-Module Shell)"]
        EXEC_UI["📊 Executive Dashboard"]
        M1_UI["⚡ Energy Intelligence"]
        M2_UI["🛠️ Predictive Maintenance (10 Tabs)"]
        M3_UI["👥 Occupancy & 🛡️ Security"]
        COST_UI["💰 Cost Optimization"]
        ORCH_UI["🧠 Cross-Agent Intelligence"]
        RPT_UI["📄 Facility Intelligence Reports"]
        ADM_UI["⚙️ System Administration"]
    end

    subgraph Core_Engine ["Intelligence Layer (5 Agents + ML & Rule Engines)"]
        EngAgent["Energy Agent + Isolation Forest"]
        MaintAgent["Maintenance Agent + Health (0–100) + RF + FDD"]
        OccAgent["Occupancy Agent + Diurnal Analytics"]
        SecAgent["Security Agent + 7 Access Rules"]
        CostAgent["Cost Optimization Agent"]
        Orchestrator["Central Cross-Agent Orchestrator (5 Scenarios)"]
    end

    subgraph Data_Pipeline ["Validation & Config Layer"]
        Val["Schema, Bounds, Deduplication & Pseudonymity Validators"]
        Cfg["Environment Config (.env) & Logging"]
    end

    subgraph Persistence ["Persistence Layer"]
        DB[("SQLite: facilityops_maintenance.db (14 Tables)")]
        ModelsDir[("Serialized Model: ai4i_rf_model.joblib")]
        CSV_Data[("Simulated Campus & UCI AI4I Datasets")]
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

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Language** | Python 3.11+ | Application runtime and analytical backend |
| **Frontend** | Streamlit, Plotly | 9-module dark-slate web interface and interactive charts |
| **ML & Data** | Scikit-learn, Pandas, NumPy, Joblib | Random Forest failure prediction, Isolation Forest anomaly detection, telemetry prep |
| **Database** | SQLite (`data/facilityops_maintenance.db`) | 14 relational tables with foreign keys, indexes and configurable timeout |
| **Reporting** | ReportLab | 7 branded PDF intelligence reports and CSV dataset exports |
| **Testing** | Pytest | 76 automated unit and integration tests across Milestones 1–4 |

Additional technical specifications are available in [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md), [docs/MILESTONE_2_DOCUMENTATION.md](docs/MILESTONE_2_DOCUMENTATION.md), [docs/MILESTONE_3_DOCUMENTATION.md](docs/MILESTONE_3_DOCUMENTATION.md), [docs/MILESTONE_4_DOCUMENTATION.md](docs/MILESTONE_4_DOCUMENTATION.md) and [DEMO_GUIDE.md](DEMO_GUIDE.md).

---

## Quick start

```powershell
# 1. Navigate to the project directory
cd "Agentic FacilityOps AI Platform"

# 2. Activate the virtual environment (or create one with: python -m venv venv)
.\venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate         # Linux / macOS

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the Streamlit application
streamlit run app.py
```

Open **`http://localhost:8501`** in your browser.

---

## Docker

Build and run the container with a persistent volume mounted to `/app/data` so SQLite changes survive restarts:

```bash
docker build -t facilityops-ai:latest .
docker run -d -p 8501:8501 -v facilityops_data:/app/data --name facilityops facilityops-ai:latest
```

The `Dockerfile` exposes port `8501` and configures a container `HEALTHCHECK` against `http://localhost:8501/_stcore/health`.

---

## Configuration

Copy `.env.example` to `.env` for local environment overrides (never commit secrets):

```powershell
copy .env.example .env             # Windows
# cp .env.example .env             # Linux / macOS
```

Key environment variables handled by [utils/config.py](utils/config.py):
- `FACILITYOPS_ENV`: Runtime mode (`development`, `staging`, `production-demo`).
- `FACILITYOPS_LOG_LEVEL`: Python logging verbosity (`INFO` by default).
- `FACILITYOPS_CAMPUS_NAME`: Display campus label.
- `FACILITYOPS_DB_PATH`: Override SQLite database path (recommended when mounting `/app/data` in Docker/cloud).
- `FACILITYOPS_LLM_PROVIDER`, `OPENAI_API_KEY`, `GEMINI_API_KEY`: Optional future LLM hooks; left blank by default so the platform runs 100% offline using deterministic rule engines.

UI theme and server defaults live in [.streamlit/config.toml](.streamlit/config.toml).

---

## The nine modules

Accessible from the Streamlit sidebar in [app.py](app.py):

1. `📊 Executive Dashboard` — Consolidated 10 KPIs, financial overview and 4-domain insights.
2. `⚡ Energy Intelligence` — Milestone 1 utility monitoring, diurnal trends and Isolation Forest anomalies.
3. `🛠️ Predictive Maintenance` — Milestone 2 10-tab workspace (overview, assets, sensors, health, ML risk, FDD, agent, work orders, alerts, reports).
4. `👥 Occupancy Intelligence` — Milestone 3 zone headcounts, diurnal curves and Space Optimization Agent.
5. `🛡️ Physical Security` — Milestone 3 live access logs, 7 security rules, incident audit workflow and Security Agent.
6. `💰 Cost Optimization` — Milestone 4 configurable tariffs, ROI scatter matrix and prioritized cost recommendations.
7. `🧠 Cross-Agent Intelligence` — Milestone 4 Central 5-Agent Orchestrator and 4-Quadrant Domain Bridge.
8. `📄 Facility Intelligence Reports` — Milestone 4 7-template PDF generator, report history and CSV exports.
9. `⚙️ System Administration` — Milestone 4 14-table SQLite health diagnostics, runtime config and deployment advisory.

---

## Testing

Run the complete test suite across Milestones 1–4:

```powershell
.\venv\Scripts\python.exe -m pytest -v
```

| Test suite scope | Covered files | Result |
| :--- | :--- | :---: |
| **Milestones 1 & 2 (`28` tests)** | `test_assets.py`, `test_data_validation.py`, `test_equipment_health.py`, `test_failure_prediction.py`, `test_fault_diagnosis.py`, `test_maintenance_agent.py`, `test_work_orders.py` | Passed |
| **Milestone 3 (`29` tests)** | `test_occupancy_validation.py`, `test_occupancy_analytics.py`, `test_occupancy_agent.py`, `test_access_monitoring.py`, `test_security_agent.py`, `test_security_alerts.py`, `test_milestone3_integration.py` | Passed |
| **Milestone 4 (`19` tests)** | `test_cost_optimization.py`, `test_milestone4_orchestration_and_reports.py` (orchestration, agent failure isolation, 5 scenarios, all 7 PDFs & CSVs) | Passed |
| **Total** | **`76 passed in 36.39s` (`0` failed)** | ✅ |

---

## Project structure

```text
Agentic FacilityOps AI Platform/
├── app.py                                  # Streamlit 9-module enterprise shell & router
├── requirements.txt                        # Pinned Python dependencies
├── DEMO_GUIDE.md                           # Step-by-step mentor walkthrough guide
├── Dockerfile                              # Container build with /_stcore/health check
├── .dockerignore                           # Docker build exclusions
├── .env.example                            # Environment configuration template
├── .streamlit/config.toml                  # Streamlit dark-slate theme & server config
├── utils/
│   └── config.py                           # .env loader, structured logging & runtime config
├── database/
│   └── database.py                         # 14-table SQLite schema, indexes & seeders
├── data/
│   ├── facilityops_maintenance.db          # Persistent SQLite database (14 tables)
│   ├── ai4i2020.csv                        # UCI AI4I 2020 benchmark dataset
│   ├── predictive_maintenance_data.csv     # 14-day simulated machinery sensor telemetry
│   ├── sample_energy_data.csv              # Simulated energy & water utility dataset
│   ├── sample_occupancy_data.csv           # Simulated hourly zone occupancy dataset
│   └── sample_access_events.csv            # Simulated pseudonymous access control events
├── models/
│   ├── ai4i_rf_model.joblib                # Pre-trained Random Forest failure classifier
│   └── ai4i_metrics.json                   # Serialized evaluation metrics & confusion matrix
├── modules/
│   ├── energy_agent.py                     # Reusable Energy Agent + Isolation Forest
│   ├── asset_management.py                 # Equipment registry CRUD
│   ├── data_loader.py                      # Telemetry generator & SQLite loader
│   ├── data_validation.py                  # Sensor schema & boundary validator
│   ├── equipment_health.py                 # Deterministic health scoring engine (0–100)
│   ├── failure_prediction.py               # ML failure risk inference engine
│   ├── fault_diagnosis.py                  # Physics-based Fault Detection & Diagnosis (FDD)
│   ├── maintenance_agent.py                # Explainable Maintenance AI Agent & Q&A
│   ├── work_order_manager.py               # Work order lifecycle manager
│   ├── alert_manager.py                    # Equipment threshold alarm manager
│   ├── energy_integration.py               # 4-Quadrant Cross-Milestone Intelligence Bridge
│   ├── occupancy_validation.py             # Occupancy & access pseudonymity validator
│   ├── occupancy_data_loader.py            # Occupancy & access telemetry loader
│   ├── occupancy_analytics.py              # Space utilization & diurnal curve engine
│   ├── occupancy_agent.py                  # Explainable Occupancy AI Agent & Q&A
│   ├── access_monitoring.py                # 7-Rule physical security evaluation engine
│   ├── security_agent.py                   # Explainable Security AI Agent & Q&A
│   ├── security_alert_manager.py           # 5-stage security incident lifecycle & audit trail
│   ├── cost_optimization.py                # Configurable Cost Optimization Agent & ROI engine
│   └── cross_agent_orchestrator.py         # Central 5-Agent Orchestrator & 5 scenarios
├── reports/
│   └── report_generator.py                 # 7 Facility Intelligence PDFs & CSV exporters
├── scripts/
│   └── setup_predictive_maintenance.py     # Benchmark model training & setup script
├── tests/                                  # 76 automated unit & integration tests (M1–M4)
└── views/                                  # 23 modular Streamlit presentation views
```

---

## Responsible AI and privacy

- **Benchmark transparency:** ML failure prediction metrics are evaluated strictly against the public UCI AI4I 2020 dataset; campus equipment diagnoses are computed using deterministic physical thresholds.
- **Human-in-the-loop framing:** Equipment faults are surfaced as *"Suspected Faults (requires field validation)"* and security findings are framed as *"Suspicious access event - requires security investigation"* without automated accusations.
- **Strict pseudonymity & zero PII:** Access control ingestion accepts only pseudonymous credential tags (`USER-XXXX`, `CONT-XXXX`, `SEC-XXXX`, `VIS-XXXX`) and rejects emails, phone numbers, passwords or biometric identifiers.
- **Immutable incident audit trail:** Security status transitions and officer notes are logged chronologically with timestamps in `security_investigations`.

---

## Limitations

- **Simulated campus data:** Energy logs, machinery telemetry, occupancy counts and card access feeds are demonstration datasets rather than live physical BMS, CMMS or PACS hardware streams.
- **Estimated financial projections:** Operating cost baselines, avoided breakdown savings and payback periods depend on user-configured tariff assumptions and should not be treated as audited accounting figures.
- **Ephemeral SQLite persistence:** On container hosts without an attached persistent volume (such as `/app/data`), local SQLite resets to its initial seeded state on restart; production multi-instance deployments should use a persistent disk or migrate to managed PostgreSQL.

---

## Roadmap

- **Live IoT & BMS connectors:** Integrate BACnet/Modbus/MQTT streams for real-time HVAC, pump and sub-meter telemetry.
- **Enterprise database & auth:** Migrate SQLite persistence to managed PostgreSQL with role-based access control (RBAC).
- **CMMS & ERP sync:** Connect work order dispatch and utility tariff feeds directly to enterprise maintenance and billing systems.
- **Optional LLM narrative synthesis:** Enable optional cloud or local LLM executive summaries via environment configuration while retaining deterministic rule validation.

---

## Contributing

1. Fork the repository and create a feature branch (`git checkout -b feature/your-feature`).
2. Keep business logic modular under `modules/`, presentation views under `views/` and tests under `tests/`.
3. Ensure the full test suite passes (`.\venv\Scripts\python.exe -m pytest -v`) before opening a pull request.

---

## License

No license file is currently included in this repository. Add a `LICENSE` file (such as MIT or Apache-2.0) before public or commercial distribution.

---

## Acknowledgements

- **UCI Machine Learning Repository** for the [AI4I 2020 Predictive Maintenance Dataset](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset) used to benchmark the Random Forest failure classifier.
- **Infosys Smart Campus** domain scenario framing used to model realistic multi-tower corporate facility operations.
- Open-source maintainers of **Streamlit**, **Scikit-learn**, **Plotly**, **Pandas**, **ReportLab** and **Pytest**.
