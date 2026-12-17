# Mentor Demonstration Guide (6-Minute Walkthrough)
## Agentic FacilityOps AI Platform — Milestones 1, 2, and 3

This walkthrough demonstrates the end-to-end capabilities of the **Agentic FacilityOps AI Platform**, highlighting seamless integration between **Milestone 1 (Energy Intelligence)**, **Milestone 2 (Predictive Maintenance)**, and **Milestone 3 (Occupancy & Security Intelligence)**.

---

### Step-by-Step 6-Minute Demo Sequence

#### Minute 0:00 – 1:00 | Platform Architecture & Milestone 1 Verification
1. **Launch Application:**
   ```bash
   streamlit run app.py
   ```
2. **Demonstrate Milestone 1 Retention:**
   - In the sidebar, select **`⚡ Milestone 1: Energy Intelligence`**.
   - Show the Overview KPI cards (Total electricity, water, hourly usage).
   - Click on the **`Anomaly Detection`** tab: point out the Isolation Forest detector flagging after-hours anomalies.
   - Click on the **`AI Energy Agent`** tab: show explainable energy-saving recommendations.
   - *Presenter Note:* *"Notice that Milestone 1 remains 100% intact, fully functional, and shares the same design language."*

---

#### Minute 1:00 – 2:30 | Milestone 2: Predictive Maintenance & Equipment Health
1. **Switch to Milestone 2:**
   - In the sidebar, select **`🛠️ Milestone 2: Predictive Maintenance`**.
   - Point out that just like Milestone 1, all 10 Predictive Maintenance pages are organized as **clean horizontal tabs across the top** (`Overview | Asset Management | Sensor Monitoring | Equipment Health | Failure Prediction | Fault Diagnosis | AI Maintenance Agent | Work Orders | Alerts & Notifications | Reports`).
2. **Review Asset Health & ML Risk:**
   - Show `HVAC-002` health score (48.5/100, Critical) with mathematical engineering deductions.
   - Show the **Random Forest failure model** trained on UCI AI4I 2020 (98.85% test accuracy).
   - Show the **Maintenance AI Agent** generating work orders with zero external API dependencies.

---

#### Minute 2:30 – 4:30 | Milestone 3: Occupancy & Physical Security Intelligence
1. **Switch to Milestone 3:**
   - In the sidebar, select **`🛡️ Milestone 3: Occupancy & Security Intelligence`**.
   - Point out the **7 dedicated horizontal navigation tabs** placed cleanly across the top:
     `Occupancy Overview | Occupancy Analytics | Occupancy Agent | Access Monitoring | Security Alerts | Security Agent | Security Reports`
2. **Tab 1: Occupancy Overview:**
   - Review the classy high-contrast KPI cards: Campus Occupancy (1,480+ headcount), Campus Utilization %, Available Seats, Capacity Alerts, and Active Security Alarms.
   - Show the **Building Headcount vs Rated Capacity** bar chart and the **Real-Time Zone Telemetry Table** with visual utilization progress bars.
3. **Tab 2: Occupancy Analytics:**
   - Point out the **Diurnal Hourly Curve**: show the arrival surge at 08:30, cafeteria peak at 12:30–14:00, and evening taper after 18:00.
   - Show the **Capacity Monitoring & Breaches** sub-tab: note the historical cafeteria overcrowding breach (105% capacity) during lunch rush.
4. **Tab 3: Occupancy AI Agent:**
   - Point out the explainable recommendations:
     - *Mitigate Peak Congestion in Central Cafeteria* (staggered 30-min lunch schedule).
     - *Consolidate Workstations in Tower A Floor 1* (underutilized wing).
     - *Automate Smart HVAC Setback* (saves ~180 kWh/day).
   - In **Ask the Occupancy Agent**, click prompt: **Which zones are overcrowded?**
   - Point out the instant, data-backed natural language response.
5. **Tab 4: Access Control Monitoring:**
   - Show the live access event stream with pseudonymous credential tags (`USER-1042`, `CONT-8024`, `VIS-9003`).
   - Highlight the **Door Contact Sensor States** pie chart showing Normal, Door Held Open, and Forced Open states.
6. **Tab 5: Security Alerts & Lifecycle Management:**
   - Show the active security incidents queue:
     - `ALT-SEC-2026-001` (Critical: Forced Open Door at Tower A Emergency Exit).
     - `ALT-SEC-2026-002` (High: Repeated Denied Swipes at Tier-3 Server Room).
   - Demonstrate the alert lifecycle: select `ALT-SEC-2026-001`, change status from `Under Investigation` to `Resolved`, enter officer notes, and demonstrate the append to the **Investigation Audit Trail**.
7. **Tab 6: Security AI Agent:**
   - Point out the responsible AI banner: all findings are objectively classified as *"Suspicious access event - requires security investigation"*.
   - In **Ask the Security Agent**, click prompt: **Were there any forced door events?**
   - Review the evidence-grounded response citing sensor timestamps and camera IDs.

---

#### Minute 4:30 – 5:30 | Cross-Milestone Unified Facility Matrix
1. **Switch to Unified Facility Intelligence:**
   - In the sidebar, select **`🔗 Unified Facility Intelligence`**.
   - Show the **4-Quadrant Unified Operations Matrix**:
     - *Quadrant 1 (Energy):* Power & water anomalies.
     - *Quadrant 2 (Maintenance):* Mechanical vibration & bearing drag.
     - *Quadrant 3 (Occupancy):* Zone headcounts & BMS setback savings.
     - *Quadrant 4 (Security):* Perimeter doors & access verification.
2. **Review High-Value Cross-Correlations:**
   - **Energy + Maintenance:** Compressor bearing unbalance in `HVAC-002` causing after-hours electricity spikes in Tower A (saves ₹33,660/month).
   - **Energy + Occupancy:** Phantom energy waste in low-occupancy wings during weekends (saves ₹36,000/month).
   - **Maintenance + Occupancy:** PUMP-002 failure risk impacting cooling for 200+ employees in the Central Cafeteria.
   - **Occupancy + Security:** Night headcount detected in Server Room matching repeated badge denials for `USER-1042`.

---

#### Minute 5:30 – 6:00 | Reports & Verification
1. **Download Executive PDF:**
   - Switch to **Security Reports** (or Maintenance Reports).
   - Click **Generate Executive PDF Brief** and download the publication-ready ReportLab PDF.
2. **Run Pytest Verification:**
   - In the terminal:
     ```bash
     python -m pytest -v
     ```
   - Show that **all 57 tests pass in ~3.5 seconds** across all three milestones.

---

### Key Presentation Talking Points & Integrity Guidelines
- **Transparency on Datasets:** Always state clearly that campus telemetry readings are simulated for smart campus demonstration, and benchmark models are trained on the public UCI AI4I 2020 dataset.
- **Privacy by Design:** Emphasize that physical access monitoring uses strict pseudonymous credential tags (`USER-XXXX`, `CONT-XXXX`) with zero collection of personal biometric or identity data.
- **Explainable AI:** Emphasize that all agents (Energy, Maintenance, Occupancy, Security) operate transparently using deterministic, auditable engineering rules with zero reliance on paid external APIs.
- **Unified Architecture:** Stress that Milestones 1, 2, and 3 live within a single scalable enterprise repository sharing the same database and design language.
