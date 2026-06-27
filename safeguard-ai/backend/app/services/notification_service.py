"""Notification service — persists in-app notifications and sends email."""
from __future__ import annotations

import smtplib
from email.mime.text import MIMEText

from sqlalchemy.orm import Session

from app.config import settings
from app.models import Notification


def _send_email(to: str, subject: str, body: str) -> None:
    """Send email via SMTP, or log to console when SMTP is not configured."""
    if not settings.smtp_host or not to:
        print(f"[EMAIL:console] to={to or 'n/a'} | {subject}\n{body}\n")
        return
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = settings.email_from
        msg["To"] = to
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
            server.starttls()
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
    except Exception as exc:  # never let email failure break the workflow
        print(f"[EMAIL:error] {exc}")


def persist_notifications(db: Session, incident_id: int, notes: list[dict]) -> list[Notification]:
    """Save agent-generated notifications and fire an email for the manager one."""
    saved: list[Notification] = []
    for n in notes:
        row = Notification(
            incident_id=incident_id,
            type=n["type"],
            title=n["title"],
            message=n["message"],
            target=n.get("target", ""),
        )
        db.add(row)
        saved.append(row)
        if n["type"] in ("manager", "maintenance"):
            _send_email(settings.email_from, n["title"], n["message"])
    db.commit()
    for row in saved:
        db.refresh(row)
    return saved
