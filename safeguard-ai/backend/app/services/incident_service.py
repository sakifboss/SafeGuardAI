"""Incident service — the orchestration layer.

Takes a created incident, runs the LangGraph agent workflow, then persists the
analysis, ticket, notifications, audit log and PDF report. Designed to run in a
FastAPI BackgroundTask so the worker gets an instant response.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.agents.safety_agent import run_workflow
from app.models import AuditLog, Incident, Report, Ticket
from app.pdf.report_generator import generate_incident_pdf
from app.services.notification_service import persist_notifications


def _ticket_number() -> str:
    return f"SG-{datetime.now():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"


def process_incident(db: Session, incident_id: int) -> None:
    """Run the full autonomous pipeline for one incident (idempotent-ish)."""
    incident = db.get(Incident, incident_id)
    if incident is None:
        return

    payload = {
        "title": incident.title,
        "description": incident.description,
        "department": incident.department,
        "machine_name": incident.machine_name,
        "location": incident.location,
        "reported_severity": incident.reported_severity,
    }

    # 1. Run the agent workflow (LLM reasoning + decisions)
    state = run_workflow(payload)
    analysis = state["analysis"]

    # 2. Persist analysis back onto the incident
    incident.status = "ANALYZED"
    incident.severity = analysis["severity"]
    incident.risk_score = analysis["risk_score"]
    incident.category = analysis["category"]
    incident.hazards = analysis["hazards"]
    incident.operational_impact = analysis["operational_impact"]
    incident.safety_impact = analysis["safety_impact"]
    incident.corrective_actions = analysis["corrective_actions"]
    incident.preventive_actions = analysis["preventive_actions"]
    incident.ppe_recommendations = analysis["ppe_recommendations"]
    incident.requires_shutdown = analysis["requires_shutdown"]
    incident.executive_summary = analysis["executive_summary"]
    incident.technical_summary = analysis["technical_summary"]
    incident.inspection_checklist = analysis["inspection_checklist"]
    incident.assigned_department = analysis["assigned_department"]
    incident.analysis_engine = analysis["analysis_engine"]

    # 3. Create the maintenance ticket
    t = state["ticket"]
    ticket = Ticket(
        ticket_number=_ticket_number(),
        incident_id=incident.id,
        priority=t["priority"],
        assigned_department=t["assigned_department"],
        status="OPEN",
        estimated_response_minutes=t["estimated_response_minutes"],
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    db.refresh(incident)

    # 4. Notifications (in-app + email)
    persist_notifications(db, incident.id, state["notifications"])

    # 5. Generate PDF report
    try:
        path = generate_incident_pdf(incident, ticket)
        db.add(Report(incident_id=incident.id, file_path=path))
    except Exception as exc:  # pragma: no cover
        print(f"[PDF:error] {exc}")

    # 6. Audit trail
    db.add(AuditLog(
        actor="agent",
        action="incident_analyzed",
        entity=f"incident:{incident.id}",
        detail=" | ".join(state.get("log", [])),
    ))

    incident.status = "RESPONDED"
    incident.updated_at = datetime.now(timezone.utc)
    db.commit()
