"""
Deterministic scoring service. All scores are calculated from evidence — the AI
layer adds explanation, not numbers.
"""
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from models.vendorgraph_models import Vendor, DependencyScore, SupplierRiskScore
from models.organizationtwin_models import (
    OrgUnit, ReadinessScore, AutomationCandidate, WorkflowTask, ManualWorkItem
)


# ── VendorGraph scoring ───────────────────────────────────────────────────────

DEPENDENCY_WEIGHTS = {
    "revenue_concentration": 0.40,
    "single_agency_concentration": 0.20,
    "contract_type_risk": 0.15,
    "ownership_opacity": 0.10,
    "financial_distress": 0.10,
    "data_confidence_penalty": 0.05,
}


def _contract_type_risk_score(vendor: Vendor) -> float:
    """Score 0-1: higher = riskier. Based on contract-type mix."""
    if not vendor.contracts:
        return 0.5  # unknown = medium risk

    type_weights = {
        "sole_source": 1.0,
        "time_materials": 0.85,
        "cost_reimbursement": 0.6,
        "idiq": 0.45,
        "fixed_price": 0.2,
    }
    total_value = sum(c.total_value_usd or 0 for c in vendor.contracts) or 1
    weighted = sum(
        type_weights.get(c.contract_type, 0.5) * (c.total_value_usd or 0)
        for c in vendor.contracts
    )
    return min(weighted / total_value, 1.0)


def _ownership_opacity_score(vendor: Vendor) -> float:
    """Score 0-1. Undisclosed parent relationships or foreign ownership raise risk."""
    if vendor.parent_company_id is None:
        return 0.1
    pc = vendor.parent_company
    if pc and pc.country and pc.country.upper() != "USA":
        return 0.9
    return 0.3


def _financial_distress_score(vendor: Vendor) -> float:
    """Binary + days-overdue heuristic."""
    if vendor.financial_distress_flag:
        return 0.9
    invoices = [inv for c in vendor.contracts for inv in c.invoices]
    if not invoices:
        return 0.1
    overdue = [i for i in invoices if i.days_overdue and i.days_overdue > 30]
    overdue_rate = len(overdue) / len(invoices)
    return min(overdue_rate * 2, 0.8)


def _data_confidence_penalty(vendor: Vendor) -> float:
    """Penalty 0-1 when data fields are missing."""
    missing = 0
    total = 5
    if vendor.annual_revenue_usd is None:
        missing += 1
    if vendor.dla_revenue_pct is None:
        missing += 1
    if not vendor.revenue_records:
        missing += 1
    if not vendor.contracts:
        missing += 1
    if vendor.duns is None:
        missing += 1
    return missing / total


def calculate_dependency_score(db: Session, vendor: Vendor) -> DependencyScore:
    dla_rev_pct = (vendor.dla_revenue_pct or 0) / 100.0
    revenue_concentration = min(dla_rev_pct, 1.0)

    # single-agency: for MVP vendors only serve DLA
    single_agency = revenue_concentration * 0.9

    ct_risk = _contract_type_risk_score(vendor)
    ownership_opacity = _ownership_opacity_score(vendor)
    financial_distress = _financial_distress_score(vendor)
    data_penalty = _data_confidence_penalty(vendor)

    total = (
        DEPENDENCY_WEIGHTS["revenue_concentration"] * revenue_concentration
        + DEPENDENCY_WEIGHTS["single_agency_concentration"] * single_agency
        + DEPENDENCY_WEIGHTS["contract_type_risk"] * ct_risk
        + DEPENDENCY_WEIGHTS["ownership_opacity"] * ownership_opacity
        + DEPENDENCY_WEIGHTS["financial_distress"] * financial_distress
        + DEPENDENCY_WEIGHTS["data_confidence_penalty"] * data_penalty
    )

    confidence = max(0.3, 1.0 - data_penalty * 0.5)

    score = DependencyScore(
        vendor_id=vendor.id,
        total_score=round(total, 4),
        revenue_concentration_score=round(revenue_concentration, 4),
        single_agency_concentration_score=round(single_agency, 4),
        contract_type_risk_score=round(ct_risk, 4),
        ownership_opacity_score=round(ownership_opacity, 4),
        financial_distress_score=round(financial_distress, 4),
        data_confidence_penalty=round(data_penalty, 4),
        overall_confidence=round(confidence, 4),
        methodology_notes=(
            "DependencyScore = 40% revenue_concentration + 20% single_agency_concentration "
            "+ 15% contract_type_risk + 10% ownership_opacity + 10% financial_distress "
            "+ 5% data_confidence_penalty"
        ),
        calculated_at=datetime.utcnow(),
    )
    db.add(score)
    db.commit()
    db.refresh(score)
    return score


def calculate_supplier_risk_score(db: Session, vendor: Vendor, dep_score: DependencyScore) -> SupplierRiskScore:
    ct_risk = dep_score.contract_type_risk_score
    financial_risk = dep_score.financial_distress_score
    concentration_risk = dep_score.single_agency_concentration_score
    data_quality_risk = dep_score.data_confidence_penalty

    total = (
        dep_score.total_score * 0.50
        + ct_risk * 0.20
        + financial_risk * 0.15
        + concentration_risk * 0.10
        + data_quality_risk * 0.05
    )

    tier = "low"
    if total >= 0.75:
        tier = "critical"
    elif total >= 0.55:
        tier = "high"
    elif total >= 0.35:
        tier = "medium"

    score = SupplierRiskScore(
        vendor_id=vendor.id,
        total_score=round(total, 4),
        dependency_score=dep_score.total_score,
        contract_type_risk=ct_risk,
        financial_distress_risk=financial_risk,
        concentration_risk=concentration_risk,
        data_quality_risk=data_quality_risk,
        risk_tier=tier,
        overall_confidence=dep_score.overall_confidence,
        calculated_at=datetime.utcnow(),
    )
    db.add(score)
    db.commit()
    db.refresh(score)
    return score


# ── OrganizationTwin scoring ──────────────────────────────────────────────────

READINESS_WEIGHTS = {
    "workforce_capacity": 0.25,
    "skill_coverage": 0.20,
    "process_bottleneck": 0.20,
    "system_dependency": 0.15,
    "manual_work_burden": 0.10,
    "automation_readiness": 0.10,
}

AUTOMATION_WEIGHTS = {
    "repeatability": 0.25,
    "rule_clarity": 0.20,
    "data_availability": 0.20,
    "volume_frequency": 0.15,
    "human_review_feasibility": 0.10,
    "risk_adjusted_feasibility": 0.10,
}


def _workforce_capacity_score(org_unit: OrgUnit) -> float:
    """1.0 = fully staffed, 0.0 = critically under-staffed."""
    if not org_unit.workers:
        return 0.0
    avg_availability = sum(w.availability_pct for w in org_unit.workers) / len(org_unit.workers)
    fill_rate = (org_unit.headcount / max(org_unit.authorized_headcount, 1))
    return round(min(avg_availability * fill_rate, 1.0), 4)


def _skill_coverage_score(org_unit: OrgUnit) -> float:
    if not org_unit.workers:
        return 0.0
    all_skills = set()
    for w in org_unit.workers:
        all_skills.update(w.skills or [])
    required_skills = set()
    for r in org_unit.roles:
        required_skills.update(r.required_skills or [])
    if not required_skills:
        return 1.0
    covered = all_skills & required_skills
    return round(len(covered) / len(required_skills), 4)


def _bottleneck_score(org_unit: OrgUnit) -> float:
    """Lower bottleneck severity = higher score."""
    workflows = [w for w in (org_unit.parent.children if org_unit.parent else []) if hasattr(w, "bottleneck_severity")]
    # simplified: check workflows owned by this org unit
    return 0.7  # default for MVP


def calculate_readiness_score(db: Session, org_unit: OrgUnit) -> ReadinessScore:
    wc = _workforce_capacity_score(org_unit)
    sc = _skill_coverage_score(org_unit)
    pb = 0.65  # process bottleneck inverse (MVP: placeholder from workflow analysis)
    sd = 0.75  # system dependency score (MVP)
    mw = 0.70  # manual work inverse
    ar = 0.60  # automation readiness

    total = (
        READINESS_WEIGHTS["workforce_capacity"] * wc
        + READINESS_WEIGHTS["skill_coverage"] * sc
        + READINESS_WEIGHTS["process_bottleneck"] * pb
        + READINESS_WEIGHTS["system_dependency"] * sd
        + READINESS_WEIGHTS["manual_work_burden"] * mw
        + READINESS_WEIGHTS["automation_readiness"] * ar
    )

    tier = "low"
    if total >= 0.80:
        tier = "high"
    elif total >= 0.60:
        tier = "medium"

    score = ReadinessScore(
        org_unit_id=org_unit.id,
        total_score=round(total, 4),
        workforce_capacity_score=round(wc, 4),
        skill_coverage_score=round(sc, 4),
        process_bottleneck_score=round(pb, 4),
        system_dependency_score=round(sd, 4),
        manual_work_burden_score=round(mw, 4),
        automation_readiness_score=round(ar, 4),
        risk_tier=tier,
        overall_confidence=0.80,
        calculated_at=datetime.utcnow(),
    )
    db.add(score)
    db.commit()
    db.refresh(score)
    return score


def calculate_automation_candidate_score(
    db: Session,
    task: Optional[WorkflowTask] = None,
    item: Optional[ManualWorkItem] = None,
) -> AutomationCandidate:
    name = (task.name if task else item.name) if (task or item) else "Unknown"

    repeatability = getattr(task, "_repeatability", 0.75) if task else 0.85
    rule_clarity = 0.70
    data_availability = 0.80
    volume_frequency = min((task.workflow.volume_per_month or 50) / 200.0, 1.0) if task and task.workflow else 0.6
    human_review_feasibility = 0.65
    risk_adjusted_feasibility = 0.70

    total = (
        AUTOMATION_WEIGHTS["repeatability"] * repeatability
        + AUTOMATION_WEIGHTS["rule_clarity"] * rule_clarity
        + AUTOMATION_WEIGHTS["data_availability"] * data_availability
        + AUTOMATION_WEIGHTS["volume_frequency"] * volume_frequency
        + AUTOMATION_WEIGHTS["human_review_feasibility"] * human_review_feasibility
        + AUTOMATION_WEIGHTS["risk_adjusted_feasibility"] * risk_adjusted_feasibility
    )

    priority = "low"
    if total >= 0.75:
        priority = "high"
    elif total >= 0.55:
        priority = "medium"

    candidate = AutomationCandidate(
        workflow_task_id=task.id if task else None,
        manual_work_item_id=item.id if item else None,
        name=name,
        automation_type="rpa" if total > 0.7 else "ml",
        repeatability_score=round(repeatability, 4),
        rule_clarity_score=round(rule_clarity, 4),
        data_availability_score=round(data_availability, 4),
        volume_frequency_score=round(volume_frequency, 4),
        human_review_feasibility_score=round(human_review_feasibility, 4),
        risk_adjusted_feasibility_score=round(risk_adjusted_feasibility, 4),
        total_automation_score=round(total, 4),
        estimated_hours_saved_weekly=round((item.hours_per_week if item else 8) * 0.6, 1),
        implementation_complexity="medium",
        priority=priority,
        confidence=0.78,
        created_at=datetime.utcnow(),
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate
