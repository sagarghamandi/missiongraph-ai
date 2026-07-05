from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from core.database import get_db
from models.organizationtwin_models import (
    OrgUnit, Role, SyntheticWorker, Workflow, WorkflowTask,
    ManualWorkItem, AutomationCandidate, ReadinessScore, MissionScenario
)
from models.base_models import Scenario, SimulationRun, Recommendation, HumanReview, ReviewStatus, User
from services.scoring_service import calculate_readiness_score, calculate_automation_candidate_score
from services.ai_service import ask_ai
from services.audit_service import log_event
from services.report_service import generate_org_report
from routers.auth import get_current_user

router = APIRouter(prefix="/organizationtwin", tags=["organizationtwin"])


@router.get("/org-units")
def list_org_units(db: Session = Depends(get_db)):
    units = db.query(OrgUnit).all()
    result = []
    for ou in units:
        rs = db.query(ReadinessScore).filter_by(org_unit_id=ou.id).order_by(ReadinessScore.calculated_at.desc()).first()
        result.append({
            "id": ou.id,
            "name": ou.name,
            "code": ou.code,
            "unit_type": ou.unit_type,
            "headcount": ou.headcount,
            "authorized_headcount": ou.authorized_headcount,
            "parent_id": ou.parent_id,
            "readiness_score": rs.total_score if rs else None,
            "risk_tier": rs.risk_tier if rs else "unscored",
            "worker_count": len(ou.workers),
            "role_count": len(ou.roles),
        })
    return {"org_units": result, "total": len(result)}


@router.get("/org-units/{ou_id}")
def get_org_unit(ou_id: str, db: Session = Depends(get_db)):
    ou = db.query(OrgUnit).filter(OrgUnit.id == ou_id).first()
    if not ou:
        raise HTTPException(status_code=404, detail="Org unit not found")

    rs = db.query(ReadinessScore).filter_by(org_unit_id=ou.id).order_by(ReadinessScore.calculated_at.desc()).first()

    workers_data = [
        {
            "id": w.id,
            "worker_id": w.worker_id,
            "grade": w.grade,
            "years_experience": w.years_experience,
            "is_experienced": w.is_experienced,
            "skills": w.skills,
            "availability_pct": w.availability_pct,
            "capacity_utilization": w.capacity_utilization,
        }
        for w in ou.workers
    ]

    roles_data = [
        {
            "id": r.id,
            "title": r.title,
            "grade": r.grade,
            "is_critical": r.is_critical,
            "is_single_point_of_failure": r.is_single_point_of_failure,
            "position_count": r.position_count,
            "filled_count": r.filled_count,
            "required_skills": r.required_skills,
        }
        for r in ou.roles
    ]

    return {
        "org_unit": {
            "id": ou.id,
            "name": ou.name,
            "code": ou.code,
            "unit_type": ou.unit_type,
            "mission_function": ou.mission_function,
            "headcount": ou.headcount,
            "authorized_headcount": ou.authorized_headcount,
            "location": ou.location,
        },
        "readiness_score": {
            "total_score": rs.total_score,
            "workforce_capacity": rs.workforce_capacity_score,
            "skill_coverage": rs.skill_coverage_score,
            "process_bottleneck": rs.process_bottleneck_score,
            "system_dependency": rs.system_dependency_score,
            "manual_work_burden": rs.manual_work_burden_score,
            "automation_readiness": rs.automation_readiness_score,
            "risk_tier": rs.risk_tier,
            "confidence": rs.overall_confidence,
        } if rs else None,
        "workers": workers_data,
        "roles": roles_data,
    }


@router.get("/workflows")
def list_workflows(db: Session = Depends(get_db)):
    workflows = db.query(Workflow).all()
    result = []
    for w in workflows:
        result.append({
            "id": w.id,
            "name": w.name,
            "description": w.description,
            "workflow_type": w.workflow_type,
            "avg_cycle_time_hours": w.avg_cycle_time_hours,
            "volume_per_month": w.volume_per_month,
            "manual_step_pct": w.manual_step_pct,
            "bottleneck_severity": w.bottleneck_severity,
            "mission_criticality": w.mission_criticality,
            "task_count": len(w.tasks),
        })
    return {"workflows": result, "total": len(result)}


@router.get("/workflows/{workflow_id}")
def get_workflow(workflow_id: str, db: Session = Depends(get_db)):
    w = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not w:
        raise HTTPException(status_code=404, detail="Workflow not found")

    tasks_data = [
        {
            "id": t.id,
            "name": t.name,
            "task_order": t.task_order,
            "avg_duration_hours": t.avg_duration_hours,
            "is_manual": t.is_manual,
            "is_automated": t.is_automated,
            "error_rate_pct": t.error_rate_pct,
            "required_skills": t.required_skills,
        }
        for t in sorted(w.tasks, key=lambda x: x.task_order)
    ]
    return {
        "workflow": {
            "id": w.id,
            "name": w.name,
            "description": w.description,
            "workflow_type": w.workflow_type,
            "avg_cycle_time_hours": w.avg_cycle_time_hours,
            "volume_per_month": w.volume_per_month,
            "manual_step_pct": w.manual_step_pct,
            "bottleneck_severity": w.bottleneck_severity,
            "mission_criticality": w.mission_criticality,
        },
        "tasks": tasks_data,
    }


@router.get("/automation-candidates")
def list_automation_candidates(db: Session = Depends(get_db)):
    candidates = db.query(AutomationCandidate).order_by(AutomationCandidate.total_automation_score.desc()).all()
    return {"candidates": [
        {
            "id": c.id,
            "name": c.name,
            "automation_type": c.automation_type,
            "total_automation_score": c.total_automation_score,
            "estimated_hours_saved_weekly": c.estimated_hours_saved_weekly,
            "priority": c.priority,
            "implementation_complexity": c.implementation_complexity,
            "confidence": c.confidence,
        }
        for c in candidates
    ]}


@router.post("/org-units/{ou_id}/score")
def score_org_unit(
    ou_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ou = db.query(OrgUnit).filter(OrgUnit.id == ou_id).first()
    if not ou:
        raise HTTPException(status_code=404, detail="Org unit not found")

    rs = calculate_readiness_score(db, ou)
    log_event(db, "SCORE_CALCULATED", user_id=current_user.id, resource_type="org_unit", resource_id=ou_id)
    return {
        "readiness_score": rs.total_score,
        "risk_tier": rs.risk_tier,
        "confidence": rs.overall_confidence,
    }


# ── Scenario simulation ───────────────────────────────────────────────────────

class SimulationRequest(BaseModel):
    scenario_type: str  # surge | personnel_loss | ai_teaming
    parameters: dict


@router.post("/simulate")
async def run_simulation(
    body: SimulationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from models.base_models import MissionApp

    app = db.query(MissionApp).filter_by(slug="organizationtwin").first()
    scenario = Scenario(
        mission_app_id=app.id if app else None,
        name=f"{body.scenario_type.replace('_', ' ').title()} Scenario",
        scenario_type=body.scenario_type,
        parameters=body.parameters,
    )
    db.add(scenario)
    db.commit()

    # Deterministic simulation logic
    baseline = {
        "workforce_utilization": 0.78,
        "throughput_per_day": 142,
        "backlog_days": 2.1,
        "readiness_score": 0.72,
        "manual_hours_weekly": 240,
    }

    simulated = dict(baseline)
    findings = []

    if body.scenario_type == "surge":
        surge_pct = body.parameters.get("surge_pct", 0.35)
        utilization_increase = surge_pct * baseline["workforce_utilization"]
        simulated["workforce_utilization"] = min(1.0 + surge_pct * 0.5, 1.40)
        simulated["backlog_days"] = round(baseline["backlog_days"] * (1 + surge_pct * 2.8), 1)
        simulated["throughput_per_day"] = round(baseline["throughput_per_day"] * (1 - surge_pct * 0.15))
        simulated["readiness_score"] = round(baseline["readiness_score"] * (1 - surge_pct * 0.3), 3)
        findings.append({
            "finding": "Workforce utilization projected to exceed 100%",
            "severity": "critical",
            "recommendation": "Activate surge staffing plan and implement document triage automation",
        })

    elif body.scenario_type == "personnel_loss":
        loss_pct = body.parameters.get("loss_pct", 0.20)
        simulated["workforce_utilization"] = round(baseline["workforce_utilization"] / (1 - loss_pct), 3)
        simulated["readiness_score"] = round(baseline["readiness_score"] * (1 - loss_pct * 0.6), 3)
        simulated["backlog_days"] = round(baseline["backlog_days"] * (1 + loss_pct * 3), 1)
        findings.append({
            "finding": f"{int(loss_pct*100)}% experienced personnel loss creates critical skill gaps",
            "severity": "critical",
            "recommendation": "Cross-train backup personnel; document institutional knowledge immediately",
        })

    elif body.scenario_type == "ai_teaming":
        automation_savings = 0.25
        simulated["manual_hours_weekly"] = round(baseline["manual_hours_weekly"] * (1 - automation_savings))
        simulated["workforce_utilization"] = round(baseline["workforce_utilization"] * (1 - automation_savings * 0.4), 3)
        simulated["readiness_score"] = round(min(baseline["readiness_score"] * 1.18, 1.0), 3)
        simulated["backlog_days"] = round(baseline["backlog_days"] * 0.65, 1)
        findings.append({
            "finding": "AI-human teaming reduces manual burden by 25%, improving throughput",
            "severity": "positive",
            "recommendation": "Prioritize document triage, workflow routing, and reporting automation",
        })

    delta = {k: round(simulated[k] - baseline[k], 4) for k in baseline}

    run = SimulationRun(
        scenario_id=scenario.id,
        status="complete",
        baseline_metrics=baseline,
        simulated_metrics=simulated,
        delta_metrics=delta,
        findings=findings,
        confidence=0.74,
        started_at=__import__("datetime").datetime.utcnow(),
        completed_at=__import__("datetime").datetime.utcnow(),
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    log_event(db, "SIMULATION_RUN", user_id=current_user.id, resource_type="scenario", resource_id=scenario.id)

    return {
        "simulation_run_id": run.id,
        "scenario_type": body.scenario_type,
        "baseline_metrics": baseline,
        "simulated_metrics": simulated,
        "delta_metrics": delta,
        "findings": findings,
        "confidence": run.confidence,
    }


# ── AI assistant ──────────────────────────────────────────────────────────────

class AIQuery(BaseModel):
    query_type: str
    org_unit_id: Optional[str] = None
    scenario_type: Optional[str] = None
    user_prompt: Optional[str] = None


@router.post("/ai/query")
async def ai_query(
    body: AIQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    context = {"finding_id": f"OT-{body.org_unit_id[:8].upper() if body.org_unit_id else 'GLOBAL'}"}

    if body.org_unit_id:
        ou = db.query(OrgUnit).filter(OrgUnit.id == body.org_unit_id).first()
        if ou:
            rs = db.query(ReadinessScore).filter_by(org_unit_id=ou.id).order_by(ReadinessScore.calculated_at.desc()).first()
            context.update({
                "org_unit": ou.name,
                "readiness_score": rs.total_score if rs else 0.65,
                "risk_tier": (rs.risk_tier if rs else "medium").upper(),
                "workforce_capacity": rs.workforce_capacity_score if rs else 0.71,
                "worker_count": len(ou.workers),
                "confidence": rs.overall_confidence if rs else 0.78,
                "evidence_ids": ["EV-1001", "EV-1002", "EV-1003"],
            })

    query_type = body.query_type or ("surge_scenario" if "surge" in (body.user_prompt or "") else "org_readiness")
    response = await ask_ai(query_type, context, body.user_prompt)

    log_event(db, "AI_RESPONSE_GENERATED", user_id=current_user.id, resource_type="org_unit", resource_id=body.org_unit_id)
    return response


# ── Reports ───────────────────────────────────────────────────────────────────

@router.post("/report")
def generate_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from models.base_models import MissionApp
    app = db.query(MissionApp).filter_by(slug="organizationtwin").first()
    if not app:
        raise HTTPException(status_code=404, detail="OrganizationTwin app not found")

    report = generate_org_report(db, current_user.id, app.id)
    log_event(db, "REPORT_EXPORTED", user_id=current_user.id, resource_type="report", resource_id=report.id)
    return {"report_id": report.id, "title": report.title, "status": report.status}


@router.get("/report/{report_id}/html")
def get_report_html(report_id: str, db: Session = Depends(get_db)):
    from models.base_models import Report
    from fastapi.responses import HTMLResponse
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return HTMLResponse(content=report.html_content)


@router.get("/manual-work")
def list_manual_work(db: Session = Depends(get_db)):
    items = db.query(ManualWorkItem).all()
    return {"items": [
        {
            "id": i.id,
            "name": i.name,
            "manual_type": i.manual_type,
            "hours_per_week": i.hours_per_week,
            "workers_affected": i.workers_affected,
            "total_hours_per_week": i.total_hours_per_week,
            "is_automatable": i.is_automatable,
        }
        for i in items
    ]}
