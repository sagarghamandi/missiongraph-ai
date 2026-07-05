from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from core.config import settings
from models.base_models import MissionApp, Dataset, AuditEvent

router = APIRouter(prefix="/core", tags=["core"])


@router.get("/health")
def health():
    return {"status": "ok", "version": settings.version, "ai_mode": settings.ai_mode}


@router.get("/mission-apps")
def list_mission_apps(db: Session = Depends(get_db)):
    apps = db.query(MissionApp).filter_by(is_active=True).all()
    return {"apps": [
        {
            "id": a.id,
            "name": a.name,
            "slug": a.slug,
            "description": a.description,
            "sbir_topic": a.sbir_topic,
        }
        for a in apps
    ]}


@router.get("/datasets")
def list_datasets(db: Session = Depends(get_db)):
    datasets = db.query(Dataset).all()
    return {"datasets": [
        {
            "id": d.id,
            "name": d.name,
            "status": d.status,
            "record_count": d.record_count,
            "mission_app_id": d.mission_app_id,
            "created_at": d.created_at.isoformat(),
        }
        for d in datasets
    ]}


@router.get("/audit")
def get_audit_log(skip: int = 0, limit: int = 200, db: Session = Depends(get_db)):
    events = db.query(AuditEvent).order_by(AuditEvent.created_at.desc()).offset(skip).limit(limit).all()
    return {"events": [
        {
            "id": e.id,
            "event_type": e.event_type,
            "resource_type": e.resource_type,
            "resource_id": e.resource_id,
            "description": e.description,
            "created_at": e.created_at.isoformat(),
        }
        for e in events
    ], "total": len(events)}
