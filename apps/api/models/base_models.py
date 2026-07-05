import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Boolean, DateTime, ForeignKey, JSON, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum
from core.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class ReviewStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_MORE_EVIDENCE = "needs_more_evidence"
    ESCALATED = "escalated"
    EXPORTED = "exported"


class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="analyst")  # analyst | reviewer | admin
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    audit_events = relationship("AuditEvent", back_populates="user")
    reviews = relationship("HumanReview", back_populates="reviewer")


class MissionApp(Base):
    __tablename__ = "mission_apps"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String(100), nullable=False)
    slug = Column(String(50), unique=True, nullable=False)  # vendorgraph | organizationtwin
    description = Column(Text)
    sbir_topic = Column(String(100))
    is_active = Column(Boolean, default=True)
    datasets = relationship("Dataset", back_populates="mission_app")


class Dataset(Base):
    __tablename__ = "datasets"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    mission_app_id = Column(UUID(as_uuid=False), ForeignKey("mission_apps.id"))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="pending")  # pending | ingesting | ready | error
    record_count = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    ingested_at = Column(DateTime)
    meta = Column(JSON, default=dict)
    mission_app = relationship("MissionApp", back_populates="datasets")
    data_sources = relationship("DataSource", back_populates="dataset")


class DataSource(Base):
    __tablename__ = "data_sources"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    dataset_id = Column(UUID(as_uuid=False), ForeignKey("datasets.id"))
    name = Column(String(255), nullable=False)
    source_type = Column(String(50))  # csv | json | api | manual
    file_path = Column(String(500))
    row_count = Column(String(50))
    ingested_at = Column(DateTime)
    dataset = relationship("Dataset", back_populates="data_sources")
    source_documents = relationship("SourceDocument", back_populates="data_source")


class SourceDocument(Base):
    __tablename__ = "source_documents"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    data_source_id = Column(UUID(as_uuid=False), ForeignKey("data_sources.id"))
    doc_type = Column(String(100))
    external_id = Column(String(255))
    title = Column(String(500))
    content_summary = Column(Text)
    full_content = Column(Text)
    meta = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    data_source = relationship("DataSource", back_populates="source_documents")
    evidence_spans = relationship("EvidenceSpan", back_populates="source_document")


class EvidenceSpan(Base):
    __tablename__ = "evidence_spans"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    source_document_id = Column(UUID(as_uuid=False), ForeignKey("source_documents.id"))
    span_text = Column(Text, nullable=False)
    span_type = Column(String(100))
    relevance_score = Column(Float, default=1.0)
    field_name = Column(String(255))
    field_value = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    source_document = relationship("SourceDocument", back_populates="evidence_spans")


class Entity(Base):
    __tablename__ = "entities"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    mission_app_id = Column(UUID(as_uuid=False), ForeignKey("mission_apps.id"))
    entity_type = Column(String(100), nullable=False)
    external_id = Column(String(255))
    name = Column(String(500), nullable=False)
    attributes = Column(JSON, default=dict)
    confidence = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    source_relationships_out = relationship("Relationship", foreign_keys="Relationship.source_entity_id", back_populates="source_entity")
    source_relationships_in = relationship("Relationship", foreign_keys="Relationship.target_entity_id", back_populates="target_entity")
    risk_signals = relationship("RiskSignal", back_populates="entity")


class Relationship(Base):
    __tablename__ = "relationships"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    source_entity_id = Column(UUID(as_uuid=False), ForeignKey("entities.id"))
    target_entity_id = Column(UUID(as_uuid=False), ForeignKey("entities.id"))
    relationship_type = Column(String(100), nullable=False)
    weight = Column(Float, default=1.0)
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    source_entity = relationship("Entity", foreign_keys=[source_entity_id], back_populates="source_relationships_out")
    target_entity = relationship("Entity", foreign_keys=[target_entity_id], back_populates="source_relationships_in")


class RiskSignal(Base):
    __tablename__ = "risk_signals"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    entity_id = Column(UUID(as_uuid=False), ForeignKey("entities.id"))
    signal_type = Column(String(100), nullable=False)
    signal_value = Column(Float)
    signal_label = Column(String(255))
    evidence_ids = Column(JSON, default=list)
    confidence = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    entity = relationship("Entity", back_populates="risk_signals")


class RiskScore(Base):
    __tablename__ = "risk_scores"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    entity_id = Column(UUID(as_uuid=False), ForeignKey("entities.id"))
    score_type = Column(String(100), nullable=False)
    total_score = Column(Float, nullable=False)
    component_scores = Column(JSON, default=dict)
    evidence_ids = Column(JSON, default=list)
    confidence = Column(Float, default=1.0)
    methodology = Column(Text)
    calculated_at = Column(DateTime, default=datetime.utcnow)
    entity = relationship("Entity")
    recommendations = relationship("Recommendation", back_populates="risk_score")


class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    risk_score_id = Column(UUID(as_uuid=False), ForeignKey("risk_scores.id"))
    title = Column(String(500), nullable=False)
    description = Column(Text)
    priority = Column(String(20), default="medium")  # low | medium | high | critical
    evidence_ids = Column(JSON, default=list)
    confidence = Column(Float, default=1.0)
    ai_explanation = Column(Text)
    review_status = Column(SAEnum(ReviewStatus), default=ReviewStatus.DRAFT)
    created_at = Column(DateTime, default=datetime.utcnow)
    risk_score = relationship("RiskScore", back_populates="recommendations")
    reviews = relationship("HumanReview", back_populates="recommendation")


class Scenario(Base):
    __tablename__ = "scenarios"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    mission_app_id = Column(UUID(as_uuid=False), ForeignKey("mission_apps.id"))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    scenario_type = Column(String(100))
    parameters = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    simulation_runs = relationship("SimulationRun", back_populates="scenario")


class SimulationRun(Base):
    __tablename__ = "simulation_runs"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    scenario_id = Column(UUID(as_uuid=False), ForeignKey("scenarios.id"))
    status = Column(String(50), default="pending")
    baseline_metrics = Column(JSON, default=dict)
    simulated_metrics = Column(JSON, default=dict)
    delta_metrics = Column(JSON, default=dict)
    findings = Column(JSON, default=list)
    confidence = Column(Float, default=0.8)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    scenario = relationship("Scenario", back_populates="simulation_runs")


class HumanReview(Base):
    __tablename__ = "human_reviews"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    recommendation_id = Column(UUID(as_uuid=False), ForeignKey("recommendations.id"))
    reviewer_id = Column(UUID(as_uuid=False), ForeignKey("users.id"))
    status = Column(SAEnum(ReviewStatus), nullable=False)
    notes = Column(Text)
    reviewed_at = Column(DateTime, default=datetime.utcnow)
    recommendation = relationship("Recommendation", back_populates="reviews")
    reviewer = relationship("User", back_populates="reviews")


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    event_type = Column(String(100), nullable=False)
    resource_type = Column(String(100))
    resource_id = Column(String(255))
    description = Column(Text)
    meta = Column(JSON, default=dict)
    ip_address = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="audit_events")


class Report(Base):
    __tablename__ = "reports"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    mission_app_id = Column(UUID(as_uuid=False), ForeignKey("mission_apps.id"))
    created_by_id = Column(UUID(as_uuid=False), ForeignKey("users.id"))
    title = Column(String(500), nullable=False)
    report_type = Column(String(100))
    status = Column(String(50), default="generating")
    html_content = Column(Text)
    parameters = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
