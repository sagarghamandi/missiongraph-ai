from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from models.base_models import AuditEvent


def log_event(
    db: Session,
    event_type: str,
    user_id: Optional[str] = None,
    resource_type: Optional[str] = None,
    resource_id: Optional[str] = None,
    description: Optional[str] = None,
    meta: Optional[dict] = None,
    ip_address: Optional[str] = None,
) -> AuditEvent:
    event = AuditEvent(
        user_id=user_id,
        event_type=event_type,
        resource_type=resource_type,
        resource_id=resource_id,
        description=description,
        meta=meta or {},
        ip_address=ip_address,
        created_at=datetime.utcnow(),
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


EVENT_TYPES = {
    "user_login": "USER_LOGIN",
    "dataset_upload": "DATASET_UPLOAD",
    "ingestion_run": "INGESTION_RUN",
    "entity_resolution": "ENTITY_RESOLUTION",
    "score_calculated": "SCORE_CALCULATED",
    "ai_response": "AI_RESPONSE_GENERATED",
    "human_review": "HUMAN_REVIEW_DECISION",
    "report_export": "REPORT_EXPORTED",
}
