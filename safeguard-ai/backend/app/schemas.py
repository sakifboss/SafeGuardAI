"""Pydantic v2 schemas for API request/response payloads."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --------------------------------------------------------------------------- #
# Auth
# --------------------------------------------------------------------------- #
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str = Field(min_length=6)
    role: str = "worker"
    department: str = "Operations"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    role: str
    department: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --------------------------------------------------------------------------- #
# Incidents
# --------------------------------------------------------------------------- #
class IncidentCreate(BaseModel):
    title: str
    description: str
    department: str = "Operations"
    machine_name: str = ""
    location: str = ""
    photo_url: str | None = None
    reported_severity: str | None = None
    occurred_at: datetime | None = None


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_number: str
    incident_id: int
    priority: str
    assigned_department: str
    status: str
    estimated_response_minutes: int
    created_at: datetime
    closed_at: datetime | None = None


class IncidentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    department: str
    machine_name: str
    location: str
    photo_url: str | None
    occurred_at: datetime
    status: str
    severity: str | None
    risk_score: int
    category: str | None
    hazards: list | None
    operational_impact: str | None
    safety_impact: str | None
    corrective_actions: list | None
    preventive_actions: list | None
    ppe_recommendations: list | None
    requires_shutdown: bool
    executive_summary: str | None
    technical_summary: str | None
    inspection_checklist: list | None
    assigned_department: str | None
    analysis_engine: str | None
    created_at: datetime
    updated_at: datetime
    tickets: list[TicketOut] = []


class IncidentListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    department: str
    machine_name: str
    location: str
    status: str
    severity: str | None
    risk_score: int
    category: str | None
    requires_shutdown: bool
    created_at: datetime


# --------------------------------------------------------------------------- #
# Analytics / Dashboard
# --------------------------------------------------------------------------- #
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    incident_id: int | None
    type: str
    title: str
    message: str
    target: str
    is_read: bool
    created_at: datetime


class DepartmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str
    contact_email: str
    avg_response_minutes: int


class AnalysisResult(BaseModel):
    """The structured JSON contract returned by the AI safety agent."""

    category: str
    severity: str
    risk_score: int
    hazards: list[str]
    operational_impact: str
    safety_impact: str
    corrective_actions: list[str]
    preventive_actions: list[str]
    ppe_recommendations: list[str]
    requires_shutdown: bool
    assigned_department: str
    executive_summary: str
    technical_summary: str
    inspection_checklist: list[str]
    analysis_engine: str = "offline"
