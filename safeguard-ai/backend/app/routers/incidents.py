"""Incident endpoints: submit, list, detail, re-analyze, download report."""
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Query,
)
from fastapi.responses import FileResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.models import Incident, Report
from app.schemas import IncidentCreate, IncidentListItem, IncidentOut
from app.services.incident_service import process_incident

router = APIRouter(prefix="/api", tags=["incidents"])


def _run_agent(incident_id: int) -> None:
    """Background task wrapper with its own DB session."""
    db = SessionLocal()
    try:
        process_incident(db, incident_id)
    finally:
        db.close()


@router.post("/incident", response_model=IncidentOut, status_code=201)
def create_incident(
    payload: IncidentCreate,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Submit an incident. The AI agent runs asynchronously in the background."""
    incident = Incident(
        title=payload.title,
        description=payload.description,
        department=payload.department,
        machine_name=payload.machine_name,
        location=payload.location,
        photo_url=payload.photo_url,
        reported_severity=payload.reported_severity,
        occurred_at=payload.occurred_at or datetime.now(timezone.utc),
        status="ANALYZING",
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
    background.add_task(_run_agent, incident.id)
    return incident


@router.post("/analyze", response_model=IncidentOut)
def reanalyze(incident_id: int, db: Session = Depends(get_db)):
    """Synchronously re-run the agent on an existing incident (handy for demos)."""
    if db.get(Incident, incident_id) is None:
        raise HTTPException(404, "Incident not found")
    process_incident(db, incident_id)
    return db.get(Incident, incident_id)


@router.get("/incidents", response_model=list[IncidentListItem])
def list_incidents(
    db: Session = Depends(get_db),
    q: str | None = Query(None, description="Free-text search"),
    severity: str | None = None,
    category: str | None = None,
    status: str | None = None,
    sort: str = Query("created_at", pattern="^(created_at|risk_score|severity)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    query = db.query(Incident)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(
            Incident.title.ilike(like),
            Incident.description.ilike(like),
            Incident.machine_name.ilike(like),
            Incident.location.ilike(like),
        ))
    if severity:
        query = query.filter(Incident.severity == severity)
    if category:
        query = query.filter(Incident.category == category)
    if status:
        query = query.filter(Incident.status == status)

    col = getattr(Incident, sort)
    query = query.order_by(col.asc() if order == "asc" else col.desc())
    return query.offset((page - 1) * page_size).limit(page_size).all()


@router.get("/incident/{incident_id}", response_model=IncidentOut)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(404, "Incident not found")
    return incident


@router.get("/incident/{incident_id}/report")
def download_report(incident_id: int, db: Session = Depends(get_db)):
    report = (
        db.query(Report)
        .filter(Report.incident_id == incident_id)
        .order_by(Report.created_at.desc())
        .first()
    )
    if report is None:
        raise HTTPException(404, "Report not generated yet")
    return FileResponse(
        report.file_path,
        media_type="application/pdf",
        filename=f"incident_{incident_id}_report.pdf",
    )
