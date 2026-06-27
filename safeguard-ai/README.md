# 🛡️ SafeGuard AI

### Autonomous AI Safety Compliance & Incident Response Agent

> Built for the 24-hour Hybrid Hackathon — *"Build AI agents that solve a real operational problem for the American Industrial Revolution."*

SafeGuard AI is **not a chatbot**. It is an autonomous agent that takes a single
factory incident report and runs an end-to-end safety workflow: it reasons about
hazards, scores risk, decides severity, generates corrective & preventive
actions, recommends PPE and shutdowns, opens a maintenance ticket, routes it to
the right department, notifies managers, generates a professional PDF report,
and updates the live dashboard — automatically.

---

## ✨ Why it's different

| Manual today | With SafeGuard AI |
|---|---|
| Reports written & triaged by hand | Worker types one paragraph |
| Severity guessed inconsistently | Deterministic, safety-first risk scoring |
| Tickets created late | Ticket auto-created & routed in <1s |
| Managers notified hours later | Instant manager + department notifications |
| Reports take hours to write | Professional PDF generated automatically |

---

## 🧠 The Agent

The agent is orchestrated by a **LangGraph state machine**:

```
intake → analyze → assess_risk → plan_response → route_department
       → create_ticket → notify → finalize
```

Reasoning runs on **Qwen2.5:3B via Ollama** when available. If Ollama is not
running, the agent **transparently falls back to a deterministic rule-based
safety engine** that returns the same structured JSON — so the live demo works
on any laptop, with no GPU and no network.

The agent is constrained by a strict system prompt: it must always return valid
JSON, never expose chain-of-thought, and always bias toward worker safety
(life-threatening categories can never be rated LOW).

---

## 🏗️ Tech Stack

**Backend** — FastAPI · Python 3.11 · SQLAlchemy 2 · Pydantic v2 · SQLite ·
LangGraph · JWT · ReportLab (PDF) · Background Tasks
**Frontend** — Next.js 15 (App Router) · TypeScript · TailwindCSS ·
Framer Motion · Recharts · React Hook Form · Lucide Icons
**AI** — Qwen2.5:3B (Ollama) + deterministic offline fallback engine

---

## 🚀 Quick Start

### Option A — Docker (one command)

```bash
docker compose up --build
```

- Frontend → http://localhost:3000
- Backend docs → http://localhost:8000/docs

The backend seeds sample data on first boot.

### Option B — Run locally

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed                 # creates DB + demo data
uvicorn app.main:app --reload      # http://localhost:8000
```

**Frontend**
```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev                        # http://localhost:3000
```

**(Optional) Real LLM via Ollama**
```bash
ollama pull qwen2.5:3b
ollama serve
```
The agent detects Ollama automatically. Without it, the offline engine runs.

---

## 🎬 Demo Flow

1. Go to **Report Incident**.
2. Enter: *"Oil is leaking from Machine A12 and workers almost slipped."*
3. Submit. Within ~1 second the agent returns:
   - Category: **Slip/Fall**
   - Severity: **HIGH** (risk score ~78/100)
   - **Equipment shutdown recommended** (lockout/tagout)
   - Department: **Maintenance**
   - Corrective + preventive actions, PPE, inspection checklist
   - A downloadable **PDF report**
4. The **Dashboard** and **Analytics** update instantly.

Demo logins (password `password123`): `manager@factory.local`,
`officer@factory.local`, `admin@factory.local`, `worker@factory.local`.

---

## 📡 API Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/incident` | Submit incident (agent runs in background) |
| POST | `/api/analyze` | Re-run the agent synchronously |
| GET | `/api/incidents` | List w/ search, filter, sort, pagination |
| GET | `/api/incident/{id}` | Full incident detail |
| GET | `/api/incident/{id}/report` | Download PDF report |
| GET | `/api/tickets` · PATCH `/api/ticket/{id}` | Tickets |
| GET | `/api/dashboard` | Dashboard aggregates |
| GET | `/api/analytics` | Chart data |
| GET | `/api/notifications` | Notifications |
| GET | `/api/reports` · `/api/departments` | Reports & departments |
| POST | `/api/auth/register` · `/api/auth/login` · GET `/api/auth/me` | Auth (JWT, RBAC) |

Interactive docs at `/docs`.

---

## 📁 Project Structure

```
safeguard-ai/
├── backend/
│   └── app/
│       ├── main.py            # FastAPI app + router wiring
│       ├── config.py          # env-based settings
│       ├── database.py        # SQLAlchemy engine/session
│       ├── models.py          # 7 tables (Users, Incidents, Tickets, …)
│       ├── schemas.py         # Pydantic contracts
│       ├── seed.py            # demo data + analyzed incidents
│       ├── auth/security.py   # JWT + bcrypt + RBAC
│       ├── agents/
│       │   ├── prompts.py     # system prompt + JSON contract
│       │   ├── llm_client.py  # Ollama + offline safety engine
│       │   └── safety_agent.py# LangGraph state machine
│       ├── services/          # incident, notification, analytics
│       ├── pdf/report_generator.py
│       └── routers/           # one module per resource
└── frontend/
    └── src/
        ├── app/               # landing, dashboard, report, incidents, analytics
        ├── components/        # navbar, cards, badges
        └── lib/               # typed API client + helpers
```

---

## 🗄️ Database Tables

`Users` · `Departments` · `Incidents` · `Tickets` · `Notifications` ·
`Reports` · `AuditLogs`

## 🔐 Roles

`worker` · `manager` · `safety_officer` · `admin` (role-based access via JWT)

---

## 🧩 Design Notes

- **Bulletproof demo:** the offline engine guarantees a valid analysis even with
  no model server, so judging never depends on network/GPU.
- **Safety-first overrides:** Fire/Chemical/Electrical incidents can never be
  rated LOW and force a shutdown recommendation.
- **Clean architecture:** routers → services → repositories/models, agents and
  workflows isolated from transport and persistence.

---

*SafeGuard AI — turning incident reports into instant, auditable safety action.*
