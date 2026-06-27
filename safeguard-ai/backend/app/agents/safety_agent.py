"""LangGraph state machine for the SafeGuard incident-response workflow.

Graph:
    intake -> analyze -> assess_risk -> plan_response -> route_department
           -> create_ticket -> notify -> finalize

Each node mutates a shared `AgentState`. The graph is compiled once and reused.
If `langgraph` is not installed the module exposes a functional fallback runner
with identical semantics so the rest of the app keeps working.
"""
from __future__ import annotations

from typing import Any, TypedDict

from app.agents.llm_client import analyze_incident


class AgentState(TypedDict, total=False):
    incident: dict          # raw incident input
    analysis: dict          # structured AI analysis
    ticket: dict            # derived maintenance ticket
    notifications: list     # generated notifications
    log: list               # human-readable trace of agent decisions


# --------------------------------------------------------------------------- #
# Node implementations
# --------------------------------------------------------------------------- #
def node_intake(state: AgentState) -> AgentState:
    state.setdefault("log", []).append("Intake: incident report received and validated.")
    return state


def node_analyze(state: AgentState) -> AgentState:
    """Run the LLM (or offline) reasoning to produce structured analysis."""
    analysis = analyze_incident(state["incident"])
    state["analysis"] = analysis
    state["log"].append(
        f"Analysis: category={analysis['category']} via {analysis['analysis_engine']}."
    )
    return state


def node_assess_risk(state: AgentState) -> AgentState:
    a = state["analysis"]
    state["log"].append(
        f"Risk assessment: severity={a['severity']} score={a['risk_score']}/100 "
        f"shutdown={a['requires_shutdown']}."
    )
    return state


def node_plan_response(state: AgentState) -> AgentState:
    a = state["analysis"]
    state["log"].append(
        f"Response plan: {len(a['corrective_actions'])} corrective + "
        f"{len(a['preventive_actions'])} preventive actions generated."
    )
    return state


def node_route_department(state: AgentState) -> AgentState:
    dept = state["analysis"]["assigned_department"]
    state["log"].append(f"Routing: assigned to {dept} department.")
    return state


def _priority_from_severity(severity: str) -> tuple[str, int]:
    return {
        "CRITICAL": ("CRITICAL", 15),
        "HIGH": ("HIGH", 30),
        "MEDIUM": ("MEDIUM", 120),
        "LOW": ("LOW", 480),
    }.get(severity, ("MEDIUM", 120))


def node_create_ticket(state: AgentState) -> AgentState:
    a = state["analysis"]
    priority, eta = _priority_from_severity(a["severity"])
    state["ticket"] = {
        "priority": priority,
        "assigned_department": a["assigned_department"],
        "estimated_response_minutes": eta,
        "status": "OPEN",
    }
    state["log"].append(f"Ticket: created with priority={priority}, ETA={eta} min.")
    return state


def node_notify(state: AgentState) -> AgentState:
    a = state["analysis"]
    incident = state["incident"]
    title = incident.get("title", "Incident")
    notes: list[dict[str, Any]] = [
        {
            "type": "manager",
            "title": f"[{a['severity']}] {title}",
            "message": a["executive_summary"],
            "target": "Management",
        },
        {
            "type": "department",
            "title": f"Action required: {title}",
            "message": f"Your team ({a['assigned_department']}) has been assigned a {a['severity']} incident.",
            "target": a["assigned_department"],
        },
        {
            "type": "dashboard",
            "title": f"New {a['severity']} incident logged",
            "message": a["technical_summary"],
            "target": "Dashboard",
        },
    ]
    if a["requires_shutdown"]:
        notes.insert(0, {
            "type": "maintenance",
            "title": f"URGENT: Shutdown recommended — {title}",
            "message": "The agent recommends an immediate equipment shutdown (lockout/tagout).",
            "target": "Maintenance",
        })
    state["notifications"] = notes
    state["log"].append(f"Notifications: {len(notes)} messages dispatched.")
    return state


def node_finalize(state: AgentState) -> AgentState:
    state["log"].append("Finalize: persisting incident, ticket, notifications and report.")
    return state


_NODES = [
    node_intake, node_analyze, node_assess_risk, node_plan_response,
    node_route_department, node_create_ticket, node_notify, node_finalize,
]


# --------------------------------------------------------------------------- #
# Compile with LangGraph when available, else a simple sequential runner.
# --------------------------------------------------------------------------- #
def _build_graph():
    try:
        from langgraph.graph import END, START, StateGraph
    except Exception:  # langgraph not installed
        return None

    g = StateGraph(AgentState)
    names = [
        "intake", "analyze", "assess_risk", "plan_response",
        "route_department", "create_ticket", "notify", "finalize",
    ]
    for name, fn in zip(names, _NODES):
        g.add_node(name, fn)
    g.add_edge(START, "intake")
    for a, b in zip(names, names[1:]):
        g.add_edge(a, b)
    g.add_edge("finalize", END)
    return g.compile()


_GRAPH = _build_graph()


def run_workflow(incident: dict) -> AgentState:
    """Execute the full agent workflow for a single incident."""
    init: AgentState = {"incident": incident, "log": []}
    if _GRAPH is not None:
        return _GRAPH.invoke(init)
    # Fallback: run nodes sequentially with identical semantics.
    state = init
    for node in _NODES:
        state = node(state)
    return state
