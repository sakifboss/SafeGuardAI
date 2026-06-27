"""Professional incident-report PDF generation using reportlab."""
from __future__ import annotations

import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "generated_reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

_BRAND = colors.HexColor("#1d4ed8")
_DARK = colors.HexColor("#0f172a")
_SEVERITY_COLORS = {
    "LOW": colors.HexColor("#16a34a"),
    "MEDIUM": colors.HexColor("#d97706"),
    "HIGH": colors.HexColor("#ea580c"),
    "CRITICAL": colors.HexColor("#dc2626"),
}


def _styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("Brand", parent=s["Title"], textColor=_BRAND, fontSize=22))
    s.add(ParagraphStyle("Section", parent=s["Heading2"], textColor=_DARK, fontSize=13, spaceBefore=10))
    s.add(ParagraphStyle("Body", parent=s["Normal"], fontSize=10, leading=14))
    return s


def _bullets(items: list[str], style) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(str(i), style), leftIndent=6) for i in (items or ["—"])],
        bulletType="bullet",
        start="•",
    )


def generate_incident_pdf(incident, ticket=None) -> str:
    """Render an incident (ORM object or dict) into a PDF and return its path."""
    g = incident.__dict__.get if hasattr(incident, "__dict__") else incident.get
    inc = incident if isinstance(incident, dict) else incident.__dict__

    s = _styles()
    filename = f"incident_{inc.get('id', 'draft')}_{datetime.now():%Y%m%d%H%M%S}.pdf"
    path = os.path.normpath(os.path.join(REPORTS_DIR, filename))

    doc = SimpleDocTemplate(path, pagesize=A4, topMargin=18 * mm, bottomMargin=18 * mm)
    story = []

    # Header / logo placeholder
    story.append(Paragraph("■ SafeGuard AI", s["Brand"]))
    story.append(Paragraph("Industrial Safety &amp; Incident Response Report", s["Body"]))
    story.append(HRFlowable(width="100%", color=_BRAND, thickness=2, spaceAfter=8))

    sev = (inc.get("severity") or "MEDIUM").upper()
    meta = [
        ["Incident ID", str(inc.get("id", "—")), "Severity", sev],
        ["Category", inc.get("category") or "—", "Risk Score", f"{inc.get('risk_score', 0)}/100"],
        ["Department", inc.get("assigned_department") or inc.get("department") or "—",
         "Shutdown", "YES" if inc.get("requires_shutdown") else "No"],
        ["Machine", inc.get("machine_name") or "—", "Location", inc.get("location") or "—"],
        ["Generated", datetime.now().strftime("%Y-%m-%d %H:%M"), "Engine", inc.get("analysis_engine") or "—"],
    ]
    table = Table(meta, colWidths=[28 * mm, 55 * mm, 28 * mm, 55 * mm])
    table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (0, -1), _BRAND),
        ("TEXTCOLOR", (2, 0), (2, -1), _BRAND),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("BACKGROUND", (3, 0), (3, 0), _SEVERITY_COLORS.get(sev, colors.grey)),
        ("TEXTCOLOR", (3, 0), (3, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
    ]))
    story.append(table)
    story.append(Spacer(1, 8))

    def section(title, body=None, bullets=None):
        story.append(Paragraph(title, s["Section"]))
        if body:
            story.append(Paragraph(str(body), s["Body"]))
        if bullets is not None:
            story.append(_bullets(bullets, s["Body"]))
        story.append(Spacer(1, 4))

    section("Title", inc.get("title", "—"))
    section("Description", inc.get("description", "—"))
    section("Executive Summary", inc.get("executive_summary", "—"))
    section("Technical Summary", inc.get("technical_summary", "—"))
    section("Identified Hazards", bullets=inc.get("hazards"))
    section("Operational Impact", inc.get("operational_impact", "—"))
    section("Worker Safety Impact", inc.get("safety_impact", "—"))
    section("Corrective Actions (Immediate)", bullets=inc.get("corrective_actions"))
    section("Preventive Actions (Long-term)", bullets=inc.get("preventive_actions"))
    section("Recommended PPE", bullets=inc.get("ppe_recommendations"))
    section("Follow-up Inspection Checklist", bullets=inc.get("inspection_checklist"))

    if ticket is not None:
        t = ticket if isinstance(ticket, dict) else ticket.__dict__
        section(
            "Maintenance Ticket",
            f"Ticket {t.get('ticket_number')} — Priority {t.get('priority')} — "
            f"Dept {t.get('assigned_department')} — Status {t.get('status')} — "
            f"ETA {t.get('estimated_response_minutes')} min.",
        )

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#cbd5e1")))
    story.append(Paragraph(
        "Generated automatically by SafeGuard AI. This report prioritizes worker safety.",
        ParagraphStyle("foot", fontSize=8, textColor=colors.grey),
    ))

    doc.build(story)
    return path
