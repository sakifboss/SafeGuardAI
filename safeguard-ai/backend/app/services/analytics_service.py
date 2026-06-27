"""Analytics & dashboard aggregation queries."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Incident, Ticket


def dashboard_summary(db: Session) -> dict:
    total = db.query(Incident).count()
    critical = db.query(Incident).filter(Incident.severity == "CRITICAL").count()
    open_tickets = db.query(Ticket).filter(Ticket.status == "OPEN").count()
    closed_tickets = db.query(Ticket).filter(Ticket.status == "CLOSED").count()
    shutdowns = db.query(Incident).filter(Incident.requires_shutdown.is_(True)).count()

    risk_rows = (
        db.query(Incident.severity, func.count(Incident.id))
        .group_by(Incident.severity).all()
    )
    risk_distribution = [
        {"name": (sev or "PENDING"), "value": cnt} for sev, cnt in risk_rows
    ]

    dept_rows = (
        db.query(Incident.assigned_department, func.count(Incident.id))
        .group_by(Incident.assigned_department).all()
    )
    department_stats = [
        {"name": (d or "Unassigned"), "value": cnt} for d, cnt in dept_rows
    ]

    recent = (
        db.query(Incident).order_by(Incident.created_at.desc()).limit(6).all()
    )
    recent_incidents = [
        {
            "id": i.id, "title": i.title, "severity": i.severity,
            "category": i.category, "status": i.status,
            "created_at": i.created_at.isoformat(),
        }
        for i in recent
    ]

    return {
        "total_incidents": total,
        "critical_incidents": critical,
        "open_tickets": open_tickets,
        "closed_tickets": closed_tickets,
        "shutdowns_recommended": shutdowns,
        "risk_distribution": risk_distribution,
        "department_stats": department_stats,
        "recent_incidents": recent_incidents,
    }


def analytics(db: Session) -> dict:
    incidents = db.query(Incident).all()

    # Monthly incident counts
    monthly: dict[str, int] = defaultdict(int)
    critical_monthly: dict[str, int] = defaultdict(int)
    for i in incidents:
        key = i.created_at.strftime("%Y-%m")
        monthly[key] += 1
        if i.severity == "CRITICAL":
            critical_monthly[key] += 1
    months = sorted(monthly.keys())
    monthly_incidents = [
        {"month": m, "incidents": monthly[m], "critical": critical_monthly[m]}
        for m in months
    ]

    # Risk by department
    by_dept: dict[str, Counter] = defaultdict(Counter)
    for i in incidents:
        by_dept[i.assigned_department or "Unassigned"][i.severity or "PENDING"] += 1
    risk_by_department = [
        {"department": d, **dict(c)} for d, c in by_dept.items()
    ]

    # Categories
    cats = Counter(i.category or "Uncategorized" for i in incidents)
    incident_categories = [{"name": k, "value": v} for k, v in cats.items()]

    # Tickets open vs closed
    open_t = db.query(Ticket).filter(Ticket.status == "OPEN").count()
    closed_t = db.query(Ticket).filter(Ticket.status == "CLOSED").count()
    ticket_status = [
        {"name": "Open", "value": open_t},
        {"name": "Closed", "value": closed_t},
    ]

    return {
        "monthly_incidents": monthly_incidents,
        "risk_by_department": risk_by_department,
        "incident_categories": incident_categories,
        "ticket_status": ticket_status,
        "generated_at": datetime.utcnow().isoformat(),
    }
