from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Boolean, DateTime, ForeignKey, JSON, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from core.database import Base
from .base_models import gen_uuid


class OrgUnit(Base):
    __tablename__ = "org_units"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    entity_id = Column(UUID(as_uuid=False), ForeignKey("entities.id"), nullable=True)
    parent_id = Column(UUID(as_uuid=False), ForeignKey("org_units.id"), nullable=True)
    name = Column(String(255), nullable=False)
    code = Column(String(50))
    unit_type = Column(String(100))  # directorate | division | branch | section
    mission_function = Column(Text)
    headcount = Column(Integer, default=0)
    authorized_headcount = Column(Integer, default=0)
    location = Column(String(255))
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    parent = relationship("OrgUnit", remote_side="OrgUnit.id", foreign_keys=[parent_id], back_populates="children")
    children = relationship("OrgUnit", foreign_keys=[parent_id], back_populates="parent", overlaps="parent")
    roles = relationship("Role", back_populates="org_unit")
    workers = relationship("SyntheticWorker", back_populates="org_unit")


class Role(Base):
    __tablename__ = "roles"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    org_unit_id = Column(UUID(as_uuid=False), ForeignKey("org_units.id"))
    title = Column(String(255), nullable=False)
    grade = Column(String(20))
    series = Column(String(20))
    is_supervisory = Column(Boolean, default=False)
    is_critical = Column(Boolean, default=False)
    is_single_point_of_failure = Column(Boolean, default=False)
    required_clearance = Column(String(50))
    position_count = Column(Integer, default=1)
    filled_count = Column(Integer, default=0)
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    org_unit = relationship("OrgUnit", back_populates="roles")
    workers = relationship("SyntheticWorker", back_populates="role")
    required_skills = Column(JSON, default=list)


class SyntheticWorker(Base):
    __tablename__ = "synthetic_workers"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    org_unit_id = Column(UUID(as_uuid=False), ForeignKey("org_units.id"))
    role_id = Column(UUID(as_uuid=False), ForeignKey("roles.id"))
    worker_id = Column(String(50))
    grade = Column(String(20))
    years_experience = Column(Float)
    is_experienced = Column(Boolean, default=False)
    clearance_level = Column(String(50))
    telework_eligible = Column(Boolean, default=False)
    skills = Column(JSON, default=list)
    availability_pct = Column(Float, default=1.0)
    capacity_utilization = Column(Float, default=0.8)
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    org_unit = relationship("OrgUnit", back_populates="workers")
    role = relationship("Role", back_populates="workers")


class Skill(Base):
    __tablename__ = "skills"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String(255), nullable=False)
    category = Column(String(100))
    proficiency_levels = Column(JSON, default=list)
    is_critical = Column(Boolean, default=False)
    required_by_roles = Column(JSON, default=list)
    attributes = Column(JSON, default=dict)


class Workflow(Base):
    __tablename__ = "workflows"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    entity_id = Column(UUID(as_uuid=False), ForeignKey("entities.id"), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    workflow_type = Column(String(100))
    owning_org_unit_id = Column(UUID(as_uuid=False), ForeignKey("org_units.id"), nullable=True)
    avg_cycle_time_hours = Column(Float)
    volume_per_month = Column(Integer)
    manual_step_pct = Column(Float)
    bottleneck_severity = Column(String(20), default="low")
    mission_criticality = Column(String(20), default="medium")
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    tasks = relationship("WorkflowTask", back_populates="workflow")
    capacity_constraints = relationship("CapacityConstraint", back_populates="workflow")


class WorkflowTask(Base):
    __tablename__ = "workflow_tasks"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_id = Column(UUID(as_uuid=False), ForeignKey("workflows.id"))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    task_order = Column(Integer, default=0)
    responsible_role_id = Column(UUID(as_uuid=False), ForeignKey("roles.id"), nullable=True)
    avg_duration_hours = Column(Float)
    is_manual = Column(Boolean, default=False)
    is_automated = Column(Boolean, default=False)
    requires_clearance = Column(Boolean, default=False)
    error_rate_pct = Column(Float, default=0.0)
    rework_rate_pct = Column(Float, default=0.0)
    required_skills = Column(JSON, default=list)
    system_dependencies = Column(JSON, default=list)
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    workflow = relationship("Workflow", back_populates="tasks")


class SystemDependency(Base):
    __tablename__ = "system_dependencies"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String(255), nullable=False)
    system_type = Column(String(100))
    owner = Column(String(255))
    availability_sla_pct = Column(Float, default=99.0)
    actual_availability_pct = Column(Float)
    criticality = Column(String(20), default="medium")
    workflows_dependent = Column(JSON, default=list)
    attributes = Column(JSON, default=dict)


class ManualWorkItem(Base):
    __tablename__ = "manual_work_items"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_task_id = Column(UUID(as_uuid=False), ForeignKey("workflow_tasks.id"), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    manual_type = Column(String(100))  # data_entry | document_review | approval | coordination | reporting
    hours_per_week = Column(Float)
    workers_affected = Column(Integer)
    total_hours_per_week = Column(Float)
    is_automatable = Column(Boolean, default=False)
    automation_notes = Column(Text)
    attributes = Column(JSON, default=dict)


class AutomationCandidate(Base):
    __tablename__ = "automation_candidates"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_task_id = Column(UUID(as_uuid=False), ForeignKey("workflow_tasks.id"), nullable=True)
    manual_work_item_id = Column(UUID(as_uuid=False), ForeignKey("manual_work_items.id"), nullable=True)
    name = Column(String(255), nullable=False)
    automation_type = Column(String(100))  # rpa | ml | nlp | api | rule_engine | ai_agent
    repeatability_score = Column(Float)
    rule_clarity_score = Column(Float)
    data_availability_score = Column(Float)
    volume_frequency_score = Column(Float)
    human_review_feasibility_score = Column(Float)
    risk_adjusted_feasibility_score = Column(Float)
    total_automation_score = Column(Float)
    estimated_hours_saved_weekly = Column(Float)
    implementation_complexity = Column(String(20))
    priority = Column(String(20), default="medium")
    evidence_ids = Column(JSON, default=list)
    confidence = Column(Float, default=0.8)
    created_at = Column(DateTime, default=datetime.utcnow)


class MissionScenario(Base):
    __tablename__ = "mission_scenarios"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    scenario_id = Column(UUID(as_uuid=False), ForeignKey("scenarios.id"))
    scenario_type = Column(String(100))  # surge | personnel_loss | ai_teaming | restructure
    parameters = Column(JSON, default=dict)
    affected_org_units = Column(JSON, default=list)
    affected_workflows = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)


class CapacityConstraint(Base):
    __tablename__ = "capacity_constraints"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_id = Column(UUID(as_uuid=False), ForeignKey("workflows.id"), nullable=True)
    org_unit_id = Column(UUID(as_uuid=False), ForeignKey("org_units.id"), nullable=True)
    constraint_type = Column(String(100))
    description = Column(Text)
    severity = Column(String(20), default="medium")
    impact_hours_weekly = Column(Float)
    affected_workers = Column(Integer)
    attributes = Column(JSON, default=dict)
    workflow = relationship("Workflow", back_populates="capacity_constraints")


class ReadinessScore(Base):
    __tablename__ = "readiness_scores"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    org_unit_id = Column(UUID(as_uuid=False), ForeignKey("org_units.id"), nullable=True)
    score_type = Column(String(100), default="mission_readiness")
    total_score = Column(Float, nullable=False)
    workforce_capacity_score = Column(Float)
    skill_coverage_score = Column(Float)
    process_bottleneck_score = Column(Float)
    system_dependency_score = Column(Float)
    manual_work_burden_score = Column(Float)
    automation_readiness_score = Column(Float)
    risk_tier = Column(String(20))
    overall_confidence = Column(Float, default=0.8)
    evidence_ids = Column(JSON, default=list)
    calculated_at = Column(DateTime, default=datetime.utcnow)
