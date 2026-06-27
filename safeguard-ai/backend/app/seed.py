"""Seed the database with departments, demo users and sample incidents.

Run with:  python -m app.seed
"""
from datetime import datetime, timedelta, timezone

from app.auth.security import hash_password
from app.database import SessionLocal, init_db
from app.models import Department, Incident, User
from app.services.incident_service import process_incident

DEPARTMENTS = [
    ("Safety", "Plant-wide safety oversight", "safety@factory.local", 30),
    ("Maintenance", "Repairs and preventive maintenance", "maint@factory.local", 45),
    ("Mechanical", "Mechanical systems and rotating equipment", "mech@factory.local", 60),
    ("Electrical", "Electrical systems and controls", "elec@factory.local", 40),
    ("Operations", "Day-to-day plant operations", "ops@factory.local", 90),
    ("Production", "Production lines and throughput", "prod@factory.local", 120),
    ("Quality", "Quality assurance and compliance", "qa@factory.local", 120),
    ("Management", "Plant management", "mgmt@factory.local", 30),
    ("Emergency Response", "Emergency and hazmat response", "er@factory.local", 10),
]

USERS = [
    ("worker@factory.local", "Joe Worker", "worker", "Production"),
    ("manager@factory.local", "Maria Manager", "manager", "Management"),
    ("officer@factory.local", "Sam Officer", "safety_officer", "Safety"),
    ("admin@factory.local", "Admin User", "admin", "Management"),
]

SAMPLE_INCIDENTS = [
    {
        "title": "Oil leak near Machine A12",
        "description": "Oil is leaking from Machine A12 and workers almost slipped near the conveyor.",
        "department": "Production", "machine_name": "A12", "location": "Line 3 - Bay B",
    },
    {
        "title": "Exposed live wiring at panel E7",
        "description": "An operator noticed exposed wiring and sparks near electrical panel E7. Burning smell reported.",
        "department": "Operations", "machine_name": "Panel E7", "location": "East Wing",
        "reported_severity": "HIGH",
    },
    {
        "title": "Chemical fumes in mixing room",
        "description": "Strong toxic fumes and a chemical smell from a leaking solvent drum in the mixing room.",
        "department": "Production", "machine_name": "Mixer M2", "location": "Mixing Room",
    },
    {
        "title": "Conveyor guard missing",
        "description": "The safety guard on conveyor belt C4 is missing. Rotating belt exposed, pinch hazard.",
        "department": "Production", "machine_name": "C4", "location": "Line 1",
    },
    {
        "title": "Worker not wearing helmet",
        "description": "A contractor was seen working under the crane without a hard hat or gloves.",
        "department": "Operations", "machine_name": "Crane CR1", "location": "Yard",
    },
]


def run() -> None:
    init_db()
    db = SessionLocal()
    try:
        if db.query(Department).count() == 0:
            for name, desc, email, eta in DEPARTMENTS:
                db.add(Department(name=name, description=desc,
                                  contact_email=email, avg_response_minutes=eta))
            db.commit()
            print(f"Seeded {len(DEPARTMENTS)} departments.")

        if db.query(User).count() == 0:
            for email, name, role, dept in USERS:
                db.add(User(email=email, full_name=name,
                            hashed_password=hash_password("password123"),
                            role=role, department=dept))
            db.commit()
            print(f"Seeded {len(USERS)} users (password: password123).")

        if db.query(Incident).count() == 0:
            now = datetime.now(timezone.utc)
            for idx, s in enumerate(SAMPLE_INCIDENTS):
                inc = Incident(
                    title=s["title"], description=s["description"],
                    department=s["department"], machine_name=s["machine_name"],
                    location=s["location"],
                    reported_severity=s.get("reported_severity"),
                    occurred_at=now - timedelta(days=idx * 3),
                    created_at=now - timedelta(days=idx * 3),
                    status="ANALYZING",
                )
                db.add(inc)
                db.commit()
                db.refresh(inc)
                process_incident(db, inc.id)  # run the agent synchronously
                print(f"  analyzed: {inc.title} -> {inc.severity}")
            print(f"Seeded {len(SAMPLE_INCIDENTS)} analyzed incidents.")
        print("Seed complete.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
