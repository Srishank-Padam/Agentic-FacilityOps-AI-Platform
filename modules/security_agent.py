"""
Explainable Rule-Based Security AI Agent Module.
Synthesizes access control telemetry, door sensor events, and security alert status
to generate evidence-backed security threat assessments and operator instructions.
Adheres strictly to responsible security reporting principles (no unsupported accusations).
Includes an interactive deterministic Natural Language Security Q&A Engine.
"""

from typing import List, Dict, Any, Optional
import pandas as pd
from datetime import datetime

from modules.access_monitoring import evaluate_security_rules
from modules.security_alert_manager import get_security_alerts, get_security_alert_stats


class SecurityAgent:
    """
    Explainable Rule-Based AI Agent for Campus Physical Security Intelligence.
    Operates transparently without black-box models or third-party API dependencies.
    """

    def __init__(self, events_df: Optional[pd.DataFrame] = None, occupancy_df: Optional[pd.DataFrame] = None):
        self.events_df = events_df
        self.occupancy_df = occupancy_df

    def synthesize_security_findings(
        self,
        events_df: Optional[pd.DataFrame] = None,
        occupancy_df: Optional[pd.DataFrame] = None
    ) -> List[Dict[str, Any]]:
        """
        Evaluate physical security events and generate prioritized security findings.
        Labels every anomaly objectively as requiring security investigation.
        """
        ev_df = events_df if events_df is not None else self.events_df
        occ_df = occupancy_df if occupancy_df is not None else self.occupancy_df

        if ev_df is None or ev_df.empty:
            return []

        raw_incidents = evaluate_security_rules(ev_df, occ_df)
        findings = []

        # Deduplicate and group into structured findings
        rule_groups = {}
        for inc in raw_incidents:
            rn = inc["rule_name"]
            if rn not in rule_groups:
                rule_groups[rn] = []
            rule_groups[rn].append(inc)

        # 1. Forced Open Door Assessment (Critical)
        if "Forced Open Door" in rule_groups:
            items = rule_groups["Forced Open Door"]
            worst = items[0]
            findings.append({
                "title": "Perimeter Breach: Forced Open Door Detected",
                "severity": "Critical",
                "category": "Physical Intrusion Alarm",
                "finding_label": "Suspicious access event - requires immediate physical security dispatch",
                "rule_citation": "Security Rule 4: Unauthorized Door Sensor State (Forced Open without badge read)",
                "summary": (
                    f"Door contact sensor alarmed 'Forced Open' at {worst['access_point']} "
                    f"({worst['building']} {worst['floor']}) at {worst['timestamp']}."
                ),
                "evidence": worst["evidence"],
                "recommended_action": (
                    "1. Dispatch on-duty mobile patrol unit to verify door latch and inspect perimeter.\n"
                    "2. Cross-reference CCTV camera CAM-A-04 feed for visual confirmation.\n"
                    "3. Check for external maintenance or contractor door wedging."
                ),
                "urgency": "Immediate (0-5 minutes)"
            })

        # 2. Repeated Denied Access Assessment (High)
        if "Repeated Denied Access" in rule_groups:
            items = rule_groups["Repeated Denied Access"]
            worst = items[0]
            findings.append({
                "title": f"Brute-Force Challenge: Repeated Denials on {worst['credential_ref']}",
                "severity": "High",
                "category": "Access Clearance Violation",
                "finding_label": "Suspicious access event - requires badge clearance audit",
                "rule_citation": "Security Rule 1: Multi-denial rate threshold exceeded (>=3 denials in 15 min)",
                "summary": (
                    f"Credential {worst['credential_ref']} recorded multiple consecutive rejections at "
                    f"{worst['access_point']} ({worst['zone']})."
                ),
                "evidence": worst["evidence"],
                "recommended_action": (
                    "1. Temporarily flag credential in Access Control System pending operator verification.\n"
                    "2. Contact registered badge owner and department sponsor to confirm location.\n"
                    "3. Inspect RFID reader for optical or mechanical tamper indications."
                ),
                "urgency": "High (within 15 minutes)"
            })

        # 3. Restricted Zone Attempt Assessment (High)
        if "Restricted Zone Attempt" in rule_groups:
            items = rule_groups["Restricted Zone Attempt"]
            worst = items[0]
            findings.append({
                "title": f"Unauthorized Access Attempt at {worst['zone']}",
                "severity": "High",
                "category": "Restricted Asset Protection",
                "finding_label": "Suspicious access event - requires security investigation",
                "rule_citation": "Security Rule 3: Tier-3 Restricted Zone Access Violation",
                "summary": (
                    f"Unauthorized access challenge recorded for credential {worst['credential_ref']} "
                    f"at high-security entrance: {worst['access_point']}."
                ),
                "evidence": worst["evidence"],
                "recommended_action": (
                    "1. Intercept visitor/contractor host at reception desk.\n"
                    "2. Escort unescorted visitor out of restricted electrical/data center corridor.\n"
                    "3. Review visitor badging escort logs."
                ),
                "urgency": "High (within 30 minutes)"
            })

        # 4. After-Hours Access in Sensitive Areas (Medium)
        if "After-Hours Access" in rule_groups:
            items = rule_groups["After-Hours Access"]
            worst = items[0]
            findings.append({
                "title": f"After-Hours Presence in {worst['zone']}",
                "severity": "Medium",
                "category": "Time & Attendance Anomaly",
                "finding_label": "Unscheduled access event - requires permit verification",
                "rule_citation": "Security Rule 2: Access attempt during non-operating hours (20:00–06:00 / weekend)",
                "summary": (
                    f"Access attempt by {worst['credential_ref']} at {worst['access_point']} "
                    f"during non-operational campus hours ({worst['timestamp']})."
                ),
                "evidence": worst["evidence"],
                "recommended_action": (
                    "1. Check facility management work permit database for valid overtime authorization.\n"
                    "2. Confirm presence with security guard station desk."
                ),
                "urgency": "Medium (within 1 hour)"
            })

        # 5. Door Held Open Assessment (Medium)
        if "Door Held Open" in rule_groups:
            items = rule_groups["Door Held Open"]
            worst = items[0]
            findings.append({
                "title": f"Physical Security Hazard: Door Held Open at {worst['access_point']}",
                "severity": "Medium",
                "category": "Environmental & Fire Safety",
                "finding_label": "Access door compliance deviation - requires physical reset",
                "rule_citation": "Security Rule 5: Door contact switch open > 60 seconds",
                "summary": (
                    f"Door contact sensor registered held open condition at {worst['access_point']} "
                    f"({worst['building']} {worst['floor']})."
                ),
                "evidence": worst["evidence"],
                "recommended_action": (
                    "1. Notify basement/floor security marshal to clear physical door stop or wedge.\n"
                    "2. Ensure HVAC conditioned air loss and fire boundary integrity are maintained."
                ),
                "urgency": "Medium (within 30 minutes)"
            })

        return findings

    def answer_security_question(
        self,
        question: str,
        events_df: Optional[pd.DataFrame] = None
    ) -> str:
        """
        Deterministic, natural language conversational response to security operations queries.
        Follows evidence-based security response protocol.
        """
        ev_df = events_df if events_df is not None else self.events_df
        q = question.lower().strip()
        stats = get_security_alert_stats()
        alerts = get_security_alerts()

        # 1. Critical / Active threat queries
        if any(w in q for w in ["critical", "threat", "danger", "urgent", "active alarm", "emergency"]):
            crit_alerts = alerts[alerts["severity"] == "Critical"]
            if not crit_alerts.empty:
                first = crit_alerts.iloc[0]
                return (
                    f"🚨 **Critical Security Alerts Active ({len(crit_alerts)}):**\n\n"
                    f"- **Alert ID:** `{first['alert_id']}`\n"
                    f"- **Type:** {first['alert_type']}\n"
                    f"- **Location:** {first['building']} - {first['floor']} ({first['zone']})\n"
                    f"- **Status:** {first['status']} (Assigned: {first['assigned_officer']})\n"
                    f"- **Description:** {first['description']}\n\n"
                    f"**Operator Protocol:** {first['recommended_action']}"
                )
            return (
                f"🛡️ **No Critical Active Threats:** All perimeter security doors and tier-3 restricted zones "
                f"are currently normal. There are **{stats['active_alerts']} active non-critical alerts** undergoing review."
            )

        # 2. Forced door / perimeter queries
        elif any(w in q for w in ["forced", "door open", "held open", "perimeter", "exit", "e-2"]):
            forced = alerts[alerts["alert_type"].isin(["Forced Open Door", "Door Held Open"])]
            if not forced.empty:
                lines = [
                    f"- **{r['alert_id']}** ({r['severity']}): {r['alert_type']} at {r['building']} {r['floor']} "
                    f"[{r['status']}] - {r['description']}"
                    for _, r in forced.iterrows()
                ]
                return (
                    f"🚪 **Door Sensor & Perimeter Incident Summary:**\n\n" +
                    "\n".join(lines) +
                    f"\n\n**Action:** Physical patrols have been notified. Verify CCTV and ensure door latches are securely engaged."
                )
            return "✅ No forced door or held open door sensor alarms are currently recorded."

        # 3. Repeated denied / credential queries
        elif any(w in q for w in ["denied", "badge", "credential", "rfid", "user-", "swipe", "brute"]):
            denied_alerts = alerts[alerts["alert_type"] == "Repeated Denied Access"]
            if not denied_alerts.empty:
                r = denied_alerts.iloc[0]
                return (
                    f"🪪 **Credential Access Challenge:**\n\n"
                    f"- **Credential Reference:** `{r['credential_ref']}`\n"
                    f"- **Incident:** {r['description']}\n"
                    f"- **Target Zone:** {r['zone']} ({r['building']})\n"
                    f"- **Timestamp:** {r['timestamp']}\n"
                    f"- **Status:** {r['status']}\n\n"
                    f"**Note:** Labelled as *Suspicious access event - requires security investigation*. "
                    f"Review clearance rights with HR/IT security before taking punitive action."
                )
            return "No repeated denied badge sequences detected in recent access logs."

        # 4. After-hours / night / weekend queries
        elif any(w in q for w in ["after-hour", "after hour", "night", "weekend", "overtime", "server room"]):
            after_alerts = alerts[alerts["alert_type"].isin(["After-Hours Access", "Restricted Zone Attempt"])]
            if not after_alerts.empty:
                lines = [
                    f"- **{r['alert_id']}**: {r['credential_ref']} at {r['zone']} ({r['timestamp']}) - Status: {r['status']}"
                    for _, r in after_alerts.iterrows()
                ]
                return (
                    f"🌙 **After-Hours & Restricted Zone Access Activity:**\n\n" +
                    "\n".join(lines) +
                    f"\n\n**Protocol:** Ensure all personnel after 20:00 possess valid campus overtime security passes."
                )
            return "No unauthorized after-hours access attempts detected in sensitive zones."

        # 5. Security briefing / General status
        else:
            return (
                f"🛡️ **Campus Security Operations Briefing:**\n\n"
                f"- **Total Recorded Alerts:** {stats['total_alerts']}\n"
                f"- **Active Alerts:** {stats['active_alerts']} ({stats['critical_active']} Critical, {stats['high_active']} High)\n"
                f"- **New / Unassigned:** {stats['new_alerts']}\n"
                f"- **Under Active Investigation:** {stats['under_investigation']}\n"
                f"- **Resolved Alerts:** {stats['resolved_alerts']}\n\n"
                f"Try asking:\n"
                f"- *'Were there any forced door events today?'*\n"
                f"- *'Which credentials had repeated denied access?'*\n"
                f"- *'Show me unauthorized attempts at the Tier-3 Server Room'* \n"
                f"- *'What is the status of critical security alerts?'*"
            )
