# Milestone 4: Cost Optimization & Enterprise Deployment
## Agentic FacilityOps AI Platform (Weeks 7–8)

### 1. Overview & Objectives
Milestone 4 completes the **Agentic FacilityOps AI Platform** by unifying **Energy Intelligence (M1)**, **Predictive Maintenance (M2)**, and **Occupancy & Physical Security Intelligence (M3)** under:
1. A configurable **Cost Optimization Agent** quantifying ROI, payback periods, and operating cost savings.
2. A **Central Cross-Agent Orchestrator** coordinating all 5 intelligence agents with failure isolation and 5 cross-domain reasoning scenarios.
3. An enterprise **Executive Dashboard** featuring 10 KPI cards, multi-domain filters, and 6 analytical sections.
4. A centralized **Facility Intelligence Reporting Engine** producing 7 branded ReportLab PDF reports with headers, footers, page numbers, and embedded vector bar charts.
5. **Enterprise Deployment Readiness** featuring `.env.example`, `.streamlit/config.toml`, `Dockerfile`, `.dockerignore`, structured logging, and SQLite persistence extensions.

---

### 2. SQLite Database Extensions (Tables 11–14)
All existing Milestone 1–3 tables (`assets`, `sensor_readings`, `failure_predictions`, `work_orders`, `alerts`, `maintenance_history`, `occupancy_readings`, `access_events`, `security_alerts`, `security_investigations`) remain untouched and preserved.

Milestone 4 adds four backward-compatible tables in `data/facilityops_maintenance.db`:
- `financial_assumptions`: Singleton configurable tariff & parameter table (`electricity_tariff_inr`, `water_tariff_per_kl_inr`, `preventive_maintenance_cost_inr`, `emergency_breakdown_cost_inr`, `security_monitoring_hourly_cost_inr`, `work_start_hour`, `work_end_hour`, `hvac_setback_savings_pct`, `after_hours_lighting_waste_pct`, `updated_at`).
- `cost_recommendations`: Persistent optimization recommendations (`recommendation_id`, `affected_target`, `domain`, `problem_identified`, `supporting_evidence`, `recommended_action`, `estimated_implementation_cost`, `estimated_monthly_savings`, `estimated_annual_savings`, `estimated_payback_months`, `priority`, `confidence_level`, `assumptions_used`, `status`, `is_simulated_estimate`).
- `orchestration_runs`: Persistent cross-agent execution audit trail (`run_id`, `timestamp`, `overall_status`, `agents_executed`, `total_findings`, `cross_domain_correlations`, `estimated_monthly_savings`, `estimated_annual_savings`, `summary_json`).
- `executive_reports`: Generated PDF report metadata log (`report_id`, `report_type`, `building_filter`, `domain_filter`, `priority_filter`, `date_range`, `file_size_bytes`, `generated_at`, `generated_by`).

---

### 3. Five Coordinated Agents & Cross-Domain Scenarios
`CrossAgentOrchestrator` (`modules/cross_agent_orchestrator.py`) invokes:
1. `EnergyAgent` (`modules/energy_agent.py`)
2. `Maintenance Agent` (`modules/maintenance_agent.py`)
3. `OccupancyAgent` (`modules/occupancy_agent.py`)
4. `SecurityAgent` (`modules/security_agent.py`)
5. `CostOptimizationAgent` (`modules/cost_optimization.py`)

Each agent runs inside `_safe_run_agent(...)` so a failure in any single agent marks only that agent `Failed` while preserving results from the remaining agents. Normalized findings adhere to a common schema (`finding_id`, `source_agent`, `related_domains`, `building_or_asset`, `timestamp`, `severity`, `evidence`, `recommended_action`, `estimated_financial_impact_inr`, `status`).

Five deterministic scenarios run automatically:
- **Scenario 1 (Energy + Maintenance):** Links abnormal HVAC/pump electrical draw to equipment health, failure risk, and FDD suspected faults.
- **Scenario 2 (Energy + Occupancy):** Links off-hours / underutilized floor occupancy to avoidable HVAC & lighting power expenditure.
- **Scenario 3 (Maintenance + Occupancy):** Elevates asset repair priority when degraded equipment serves high-headcount spaces.
- **Scenario 4 (Security + Occupancy):** Correlates restricted-zone access events with occupancy telemetry and strictly recommends human verification (no automated accusations).
- **Scenario 5 (All Domains Summary):** Synthesizes OpEx, equipment health, utilization, security posture, and total estimated savings.

---

### 4. Scientific Integrity & Limitations
- All utility readings, machinery sensors, occupancy telemetry, and physical access events are **simulated demonstration data** rather than live Infosys BMS/PACS streams.
- All financial figures, breakdown avoidance calculations, and payback months are explicitly labeled **ESTIMATED / SIMULATED** projections derived from user-configurable tariff assumptions.
- Ephemeral container hosts reset local SQLite files unless a persistent volume is mounted to `/app/data` (or `FACILITYOPS_DB_PATH` points to persistent storage).
