"""Ticket endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Ticket
from app.schemas import TicketOut

router = APIRouter(prefix="/api", tags=["tickets"])


@router.get("/tickets", response_model=list[TicketOut])
def list_tickets(status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Ticket)
    if status:
        query = query.filter(Ticket.status == status)
    return query.order_by(Ticket.created_at.desc()).all()


@router.patch("/ticket/{ticket_id}", response_model=TicketOut)
def update_ticket(ticket_id: int, status: str, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(404, "Ticket not found")
    ticket.status = status
    if status == "CLOSED":
        ticket.closed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(ticket)
    return ticket
