from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from core.database import get_db
from models.vendorgraph_models import (
    Vendor, Contract, DependencyScore, SupplierRiskScore,
    ParentCompany, RevenueRecord, PublicFinancialExcerpt
)
from models.base_models import AuditEvent, Recommendation, HumanReview, ReviewStatus
from services.scoring_service import calculate_dependency_score, calculate_supplier_risk_score
from services.ai_service import ask_ai
from services.audit_service import log_event
from services.report_service import generate_vendor_report
from routers.auth import get_current_user
from models.base_models import User

router = APIRouter(prefix="/vendorgraph", tags=["vendorgraph"])


# ── Vendor endpoints ──────────────────────────────────────────────────────────

@router.get("/vendors")
def list_vendors(
    skip: int = 0,
    limit: int = 100,
    risk_tier: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Vendor)
    if search:
        q = q.filter(Vendor.name.ilike(f"%{search}%"))
    vendors = q.offset(skip).limit(limit).all()

    result = []
    for v in vendors:
        srs = db.query(SupplierRiskScore).filter_by(vendor_id=v.id).order_by(SupplierRiskScore.calculated_at.desc()).first()
        dep = db.query(DependencyScore).filter_by(vendor_id=v.id).order_by(DependencyScore.calculated_at.desc()).first()
        tier = srs.risk_tier if srs else "unscored"
        if risk_tier and tier != risk_tier:
            continue
        result.append({
            "id": v.id,
            "name": v.name,
            "cage_code": v.cage_code,
            "duns": v.duns,
            "country": v.country,
            "state": v.state,
            "business_type": v.business_type,
            "is_small_business": v.is_small_business,
            "dla_revenue_pct": v.dla_revenue_pct,
            "annual_revenue_usd": v.annual_revenue_usd,
            "employee_count": v.employee_count,
            "financial_distress_flag": v.financial_distress_flag,
            "contract_count": len(v.contracts),
            "dependency_score": dep.total_score if dep else None,
            "supplier_risk_score": srs.total_score if srs else None,
            "risk_tier": tier,
            "has_parent": v.parent_company_id is not None,
        })
    return {"vendors": result, "total": len(result)}


@router.get("/vendors/{vendor_id}")
def get_vendor(vendor_id: str, db: Session = Depends(get_db)):
    v = db.query(Vendor).filter(Vendor.id == vendor_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="Vendor not found")

    srs = db.query(SupplierRiskScore).filter_by(vendor_id=v.id).order_by(SupplierRiskScore.calculated_at.desc()).first()
    dep = db.query(DependencyScore).filter_by(vendor_id=v.id).order_by(DependencyScore.calculated_at.desc()).first()
    parent = db.query(ParentCompany).filter_by(id=v.parent_company_id).first() if v.parent_company_id else None

    contracts_data = []
    for c in v.contracts:
        contracts_data.append({
            "id": c.id,
            "contract_number": c.contract_number,
            "contract_type": c.contract_type,
            "total_value_usd": c.total_value_usd,
            "obligated_usd": c.obligated_usd,
            "agency": c.agency,
            "status": c.status,
            "is_sole_source": c.is_sole_source,
            "award_date": c.award_date.isoformat() if c.award_date else None,
        })

    revenue_data = [
        {
            "fiscal_year": r.fiscal_year,
            "total_revenue_usd": r.total_revenue_usd,
            "dla_revenue_usd": r.dla_revenue_usd,
            "dla_revenue_pct": r.dla_revenue_pct,
            "confidence": r.confidence,
        }
        for r in v.revenue_records
    ]

    return {
        "vendor": {
            "id": v.id,
            "name": v.name,
            "cage_code": v.cage_code,
            "duns": v.duns,
            "sam_uei": v.sam_uei,
            "country": v.country,
            "state": v.state,
            "naics_code": v.naics_code,
            "business_type": v.business_type,
            "is_small_business": v.is_small_business,
            "annual_revenue_usd": v.annual_revenue_usd,
            "employee_count": v.employee_count,
            "years_in_business": v.years_in_business,
            "dla_revenue_pct": v.dla_revenue_pct,
            "total_dla_obligated_usd": v.total_dla_obligated_usd,
            "financial_distress_flag": v.financial_distress_flag,
        },
        "parent_company": {
            "id": parent.id,
            "name": parent.name,
            "country": parent.country,
            "ticker": parent.ticker,
            "is_publicly_traded": parent.is_publicly_traded,
        } if parent else None,
        "dependency_score": {
            "total_score": dep.total_score,
            "revenue_concentration": dep.revenue_concentration_score,
            "single_agency_concentration": dep.single_agency_concentration_score,
            "contract_type_risk": dep.contract_type_risk_score,
            "ownership_opacity": dep.ownership_opacity_score,
            "financial_distress": dep.financial_distress_score,
            "data_confidence_penalty": dep.data_confidence_penalty,
            "overall_confidence": dep.overall_confidence,
            "methodology_notes": dep.methodology_notes,
            "calculated_at": dep.calculated_at.isoformat(),
        } if dep else None,
        "supplier_risk_score": {
            "total_score": srs.total_score,
            "risk_tier": srs.risk_tier,
            "overall_confidence": srs.overall_confidence,
            "calculated_at": srs.calculated_at.isoformat(),
        } if srs else None,
        "contracts": contracts_data,
        "revenue_history": revenue_data,
    }


@router.post("/vendors/{vendor_id}/score")
def score_vendor(
    vendor_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    v = db.query(Vendor).filter(Vendor.id == vendor_id).first()
    if not v:
        raise HTTPException(status_code=404, detail="Vendor not found")

    dep = calculate_dependency_score(db, v)
    srs = calculate_supplier_risk_score(db, v, dep)
    log_event(
        db, "SCORE_CALCULATED", user_id=current_user.id,
        resource_type="vendor", resource_id=vendor_id,
        description=f"Scored vendor {v.name}: dep={dep.total_score:.3f}, risk={srs.total_score:.3f}",
    )
    return {
        "dependency_score": dep.total_score,
        "supplier_risk_score": srs.total_score,
        "risk_tier": srs.risk_tier,
        "confidence": dep.overall_confidence,
    }


@router.post("/vendors/{vendor_id}/score-all")
def score_all_vendors(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    vendors = db.query(Vendor).all()
    results = []
    for v in vendors:
        dep = calculate_dependency_score(db, v)
        srs = calculate_supplier_risk_score(db, v, dep)
        results.append({"vendor_id": v.id, "name": v.name, "dep": dep.total_score, "risk": srs.total_score, "tier": srs.risk_tier})
    log_event(db, "SCORE_CALCULATED", user_id=current_user.id, description=f"Batch scored {len(results)} vendors")
    return {"scored": len(results), "results": results}


# ── Graph endpoint ────────────────────────────────────────────────────────────

@router.get("/graph")
def get_vendor_graph(db: Session = Depends(get_db)):
    """Return nodes and edges for the vendor relationship graph."""
    vendors = db.query(Vendor).all()
    parents = db.query(ParentCompany).all()

    nodes = []
    edges = []

    for p in parents:
        nodes.append({"id": f"pc_{p.id}", "label": p.name, "type": "parent_company", "country": p.country})

    for v in vendors:
        srs = db.query(SupplierRiskScore).filter_by(vendor_id=v.id).order_by(SupplierRiskScore.calculated_at.desc()).first()
        nodes.append({
            "id": v.id,
            "label": v.name,
            "type": "vendor",
            "risk_tier": srs.risk_tier if srs else "unscored",
            "dla_revenue_pct": v.dla_revenue_pct,
            "is_small_business": v.is_small_business,
        })
        if v.parent_company_id:
            edges.append({"source": f"pc_{v.parent_company_id}", "target": v.id, "type": "subsidiary_of"})

    return {"nodes": nodes, "edges": edges}


# ── AI assistant ──────────────────────────────────────────────────────────────

class AIQuery(BaseModel):
    query_type: str
    vendor_id: Optional[str] = None
    user_prompt: Optional[str] = None


@router.post("/ai/query")
async def ai_query(
    body: AIQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    context = {}
    if body.vendor_id:
        v = db.query(Vendor).filter(Vendor.id == body.vendor_id).first()
        if v:
            dep = db.query(DependencyScore).filter_by(vendor_id=v.id).order_by(DependencyScore.calculated_at.desc()).first()
            context.update({
                "vendor_name": v.name,
                "dla_revenue_pct": v.dla_revenue_pct,
                "financial_distress": dep.financial_distress_score if dep else None,
                "revenue_concentration": dep.revenue_concentration_score if dep else None,
                "contract_type_risk": dep.contract_type_risk_score if dep else None,
                "confidence": dep.overall_confidence if dep else 0.5,
                "finding_id": f"VG-{v.id[:8].upper()}",
                "evidence_ids": [f"EV-{i:04d}" for i in range(1, 5)],
            })

    response = await ask_ai(body.query_type, context, body.user_prompt)
    log_event(
        db, "AI_RESPONSE_GENERATED", user_id=current_user.id,
        resource_type="vendor", resource_id=body.vendor_id,
        description=f"AI query: {body.query_type}",
        meta={"confidence": response.get("confidence"), "guardrail_triggered": response.get("guardrail_triggered")},
    )
    return response


# ── Human review ──────────────────────────────────────────────────────────────

class ReviewDecision(BaseModel):
    recommendation_id: str
    status: ReviewStatus
    notes: Optional[str] = None


@router.post("/review")
def submit_review(
    body: ReviewDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rec = db.query(Recommendation).filter(Recommendation.id == body.recommendation_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")

    review = HumanReview(
        recommendation_id=body.recommendation_id,
        reviewer_id=current_user.id,
        status=body.status,
        notes=body.notes,
    )
    rec.review_status = body.status
    db.add(review)
    db.commit()
    db.refresh(review)

    log_event(
        db, "HUMAN_REVIEW_DECISION", user_id=current_user.id,
        resource_type="recommendation", resource_id=body.recommendation_id,
        description=f"Review decision: {body.status}",
    )
    return {"review_id": review.id, "status": body.status}


@router.get("/review/queue")
def get_review_queue(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    recs = db.query(Recommendation).filter(
        Recommendation.review_status.in_([ReviewStatus.DRAFT, ReviewStatus.PENDING_REVIEW])
    ).all()
    return {"queue": [
        {
            "id": r.id,
            "title": r.title,
            "priority": r.priority,
            "confidence": r.confidence,
            "status": r.review_status,
            "created_at": r.created_at.isoformat(),
        }
        for r in recs
    ]}


# ── Reports ───────────────────────────────────────────────────────────────────

@router.post("/report")
def generate_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from models.base_models import MissionApp
    app = db.query(MissionApp).filter_by(slug="vendorgraph").first()
    if not app:
        raise HTTPException(status_code=404, detail="VendorGraph app not found")

    report = generate_vendor_report(db, current_user.id, app.id)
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


# ── Audit log ─────────────────────────────────────────────────────────────────

@router.get("/audit")
def get_audit_log(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    events = db.query(AuditEvent).order_by(AuditEvent.created_at.desc()).offset(skip).limit(limit).all()
    return {"events": [
        {
            "id": e.id,
            "event_type": e.event_type,
            "resource_type": e.resource_type,
            "resource_id": e.resource_id,
            "description": e.description,
            "created_at": e.created_at.isoformat(),
            "user_id": e.user_id,
        }
        for e in events
    ]}
