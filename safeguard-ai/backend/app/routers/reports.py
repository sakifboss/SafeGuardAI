"""Reports + Departments endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Department, Report
from app.schemas import DepartmentOut

router = APIRouter(prefix="/api", tags=["reports"])


@router.get("/reports")
def list_reports(db: Session = Depends(get_db)):
    rows = db.query(Report).order_by(Report.created_at.desc()).all()
    return [
        {"id": r.id, "incident_id": r.incident_id,
         "created_at": r.created_at.isoformat(),
         "download_url": f"/api/incident/{r.incident_id}/report"}
        for r in rows
    ]


@router.get("/departments", response_model=list[DepartmentOut])
def list_departments(db: Session = Depends(get_db)):
    return db.query(Department).order_by(Department.name).all()
