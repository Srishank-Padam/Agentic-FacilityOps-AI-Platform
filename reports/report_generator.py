"""
Maintenance Report & Export Engine.
Generates comprehensive executive PDF reports using ReportLab,
and formats CSV exports for assets, telemetry, predictions, work orders, and alerts.
"""

import io
from datetime import datetime
from typing import List, Dict, Any, Optional
import pandas as pd

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from database.database import get_connection
from modules.equipment_health import get_latest_fleet_health
from modules.maintenance_agent import run_maintenance_agent_analysis
from modules.work_order_manager import get_all_work_orders
from modules.alert_manager import get_all_alerts


def generate_executive_maintenance_pdf() -> bytes:
    """
    Generate an executive PDF report containing fleet overview, critical assets,
    ML risk predictions, agent recommendations, and active work orders.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0B2545"),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=12
    )
    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#134074"),
        spaceBefore=10,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        "BodyDark",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#2D3748")
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Italic"],
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#718096")
    )

    elements = []

    # Title & Header
    elements.append(Paragraph("Infosys Campus FacilityOps AI Platform", title_style))
    elements.append(Paragraph(f"Predictive Maintenance & Equipment Health Intelligence Report | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#134074"), spaceBefore=0, spaceAfter=10))

    # 1. Executive Summary Table
    elements.append(Paragraph("1. Fleet Executive Summary", h2_style))
    fleet_df = get_latest_fleet_health()
    total_assets = len(fleet_df)
    healthy_cnt = len(fleet_df[fleet_df["health_category"] == "Healthy"])
    good_cnt = len(fleet_df[fleet_df["health_category"] == "Good"])
    warning_cnt = len(fleet_df[fleet_df["health_category"] == "Warning"])
    crit_cnt = len(fleet_df[fleet_df["health_category"] == "Critical"])
    avg_health = fleet_df["health_score"].mean() if not fleet_df.empty else 100.0

    kpi_data = [
        ["Total Monitored Assets", "Average Fleet Health", "Healthy / Good", "Warning", "Critical Condition"],
        [str(total_assets), f"{avg_health:.1f} / 100", f"{healthy_cnt + good_cnt}", str(warning_cnt), str(crit_cnt)]
    ]
    kpi_table = Table(kpi_data, colWidths=[108, 108, 108, 108, 108])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EEF4F8")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor("#0B2545")),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 10))

    # 2. Equipment Health Table
    elements.append(Paragraph("2. Fleet Equipment Health & Sensor Telemetry", h2_style))
    fleet_table_data = [["Asset ID", "Equipment Name", "Location", "Category", "Health", "Status", "Primary Risk / Observation"]]
    for _, row in fleet_df.iterrows():
        fleet_table_data.append([
            row["asset_id"],
            Paragraph(str(row["name"]), body_style),
            Paragraph(f"{row['building']}<br/>{row['floor']}", body_style),
            row["category"],
            f"{row['health_score']:.1f} ({row['health_category']})",
            row["operating_status"],
            Paragraph(str(row["primary_risk"]), body_style)
        ])
    fleet_table = Table(fleet_table_data, colWidths=[60, 110, 85, 75, 70, 60, 80])
    fleet_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#134074")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 7.5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(fleet_table)
    elements.append(Spacer(1, 12))

    # 3. Maintenance AI Agent Prioritized Recommendations
    elements.append(Paragraph("3. Maintenance AI Agent Prioritized Recommendations", h2_style))
    recs = run_maintenance_agent_analysis()
    if recs:
        rec_data = [["Priority", "Asset", "Urgency", "Finding & Supporting Evidence", "Recommended Action"]]
        for r in recs[:6]:
            rec_data.append([
                r["priority"],
                f"{r['asset_id']}\n({r['category']})",
                r["urgency"],
                Paragraph(f"<b>{r['title']}</b><br/>{r['sensor_evidence']}", body_style),
                Paragraph(r["suggested_action"], body_style)
            ])
        rec_table = Table(rec_data, colWidths=[55, 65, 80, 180, 160])
        rec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1D3557")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7.5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(rec_table)
    else:
        elements.append(Paragraph("All fleet assets are operating nominally. No urgent interventions recommended.", body_style))
    elements.append(Spacer(1, 12))

    # 4. Open Work Orders & Urgent Alerts
    elements.append(Paragraph("4. Active Work Orders & Urgent Alerts", h2_style))
    wos = get_all_work_orders(status="Open")
    if not wos.empty:
        wo_data = [["WO ID", "Asset", "Issue Description", "Priority", "Technician", "Scheduled"]]
        for _, w in wos.iterrows():
            wo_data.append([
                w["work_order_id"],
                w["asset_id"],
                Paragraph(str(w["reported_issue"]), body_style),
                w["priority"],
                w["assigned_technician"],
                w["scheduled_date"]
            ])
        wo_table = Table(wo_data, colWidths=[65, 60, 205, 55, 95, 60])
        wo_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#457B9D")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7.5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(wo_table)
    else:
        elements.append(Paragraph("No open work orders currently pending.", body_style))

    # Footer Disclaimer
    elements.append(Spacer(1, 15))
    elements.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#CBD5E1"), spaceBefore=5, spaceAfter=6))
    elements.append(Paragraph(
        "<b>Notice:</b> This report was generated by the Agentic FacilityOps AI Platform (Milestone 2 Prototype). "
        "Telemetry readings for campus assets are realistically simulated demonstration data and not sourced directly from live Infosys IoT telemetry. "
        "Diagnostic findings represent algorithmic fault hypotheses intended to guide field engineering investigations.",
        disclaimer_style
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()



def get_csv_export_bytes(data_type: str) -> bytes:
    """Retrieve CSV representation for designated dataset."""
    conn = get_connection()
    if data_type == "assets":
        df = pd.read_sql_query("SELECT * FROM assets ORDER BY asset_id ASC;", conn)
    elif data_type == "telemetry":
        df = pd.read_sql_query("SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT 5000;", conn)
    elif data_type == "work_orders":
        df = pd.read_sql_query("SELECT * FROM work_orders ORDER BY creation_date DESC;", conn)
    elif data_type == "alerts":
        df = pd.read_sql_query("SELECT * FROM alerts ORDER BY timestamp DESC;", conn)
    elif data_type == "fleet_health":
        df = get_latest_fleet_health()
    elif data_type == "occupancy":
        df = pd.read_sql_query("SELECT * FROM occupancy_readings ORDER BY timestamp DESC LIMIT 5000;", conn)
    elif data_type == "access_events":
        df = pd.read_sql_query("SELECT * FROM access_events ORDER BY timestamp DESC LIMIT 2000;", conn)
    elif data_type == "security_alerts":
        df = pd.read_sql_query("SELECT * FROM security_alerts ORDER BY timestamp DESC;", conn)
    elif data_type == "security_investigations":
        df = pd.read_sql_query("SELECT * FROM security_investigations ORDER BY timestamp DESC;", conn)
    elif data_type == "cost_recommendations":
        df = pd.read_sql_query("SELECT * FROM cost_recommendations ORDER BY estimated_monthly_savings DESC;", conn)
    elif data_type == "orchestration_runs":
        df = pd.read_sql_query("SELECT run_id, timestamp, overall_status, agents_executed, total_findings, cross_domain_correlations, estimated_monthly_savings, estimated_annual_savings FROM orchestration_runs ORDER BY timestamp DESC;", conn)
    elif data_type == "financial_assumptions":
        df = pd.read_sql_query("SELECT * FROM financial_assumptions;", conn)
    elif data_type == "executive_reports":
        df = pd.read_sql_query("SELECT * FROM executive_reports ORDER BY generated_at DESC;", conn)
    elif data_type == "energy":
        conn.close()
        from modules.energy_agent import load_energy_dataset
        return load_energy_dataset().to_csv(index=False).encode("utf-8")
    else:
        df = pd.DataFrame()
    conn.close()

    return df.to_csv(index=False).encode("utf-8")


def generate_occupancy_security_pdf() -> bytes:
    """
    Generate an executive PDF report containing campus occupancy analytics,
    space utilization breakdown, physical security incidents, and AI agent findings.
    """
    from modules.occupancy_analytics import get_current_occupancy_snapshot, compute_space_utilization
    from modules.occupancy_agent import OccupancyAgent
    from modules.occupancy_data_loader import load_occupancy_from_db, load_access_events_from_db
    from modules.security_agent import SecurityAgent
    from modules.security_alert_manager import get_security_alerts, get_security_alert_stats

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitleSec",
        parent=styles["Heading1"],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0B2545"),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitleSec",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#4A5568"),
        spaceAfter=10
    )
    h2_style = ParagraphStyle(
        "SectionH2Sec",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#134074"),
        spaceBefore=8,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        "BodyDarkSec",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#2D3748")
    )
    disclaimer_style = ParagraphStyle(
        "DisclaimerSec",
        parent=styles["Italic"],
        fontSize=7,
        leading=9,
        textColor=colors.HexColor("#718096")
    )

    elements = []

    # Title & Header
    elements.append(Paragraph("Infosys Campus FacilityOps AI Platform", title_style))
    elements.append(Paragraph(f"Executive Occupancy & Physical Security Intelligence Report | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#134074"), spaceBefore=0, spaceAfter=8))

    # 1. Campus Occupancy Executive Summary
    elements.append(Paragraph("1. Campus Occupancy & Space Utilization Summary", h2_style))
    occ_df = load_occupancy_from_db()
    snap = get_current_occupancy_snapshot(occ_df)
    sec_stats = get_security_alert_stats()

    kpi_data = [
        ["Total Campus Headcount", "Total Rated Capacity", "Campus Utilization", "Available Seats", "Active Security Alarms"],
        [f"{snap['total_occupancy']:,}", f"{snap['total_capacity']:,}", f"{snap['occupancy_rate_pct']:.1f}%", f"{snap['available_capacity']:,}", f"{sec_stats['active_alerts']} ({sec_stats['critical_active']} Crit)"]
    ]
    kpi_table = Table(kpi_data, colWidths=[108, 108, 108, 108, 108])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#134074")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 7.5),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor("#EEF4F8")),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 10),
        ('TEXTCOLOR', (0, 1), (-1, 1), colors.HexColor("#0B2545")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 8))

    # 2. Building Headcount Breakdown Table
    elements.append(Paragraph("2. Tower-Wise Space Allocation & Utilization", h2_style))
    b_data = snap.get("building_breakdown", [])
    if b_data:
        b_table_data = [["Building / Facility", "Headcount", "Capacity", "Utilization (%)", "Operational Load Status"]]
        for b in b_data:
            stat_lbl = "High Load" if b["utilization_pct"] >= 80 else "Optimal" if b["utilization_pct"] >= 25 else "Underutilized"
            b_table_data.append([
                b["building"],
                str(b["occupancy"]),
                str(b["capacity"]),
                f"{b['utilization_pct']}%",
                stat_lbl
            ])
        b_table = Table(b_table_data, colWidths=[160, 90, 90, 100, 100])
        b_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1D3557")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7.5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(b_table)
    elements.append(Spacer(1, 8))

    # 3. Occupancy Agent Recommendations
    elements.append(Paragraph("3. Occupancy AI Agent - Space Planning & Energy Recommendations", h2_style))
    occ_agent = OccupancyAgent(occ_df)
    occ_recs = occ_agent.generate_recommendations(occ_df)
    if occ_recs:
        rec_table_data = [["#", "Priority", "Title", "Category", "Operational Recommendation", "Expected Impact"]]
        for i, r in enumerate(occ_recs[:4], 1):
            rec_table_data.append([
                str(i),
                r["priority"],
                Paragraph(r["title"], body_style),
                r["category"],
                Paragraph(r["recommendation"][:140] + ("..." if len(r["recommendation"]) > 140 else ""), body_style),
                Paragraph(r["estimated_impact"][:100] + ("..." if len(r["estimated_impact"]) > 100 else ""), body_style),
            ])
        rec_table = Table(rec_table_data, colWidths=[20, 50, 120, 80, 150, 120])
        rec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1D3557")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(rec_table)
    elements.append(Spacer(1, 8))

    # 4. Security Alerts & Incident Operations
    elements.append(Paragraph("4. Physical Security Operations & Active Alarms", h2_style))
    alerts_df = get_security_alerts()
    if not alerts_df.empty:
        alt_table_data = [["Alert ID", "Severity", "Incident Type", "Location", "Credential", "Status", "Assigned Officer"]]
        for _, alt in alerts_df.head(6).iterrows():
            alt_table_data.append([
                alt["alert_id"],
                alt["severity"],
                alt["alert_type"],
                f"{alt['building']} - {alt['floor']}",
                alt["credential_ref"],
                alt["status"],
                alt["assigned_officer"]
            ])
        alt_table = Table(alt_table_data, colWidths=[70, 50, 100, 120, 70, 60, 70])
        alt_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#991B1B")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(alt_table)

    # Footer Disclaimer
    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#CBD5E1"), spaceBefore=4, spaceAfter=4))
    elements.append(Paragraph(
        "<b>Responsible AI Notice:</b> This executive report was generated by the Agentic FacilityOps AI Platform (Milestone 3). "
        "Occupancy sensor streams and access control events are simulated demonstration telemetry adhering strictly to pseudonymous privacy standards. "
        "Automated security findings represent hypotheses for professional security investigation.",
        disclaimer_style
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


# =========================================================================
# MILESTONE 4: CENTRALIZED FACILITY INTELLIGENCE REPORTING (7 PDF REPORTS)
# =========================================================================

REPORT_TYPES = [
    "Executive Facility Intelligence Report",
    "Energy Cost Optimization Report",
    "Predictive Maintenance and Asset Health Report",
    "Occupancy Optimization Report",
    "Physical Security Intelligence Report",
    "Cross-Agent Intelligence Report",
    "Cost Savings and ROI Report",
]


def _make_numbered_canvas(report_title: str, generated_ts: str):
    """Factory returning a ReportLab Canvas subclass with enterprise headers, footers, and Page X of Y."""
    from reportlab.pdfgen import canvas

    class _EnterpriseCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_page_states = []

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            num_pages = len(self._saved_page_states)
            for state in self._saved_page_states:
                self.__dict__.update(state)
                self._draw_chrome(num_pages)
                super().showPage()
            super().save()

        def _draw_chrome(self, page_count: int):
            width, height = letter
            self.saveState()
            # Header bar
            self.setStrokeColor(colors.HexColor("#134074"))
            self.setLineWidth(0.75)
            self.line(36, height - 28, width - 36, height - 28)
            self.setFont("Helvetica-Bold", 7.5)
            self.setFillColor(colors.HexColor("#134074"))
            self.drawString(36, height - 23, f"AGENTIC FACILITYOPS AI PLATFORM | {report_title.upper()}")
            self.setFont("Helvetica", 7.5)
            self.setFillColor(colors.HexColor("#4A5568"))
            self.drawRightString(width - 36, height - 23, f"Generated: {generated_ts}")

            # Footer bar & page numbers
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.line(36, 28, width - 36, 28)
            self.setFont("Helvetica", 7)
            self.setFillColor(colors.HexColor("#718096"))
            self.drawString(36, 17, "Simulated Demonstration Campus Telemetry & Estimated Projections | Confidential Facility Intelligence")
            self.drawRightString(width - 36, 17, f"Page {self._pageNumber} of {page_count}")
            self.restoreState()

    return _EnterpriseCanvas


def _build_bar_chart_drawing(title_text: str, categories: List[str], values: List[float], bar_hex: str = "#134074"):
    """Build an embedded vector bar chart Drawing for ReportLab PDFs."""
    from reportlab.graphics.shapes import Drawing, String
    from reportlab.graphics.charts.barcharts import VerticalBarChart

    drawing = Drawing(500, 155)
    drawing.add(String(10, 140, title_text, fontName="Helvetica-Bold", fontSize=9, fillColor=colors.HexColor("#0B2545")))

    if not categories or not values or max(values) <= 0:
        return drawing

    chart = VerticalBarChart()
    chart.x = 45
    chart.y = 28
    chart.height = 98
    chart.width = 430
    chart.data = [values]
    chart.categoryAxis.categoryNames = [c[:16] for c in categories]
    chart.categoryAxis.labels.fontSize = 6.5
    chart.categoryAxis.labels.angle = 0
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(values) * 1.2
    chart.valueAxis.labels.fontSize = 7
    chart.bars[0].fillColor = colors.HexColor(bar_hex)
    chart.bars[0].strokeColor = colors.HexColor("#0B2545")
    drawing.add(chart)
    return drawing


def _styled_table(data: List[List[Any]], col_widths: List[int], header_hex: str = "#134074") -> Table:
    """Create a cleanly formatted enterprise ReportLab Table."""
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(header_hex)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 7.5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    return tbl


def generate_facility_intelligence_pdf(
    report_type: str = "Executive Facility Intelligence Report",
    building_filter: str = "All Buildings",
    domain_filter: str = "All Domains",
    priority_filter: str = "All Priorities",
    date_range: str = "All Available Data",
    persist_metadata: bool = True
) -> bytes:
    """
    Generate any of the 7 enterprise Facility Intelligence PDF reports with headers,
    footers, page numbers, tables, embedded bar charts, and strict simulated/recorded labels.
    """
    if report_type not in REPORT_TYPES:
        raise ValueError(f"Unknown report_type '{report_type}'. Must be one of {REPORT_TYPES}")

    from modules.energy_agent import EnergyAgent, load_energy_dataset
    from modules.occupancy_data_loader import load_occupancy_from_db
    from modules.occupancy_analytics import get_current_occupancy_snapshot, compute_space_utilization
    from modules.occupancy_agent import OccupancyAgent
    from modules.security_alert_manager import get_security_alerts, get_security_alert_stats
    from modules.cost_optimization import CostOptimizationAgent, get_financial_assumptions, calculate_energy_cost
    from modules.cross_agent_orchestrator import CrossAgentOrchestrator

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    assumptions = get_financial_assumptions()
    tariff = float(assumptions["electricity_tariff_inr"])

    energy_df = load_energy_dataset()
    if building_filter != "All Buildings" and not energy_df.empty:
        sub_e = energy_df[energy_df["building"] == building_filter]
        if not sub_e.empty:
            energy_df = sub_e

    fleet_df = get_latest_fleet_health()
    if building_filter != "All Buildings" and not fleet_df.empty:
        sub_f = fleet_df[fleet_df["building"] == building_filter]
        if not sub_f.empty:
            fleet_df = sub_f

    occ_df = load_occupancy_from_db(building=building_filter if building_filter != "All Buildings" else None)
    if occ_df.empty:
        occ_df = load_occupancy_from_db()

    sec_alerts_df = get_security_alerts(building=building_filter if building_filter != "All Buildings" else None)
    if sec_alerts_df.empty and building_filter != "All Buildings":
        sec_alerts_df = get_security_alerts()

    cost_agent = CostOptimizationAgent(assumptions=assumptions, energy_df=energy_df, fleet_df=fleet_df, occ_df=occ_df)
    cost_recs = cost_agent.generate_cost_recommendations(persist=False)

    # Apply domain & priority filters to cost recommendations
    filtered_cost_recs = [
        r for r in cost_recs
        if (domain_filter in ["All", "All Domains"] or r["domain"] == domain_filter)
        and (priority_filter in ["All", "All Priorities"] or r["priority"] == priority_filter)
    ]
    fin_summary = cost_agent.compute_campus_financial_summary(filtered_cost_recs or cost_recs)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=42,
        bottomMargin=38
    )

    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("M4Title", parent=styles["Heading1"], fontSize=18, leading=22, textColor=colors.HexColor("#0B2545"), spaceAfter=3)
    sub_st = ParagraphStyle("M4Sub", parent=styles["Normal"], fontSize=9, leading=12, textColor=colors.HexColor("#4A5568"), spaceAfter=8)
    h2_st = ParagraphStyle("M4H2", parent=styles["Heading2"], fontSize=12, leading=16, textColor=colors.HexColor("#134074"), spaceBefore=10, spaceAfter=5)
    body_st = ParagraphStyle("M4Body", parent=styles["Normal"], fontSize=8, leading=11, textColor=colors.HexColor("#1E293B"))
    note_st = ParagraphStyle("M4Note", parent=styles["Italic"], fontSize=7.5, leading=10, textColor=colors.HexColor("#64748B"))

    elements: List[Any] = []
    elements.append(Paragraph(f"Infosys Campus — {report_type}", title_st))
    elements.append(Paragraph(
        f"Scope: <b>{building_filter}</b> | Domain: <b>{domain_filter}</b> | Priority: <b>{priority_filter}</b> | Window: <b>{date_range}</b>",
        sub_st
    ))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#38BDF8"), spaceAfter=8))

    # Executive Summary / Campus Overview KPI Strip
    elements.append(Paragraph("Executive Summary & Campus Performance Snapshot", h2_st))
    kpi_rows = [
        ["Est. Monthly OpEx", "Est. Monthly Savings", "Est. Annual Savings", "Avg Equip Health", "Active Occ (%)", "Security Alerts"],
        [
            f"INR {fin_summary['estimated_monthly_operating_cost']:,.0f}",
            f"INR {fin_summary['potential_monthly_savings']:,.0f}",
            f"INR {fin_summary['potential_annual_savings']:,.0f}",
            f"{fin_summary['avg_equipment_health']:.1f}/100",
            f"{fin_summary['campus_occupancy_pct']:.1f}%",
            f"{fin_summary['active_security_alerts']} ({fin_summary['critical_security_alerts']} Crit)"
        ]
    ]
    elements.append(_styled_table(kpi_rows, [90, 90, 90, 90, 90, 90]))
    elements.append(Spacer(1, 8))

    # Domain-Specific Sections
    include_all = (report_type == "Executive Facility Intelligence Report")

    # 1. ENERGY COST & PERFORMANCE
    if include_all or report_type in ["Energy Cost Optimization Report", "Cost Savings and ROI Report"]:
        elements.append(Paragraph("Energy Expenditure & Utility Cost Breakdown (Simulated Dataset)", h2_st))
        ea = EnergyAgent(energy_df).run_analysis(
            work_start_hour=int(assumptions["work_start_hour"]),
            work_end_hour=int(assumptions["work_end_hour"])
        )
        if ea["status"] == "success":
            bs = ea["building_summary"]
            e_rows = [["Building", "Recorded kWh", "Est. Monthly kWh", "After-Hours (%)", "Est. Monthly Cost (INR)"]]
            chart_cats, chart_vals = [], []
            for _, row in bs.iterrows():
                mo_cost = calculate_energy_cost(row["monthly_est_kwh"], tariff)
                e_rows.append([
                    row["building"],
                    f"{row['total_kwh']:,.1f}",
                    f"{row['monthly_est_kwh']:,.1f}",
                    f"{row['after_hours_share_pct']:.1f}%",
                    f"INR {mo_cost:,.0f}"
                ])
                chart_cats.append(row["building"].replace("Infosys ", ""))
                chart_vals.append(float(mo_cost))
            elements.append(_styled_table(e_rows, [145, 95, 100, 90, 110]))
            elements.append(Spacer(1, 6))
            elements.append(_build_bar_chart_drawing("Estimated Monthly Electricity Cost by Building (INR)", chart_cats, chart_vals, "#0284C7"))
            elements.append(Spacer(1, 6))

    # 2. PREDICTIVE MAINTENANCE & ASSET HEALTH
    if include_all or report_type == "Predictive Maintenance and Asset Health Report":
        elements.append(Paragraph("Equipment Health & Predictive Maintenance Risks", h2_st))
        if not fleet_df.empty:
            m_rows = [["Asset ID", "Equipment", "Building", "Health", "Category", "Primary Risk Indicator"]]
            for _, r in fleet_df.sort_values("health_score").head(8).iterrows():
                m_rows.append([
                    r["asset_id"],
                    Paragraph(r["name"], body_st),
                    r["building"].replace("Infosys ", ""),
                    f"{r['health_score']:.1f}",
                    r["health_category"],
                    Paragraph(r["primary_risk"][:85], body_st)
                ])
            elements.append(_styled_table(m_rows, [65, 115, 70, 45, 55, 190], header_hex="#1D3557"))
            elements.append(Spacer(1, 6))

    # 3. OCCUPANCY UTILIZATION & OPTIMIZATION
    if include_all or report_type == "Occupancy Optimization Report":
        elements.append(Paragraph("Occupancy Utilization & Space Optimization Opportunities", h2_st))
        occ_snap = get_current_occupancy_snapshot(occ_df, mode="active")
        b_break = occ_snap.get("building_breakdown", [])
        if b_break:
            o_rows = [["Building", "Active Headcount", "Rated Capacity", "Utilization (%)", "Status"]]
            for b in b_break:
                st_lbl = "High Load" if b["utilization_pct"] >= 80 else "Optimal" if b["utilization_pct"] >= 25 else "Underutilized"
                o_rows.append([b["building"], str(b["occupancy"]), str(b["capacity"]), f"{b['utilization_pct']}%", st_lbl])
            elements.append(_styled_table(o_rows, [160, 95, 95, 95, 95], header_hex="#0F766E"))
            elements.append(Spacer(1, 6))

    # 4. PHYSICAL SECURITY ALERTS & INVESTIGATIONS
    if include_all or report_type == "Physical Security Intelligence Report":
        elements.append(Paragraph("Physical Security Alerts & Human Investigation Queue", h2_st))
        if not sec_alerts_df.empty:
            s_rows = [["Alert ID", "Severity", "Type", "Location", "Pseudonym Ref", "Status"]]
            for _, alt in sec_alerts_df.head(8).iterrows():
                s_rows.append([
                    alt["alert_id"],
                    alt["severity"],
                    alt["alert_type"],
                    f"{alt['building'].replace('Infosys ', '')} ({alt['floor']})",
                    alt["credential_ref"],
                    alt["status"]
                ])
            elements.append(_styled_table(s_rows, [80, 55, 105, 125, 85, 90], header_hex="#991B1B"))
            elements.append(Spacer(1, 6))
        elements.append(Paragraph(
            "Responsible AI Standard: Security alerts represent telemetry patterns flagged for human security verification; no automated accusations are made.",
            note_st
        ))
        elements.append(Spacer(1, 6))

    # 5. CROSS-AGENT ORCHESTRATION FINDINGS
    if include_all or report_type == "Cross-Agent Intelligence Report":
        elements.append(Paragraph("Cross-Agent Orchestration & Multi-Domain Findings", h2_st))
        orch = CrossAgentOrchestrator().run_unified_analysis(persist=False)
        x_rows = [["Finding ID", "Scenario / Source", "Target", "Severity", "Recommended Action"]]
        for c in orch["cross_domain_correlations"][:6]:
            x_rows.append([
                c["finding_id"],
                Paragraph(c["scenario"], body_st),
                Paragraph(c["building_or_asset"], body_st),
                c["severity"],
                Paragraph(c["recommended_action"][:125], body_st)
            ])
        elements.append(_styled_table(x_rows, [70, 115, 115, 55, 185], header_hex="#1E3A8A"))
        elements.append(Spacer(1, 6))

    # 6. COST OPTIMIZATION & ROI PRIORITIES
    if include_all or report_type in ["Energy Cost Optimization Report", "Cost Savings and ROI Report", "Occupancy Optimization Report", "Cross-Agent Intelligence Report"]:
        elements.append(Paragraph("Cost Optimization Recommendations & Implementation Priorities (ESTIMATED)", h2_st))
        recs_to_show = filtered_cost_recs if filtered_cost_recs else cost_recs
        if recs_to_show:
            c_rows = [["ID", "Domain", "Target", "Priority", "Impl Cost", "Mo. Savings", "Yr. Savings", "Payback"]]
            dom_chart_map: Dict[str, float] = {}
            for r in recs_to_show:
                pb = f"{r['estimated_payback_months']:.1f}m" if r["estimated_payback_months"] is not None else "N/A"
                c_rows.append([
                    r["recommendation_id"],
                    r["domain"],
                    Paragraph(r["affected_target"][:42], body_st),
                    r["priority"],
                    f"INR {r['estimated_implementation_cost']:,.0f}",
                    f"INR {r['estimated_monthly_savings']:,.0f}",
                    f"INR {r['estimated_annual_savings']:,.0f}",
                    pb
                ])
                dom_chart_map[r["domain"]] = dom_chart_map.get(r["domain"], 0.0) + float(r["estimated_monthly_savings"])
            elements.append(_styled_table(c_rows, [65, 75, 115, 48, 60, 62, 65, 50], header_hex="#0B2545"))
            elements.append(Spacer(1, 6))
            elements.append(_build_bar_chart_drawing(
                "Estimated Monthly Cost Savings Potential by Domain (INR)",
                list(dom_chart_map.keys()),
                [round(v, 0) for v in dom_chart_map.values()],
                "#10B981"
            ))

    # 7. ASSUMPTIONS & LIMITATIONS
    elements.append(Spacer(1, 8))
    elements.append(Paragraph("Assumptions, Data Provenance & Limitations", h2_st))
    elements.append(Paragraph(
        f"• <b>Configured Tariffs & Parameters:</b> Electricity = INR {assumptions['electricity_tariff_inr']:.2f}/kWh | "
        f"Water = INR {assumptions['water_tariff_per_kl_inr']:.2f}/kL | Preventive Maint = INR {assumptions['preventive_maintenance_cost_inr']:,.0f} | "
        f"Emergency Breakdown = INR {assumptions['emergency_breakdown_cost_inr']:,.0f} | Work Window = {int(assumptions['work_start_hour']):02d}:00–{int(assumptions['work_end_hour']):02d}:00.",
        body_st
    ))
    elements.append(Spacer(1, 4))
    elements.append(Paragraph(
        "• <b>Simulated vs. Recorded Distinction:</b> Utility logs, equipment telemetry, occupancy readings, and physical access events are simulated demonstration data. "
        "All cost savings, payback periods, and avoided breakdown calculations are <b>ESTIMATED projections</b> rather than audited accounting statements.",
        note_st
    ))

    doc.build(elements, canvasmaker=_make_numbered_canvas(report_type, now_str))
    buffer.seek(0)
    pdf_bytes = buffer.getvalue()

    if persist_metadata:
        conn = get_connection()
        cursor = conn.cursor()
        try:
            rep_id = f"RPT-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}"
            cursor.execute("""
            INSERT INTO executive_reports (
                report_id, report_type, building_filter, domain_filter,
                priority_filter, date_range, file_size_bytes, generated_at, generated_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                rep_id, report_type, building_filter, domain_filter,
                priority_filter, date_range, len(pdf_bytes), now_str, "FacilityOps Reporting Engine"
            ))
            conn.commit()
        finally:
            conn.close()

    return pdf_bytes


def get_report_history(limit: int = 25) -> pd.DataFrame:
    """Retrieve generated report metadata history from SQLite."""
    conn = get_connection()
    df = pd.read_sql_query(
        f"SELECT * FROM executive_reports ORDER BY generated_at DESC LIMIT {int(limit)};",
        conn
    )
    conn.close()
    return df


