"""ORM models for SafeGuard AI.

Tables: Users, Departments, Incidents, Tickets, Notifications, Reports, AuditLogs.
"""
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(255))
    hashed_password: Mapped[str] = mapped_column(String(255))
    # role: worker | manager | safety_officer | admin
    role: Mapped[str] = mapped_column(String(50), default="worker")
    department: Mapped[str] = mapped_column(String(100), default="Operations")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    contact_email: Mapped[str] = mapped_column(String(255), default="")
    # average minutes to acknowledge a ticket
    avg_response_minutes: Mapped[int] = mapped_column(Integer, default=60)


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    department: Mapped[str] = mapped_column(String(100), default="Operations")
    machine_name: Mapped[str] = mapped_column(String(100), default="")
    location: Mapped[str] = mapped_column(String(150), default="")
    photo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    reported_severity: Mapped[str | None] = mapped_column(String(20), nullable=True)

    occurred_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    reported_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )

    # ---- AI Agent outputs ----
    status: Mapped[str] = mapped_column(String(30), default="ANALYZING")
    severity: Mapped[str | None] = mapped_column(String(20), nullable=True)
    risk_score: Mapped[int] = mapped_column(Integer, default=0)
    category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    hazards: Mapped[list | None] = mapped_column(JSON, nullable=True)
    operational_impact: Mapped[str | None] = mapped_column(Text, nullable=True)
    safety_impact: Mapped[str | None] = mapped_column(Text, nullable=True)
    corrective_actions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    preventive_actions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    ppe_recommendations: Mapped[list | None] = mapped_column(JSON, nullable=True)
    requires_shutdown: Mapped[bool] = mapped_column(default=False)
    executive_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    technical_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    inspection_checklist: Mapped[list | None] = mapped_column(JSON, nullable=True)
    assigned_department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    analysis_engine: Mapped[str | None] = mapped_column(String(50), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=_utcnow, onupdate=_utcnow
    )

    tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="incident", cascade="all, delete-orphan"
    )
    notifications: Mapped[list["Notification"]] = relationship(
        back_populates="incident", cascade="all, delete-orphan"
    )
    reports: Mapped[list["Report"]] = relationship(
        back_populates="incident", cascade="all, delete-orphan"
    )


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ticket_number: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    incident_id: Mapped[int] = mapped_column(ForeignKey("incidents.id"))
    priority: Mapped[str] = mapped_column(String(20), default="MEDIUM")
    assigned_department: Mapped[str] = mapped_column(String(100), default="Maintenance")
    status: Mapped[str] = mapped_column(String(30), default="OPEN")
    estimated_response_minutes: Mapped[int] = mapped_column(Integer, default=60)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    incident: Mapped["Incident"] = relationship(back_populates="tickets")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    incident_id: Mapped[int | None] = mapped_column(
        ForeignKey("incidents.id"), nullable=True
    )
    # type: manager | department | maintenance | dashboard | email
    type: Mapped[str] = mapped_column(String(40), default="dashboard")
    title: Mapped[str] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(Text)
    target: Mapped[str] = mapped_column(String(150), default="")
    is_read: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)

    incident: Mapped["Incident"] = relationship(back_populates="notifications")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    incident_id: Mapped[int] = mapped_column(ForeignKey("incidents.id"))
    file_path: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)

    incident: Mapped["Incident"] = relationship(back_populates="reports")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor: Mapped[str] = mapped_column(String(100), default="system")
    action: Mapped[str] = mapped_column(String(150))
    entity: Mapped[str] = mapped_column(String(100), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
