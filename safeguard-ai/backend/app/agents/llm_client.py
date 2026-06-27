"""LLM client for the SafeGuard agent.

Primary path:  Qwen2.5:3B served locally by Ollama (HTTP).
Fallback path: a deterministic, rule-based industrial-safety engine that
produces the same structured JSON. This guarantees the agent ALWAYS returns a
valid analysis even with no GPU / no Ollama / no network — which keeps the live
demo bulletproof.
"""
from __future__ import annotations

import json
import re

import httpx

from app.agents.prompts import (
    DEPARTMENTS,
    HAZARD_CATEGORIES,
    RISK_LEVELS,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from app.config import settings

# --------------------------------------------------------------------------- #
# Keyword → hazard knowledge base used by the offline engine and to repair LLM
# output. Each rule: (category, severity_weight, [keywords], [ppe], shutdown)
# --------------------------------------------------------------------------- #
_RULES = [
    ("Slip/Fall", 3, ["oil", "leak", "spill", "wet", "slip", "slippery", "puddle", "grease"],
     ["Non-slip footwear", "Hi-vis vest"], True),
    ("Electrical", 4, ["electric", "shock", "spark", "wiring", "voltage", "exposed wire", "short circuit", "live wire"],
     ["Insulated gloves", "Arc-flash suit", "Safety goggles"], True),
    ("Fire", 4, ["fire", "smoke", "flame", "burning", "ignite", "overheat", "explosion"],
     ["Fire-resistant clothing", "Respirator"], True),
    ("Chemical", 4, ["chemical", "acid", "fumes", "toxic", "gas", "corrosive", "solvent", "vapor"],
     ["Chemical-resistant gloves", "Full-face respirator", "Apron"], True),
    ("Mechanical", 3, ["gear", "belt", "crush", "pinch", "jam", "rotating", "conveyor", "press", "blade", "amputation"],
     ["Cut-resistant gloves", "Safety goggles"], True),
    ("Machine Safety", 3, ["guard", "interlock", "lockout", "tagout", "malfunction", "robot", "safety guard"],
     ["Safety goggles", "Steel-toe boots"], False),
    ("PPE", 2, ["no helmet", "without gloves", "missing ppe", "no goggles", "no mask",
                "hard hat", "without a hard hat", "no gloves", "without ppe"],
     ["Hard hat", "Safety gloves", "Goggles"], False),
    ("Environmental", 2, ["noise", "dust", "heat stress", "ventilation", "temperature", "humidity"],
     ["Ear protection", "Dust mask"], False),
    ("Ergonomics", 1, ["lifting", "strain", "posture", "repetitive", "back pain"],
     ["Back support belt"], False),
    ("Fire", 4, ["gas leak"], ["Respirator"], True),
]

_DEPT_MAP = {
    "Electrical": "Electrical",
    "Mechanical": "Mechanical",
    "Machine Safety": "Maintenance",
    "Slip/Fall": "Maintenance",
    "Fire": "Emergency Response",
    "Chemical": "Emergency Response",
    "PPE": "Safety",
    "Environmental": "Operations",
    "Ergonomics": "Safety",
    "Operational": "Operations",
    "Other": "Safety",
}

_SEVERITY_CUES = {
    "CRITICAL": ["death", "fatal", "explosion", "electrocut", "amputation", "unconscious", "fire spreading", "multiple injured"],
    "HIGH": ["injured", "burn", "almost slipped", "near miss", "shock", "fall", "trapped", "leak", "hospital"],
    "MEDIUM": ["minor", "small", "warning", "malfunction", "smell"],
}


def _score_to_level(score: int) -> str:
    if score >= 80:
        return "CRITICAL"
    if score >= 55:
        return "HIGH"
    if score >= 30:
        return "MEDIUM"
    return "LOW"


def offline_analyze(incident: dict) -> dict:
    """Deterministic safety analysis used as fallback / repair baseline."""
    text = f"{incident.get('title','')} {incident.get('description','')}".lower()

    matched: list[tuple] = []
    hazards: list[str] = []
    ppe: set[str] = set()
    base_score = 10

    for category, weight, kws, ppe_items, shutdown in _RULES:
        if any(k in text for k in kws):
            matched.append((category, weight, shutdown))
            hit = next(k for k in kws if k in text)
            hazards.append(f"{category} hazard linked to '{hit}'")
            ppe.update(ppe_items)
            base_score += weight * 12

    # Severity cue boost: apply only the single highest matched level (no stacking)
    cue_boost = {"CRITICAL": 55, "HIGH": 32, "MEDIUM": 12}
    for level in ("CRITICAL", "HIGH", "MEDIUM"):
        if any(c in text for c in _SEVERITY_CUES[level]):
            base_score += cue_boost[level]
            break

    # Honour worker-reported severity as a floor
    reported = (incident.get("reported_severity") or "").upper()
    if reported in RISK_LEVELS:
        base_score = max(base_score, {"LOW": 20, "MEDIUM": 45, "HIGH": 65, "CRITICAL": 85}[reported])

    risk_score = max(0, min(100, base_score))
    severity = _score_to_level(risk_score)

    if not matched:
        category = "Operational"
        hazards = ["Unspecified operational hazard requiring inspection"]
        requires_shutdown = severity in ("HIGH", "CRITICAL")
    else:
        # most severe matched rule wins the category
        matched.sort(key=lambda m: m[1], reverse=True)
        category = matched[0][0]
        requires_shutdown = any(m[2] for m in matched) and severity in ("HIGH", "CRITICAL")

    department = _DEPT_MAP.get(category, "Safety")
    if not ppe:
        ppe.update(["Safety goggles", "Steel-toe boots", "Gloves"])

    corrective = [
        "Cordon off and place clear warning signage around the affected area.",
    ]
    if requires_shutdown:
        corrective.insert(0, f"Initiate immediate lockout/tagout shutdown of {incident.get('machine_name') or 'the equipment'}.")
    corrective += [
        "Dispatch the assigned department to contain the hazard at source.",
        "Verify all nearby workers are accounted for and unharmed.",
    ]

    preventive = [
        "Add this failure mode to the preventive-maintenance schedule.",
        "Conduct a toolbox-talk briefing for the shift on this hazard.",
        "Review and update the standard operating procedure for the machine.",
    ]

    checklist = [
        f"Confirm hazard at {incident.get('location') or 'the location'} is fully neutralized.",
        "Verify corrective actions were completed and signed off.",
        "Inspect related equipment for the same defect.",
        "Re-train affected workers on the correct procedure.",
        "Close out the maintenance ticket only after sign-off.",
    ]

    op_impact = (
        f"Likely downtime on {incident.get('machine_name') or 'the affected line'}; "
        "production may be paused until the hazard is cleared."
        if requires_shutdown
        else "Limited operational disruption expected if corrected promptly."
    )
    safety_impact = (
        "Direct risk of serious worker injury — immediate intervention required."
        if severity in ("HIGH", "CRITICAL")
        else "Moderate risk to worker safety; corrective action advised."
    )

    return {
        "category": category,
        "severity": severity,
        "risk_score": risk_score,
        "hazards": hazards,
        "operational_impact": op_impact,
        "safety_impact": safety_impact,
        "corrective_actions": corrective,
        "preventive_actions": preventive,
        "ppe_recommendations": sorted(ppe),
        "requires_shutdown": requires_shutdown,
        "assigned_department": department,
        "executive_summary": (
            f"A {severity} {category.lower()} incident was reported at "
            f"{incident.get('location') or 'the facility'}. "
            + ("Equipment shutdown has been recommended. " if requires_shutdown else "")
            + f"The {department} department has been assigned to respond."
        ),
        "technical_summary": (
            f"Detected hazards: {', '.join(hazards)}. Computed risk score "
            f"{risk_score}/100 ({severity}). "
            f"Recommended PPE: {', '.join(sorted(ppe))}."
        ),
        "inspection_checklist": checklist,
        "analysis_engine": "offline",
    }


# --------------------------------------------------------------------------- #
# Output validation / repair — guarantees a schema-valid dict.
# --------------------------------------------------------------------------- #
def _coerce_list(value) -> list[str]:
    if isinstance(value, list):
        return [str(v) for v in value if str(v).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def validate_and_repair(data: dict, incident: dict) -> dict:
    """Force LLM output to satisfy the schema, falling back per-field."""
    fb = offline_analyze(incident)
    out: dict = {}

    cat = data.get("category")
    out["category"] = cat if cat in HAZARD_CATEGORIES else fb["category"]

    sev = str(data.get("severity", "")).upper()
    out["severity"] = sev if sev in RISK_LEVELS else fb["severity"]

    try:
        out["risk_score"] = max(0, min(100, int(data.get("risk_score", fb["risk_score"]))))
    except (TypeError, ValueError):
        out["risk_score"] = fb["risk_score"]

    out["hazards"] = _coerce_list(data.get("hazards")) or fb["hazards"]
    out["operational_impact"] = str(data.get("operational_impact") or fb["operational_impact"])
    out["safety_impact"] = str(data.get("safety_impact") or fb["safety_impact"])
    out["corrective_actions"] = _coerce_list(data.get("corrective_actions")) or fb["corrective_actions"]
    out["preventive_actions"] = _coerce_list(data.get("preventive_actions")) or fb["preventive_actions"]
    out["ppe_recommendations"] = _coerce_list(data.get("ppe_recommendations")) or fb["ppe_recommendations"]
    out["requires_shutdown"] = bool(data.get("requires_shutdown", fb["requires_shutdown"]))

    dept = data.get("assigned_department")
    out["assigned_department"] = dept if dept in DEPARTMENTS else fb["assigned_department"]

    out["executive_summary"] = str(data.get("executive_summary") or fb["executive_summary"])
    out["technical_summary"] = str(data.get("technical_summary") or fb["technical_summary"])
    out["inspection_checklist"] = _coerce_list(data.get("inspection_checklist")) or fb["inspection_checklist"]

    # Safety-first override: never allow a life-threatening category to stay LOW.
    if out["category"] in ("Fire", "Chemical", "Electrical") and out["severity"] == "LOW":
        out["severity"] = "HIGH"
        out["requires_shutdown"] = True

    out["analysis_engine"] = data.get("analysis_engine", "ollama")
    return out


def _extract_json(raw: str) -> dict | None:
    """Pull the first JSON object out of an LLM response, tolerating noise."""
    raw = raw.strip()
    raw = re.sub(r"^```(json)?|```$", "", raw, flags=re.MULTILINE).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None
    return None


def call_ollama(incident: dict) -> dict | None:
    """Call Qwen2.5 via Ollama. Returns repaired dict or None on failure."""
    if not settings.ollama_enabled:
        return None
    payload = {
        "model": settings.ollama_model,
        "system": SYSTEM_PROMPT,
        "prompt": build_user_prompt(incident),
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.1},
    }
    try:
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(f"{settings.ollama_base_url}/api/generate", json=payload)
            resp.raise_for_status()
            raw = resp.json().get("response", "")
        data = _extract_json(raw)
        if data is None:
            return None
        repaired = validate_and_repair(data, incident)
        repaired["analysis_engine"] = f"ollama:{settings.ollama_model}"
        return repaired
    except Exception:  # network down, model missing, timeout, etc.
        return None


def analyze_incident(incident: dict) -> dict:
    """Main entrypoint: try the LLM, gracefully fall back to the offline engine."""
    result = call_ollama(incident)
    if result is not None:
        return result
    return offline_analyze(incident)
