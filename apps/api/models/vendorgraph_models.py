from datetime import datetime
from sqlalchemy import Column, String, Text, Float, Boolean, DateTime, ForeignKey, JSON, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from core.database import Base
from .base_models import gen_uuid


class ParentCompany(Base):
    __tablename__ = "parent_companies"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String(255), nullable=False)
    duns = Column(String(20))
    cage_code = Column(String(10))
    country = Column(String(100))
    ticker = Column(String(20))
    is_publicly_traded = Column(Boolean, default=False)
    annual_revenue_usd = Column(Float)
    employee_count = Column(Integer)
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    subsidiaries = relationship("Vendor", back_populates="parent_company")


class Vendor(Base):
    __tablename__ = "vendors"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    entity_id = Column(UUID(as_uuid=False), ForeignKey("entities.id"), nullable=True)
    parent_company_id = Column(UUID(as_uuid=False), ForeignKey("parent_companies.id"), nullable=True)
    name = Column(String(255), nullable=False)
    duns = Column(String(20))
    cage_code = Column(String(10))
    sam_uei = Column(String(12))
    country = Column(String(100), default="USA")
    state = Column(String(50))
    naics_code = Column(String(20))
    business_type = Column(String(100))
    is_small_business = Column(Boolean, default=False)
    annual_revenue_usd = Column(Float)
    employee_count = Column(Integer)
    years_in_business = Column(Integer)
    dla_revenue_pct = Column(Float)
    total_dla_obligated_usd = Column(Float)
    financial_distress_flag = Column(Boolean, default=False)
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    parent_company = relationship("ParentCompany", back_populates="subsidiaries")
    contracts = relationship("Contract", back_populates="vendor")
    revenue_records = relationship("RevenueRecord", back_populates="vendor")
    dependency_scores = relationship("DependencyScore", back_populates="vendor")
    supplier_risk_scores = relationship("SupplierRiskScore", back_populates="vendor")


class SubsidiaryRelationship(Base):
    __tablename__ = "subsidiary_relationships"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    parent_company_id = Column(UUID(as_uuid=False), ForeignKey("parent_companies.id"))
    vendor_id = Column(UUID(as_uuid=False), ForeignKey("vendors.id"))
    ownership_pct = Column(Float)
    relationship_type = Column(String(100))  # wholly_owned | majority | minority | jv
    disclosed = Column(Boolean, default=True)
    source_document_id = Column(UUID(as_uuid=False), ForeignKey("source_documents.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Contract(Base):
    __tablename__ = "contracts"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    vendor_id = Column(UUID(as_uuid=False), ForeignKey("vendors.id"))
    contract_number = Column(String(100), nullable=False)
    contract_type = Column(String(50))  # fixed_price | cost_reimbursement | time_materials | sole_source | idiq
    description = Column(Text)
    award_date = Column(DateTime)
    end_date = Column(DateTime)
    total_value_usd = Column(Float)
    obligated_usd = Column(Float)
    agency = Column(String(100))
    psc_code = Column(String(10))
    naics_code = Column(String(20))
    is_sole_source = Column(Boolean, default=False)
    performance_risk = Column(String(20), default="medium")
    status = Column(String(50), default="active")
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    vendor = relationship("Vendor", back_populates="contracts")
    purchase_orders = relationship("PurchaseOrder", back_populates="contract")
    invoices = relationship("Invoice", back_populates="contract")


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    contract_id = Column(UUID(as_uuid=False), ForeignKey("contracts.id"))
    po_number = Column(String(100), nullable=False)
    amount_usd = Column(Float)
    issue_date = Column(DateTime)
    delivery_date = Column(DateTime)
    status = Column(String(50), default="open")
    line_items = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    contract = relationship("Contract", back_populates="purchase_orders")
    invoices = relationship("Invoice", back_populates="purchase_order")


class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    contract_id = Column(UUID(as_uuid=False), ForeignKey("contracts.id"))
    purchase_order_id = Column(UUID(as_uuid=False), ForeignKey("purchase_orders.id"), nullable=True)
    invoice_number = Column(String(100), nullable=False)
    amount_usd = Column(Float)
    invoice_date = Column(DateTime)
    payment_date = Column(DateTime, nullable=True)
    status = Column(String(50), default="pending")
    days_overdue = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    contract = relationship("Contract", back_populates="invoices")
    purchase_order = relationship("PurchaseOrder", back_populates="invoices")


class RevenueRecord(Base):
    __tablename__ = "revenue_records"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    vendor_id = Column(UUID(as_uuid=False), ForeignKey("vendors.id"))
    fiscal_year = Column(Integer)
    total_revenue_usd = Column(Float)
    dla_revenue_usd = Column(Float)
    dod_revenue_usd = Column(Float)
    federal_revenue_usd = Column(Float)
    dla_revenue_pct = Column(Float)
    dod_revenue_pct = Column(Float)
    federal_revenue_pct = Column(Float)
    source = Column(String(255))
    confidence = Column(Float, default=0.8)
    created_at = Column(DateTime, default=datetime.utcnow)
    vendor = relationship("Vendor", back_populates="revenue_records")


class PublicFinancialExcerpt(Base):
    __tablename__ = "public_financial_excerpts"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    vendor_id = Column(UUID(as_uuid=False), ForeignKey("vendors.id"), nullable=True)
    parent_company_id = Column(UUID(as_uuid=False), ForeignKey("parent_companies.id"), nullable=True)
    source_type = Column(String(50))  # sec_10k | sec_10q | annual_report | press_release
    filing_date = Column(DateTime)
    fiscal_year = Column(Integer)
    excerpt_text = Column(Text)
    metric_type = Column(String(100))
    metric_value = Column(Float)
    metric_unit = Column(String(50))
    url = Column(String(500))
    confidence = Column(Float, default=0.9)
    created_at = Column(DateTime, default=datetime.utcnow)


class DependencyScore(Base):
    __tablename__ = "dependency_scores"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    vendor_id = Column(UUID(as_uuid=False), ForeignKey("vendors.id"))
    total_score = Column(Float, nullable=False)
    revenue_concentration_score = Column(Float)
    single_agency_concentration_score = Column(Float)
    contract_type_risk_score = Column(Float)
    ownership_opacity_score = Column(Float)
    financial_distress_score = Column(Float)
    data_confidence_penalty = Column(Float)
    overall_confidence = Column(Float, default=0.8)
    evidence_ids = Column(JSON, default=list)
    methodology_notes = Column(Text)
    calculated_at = Column(DateTime, default=datetime.utcnow)
    vendor = relationship("Vendor", back_populates="dependency_scores")


class SupplierRiskScore(Base):
    __tablename__ = "supplier_risk_scores"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    vendor_id = Column(UUID(as_uuid=False), ForeignKey("vendors.id"))
    total_score = Column(Float, nullable=False)
    dependency_score = Column(Float)
    contract_type_risk = Column(Float)
    financial_distress_risk = Column(Float)
    concentration_risk = Column(Float)
    data_quality_risk = Column(Float)
    risk_tier = Column(String(20))  # critical | high | medium | low
    overall_confidence = Column(Float, default=0.8)
    evidence_ids = Column(JSON, default=list)
    calculated_at = Column(DateTime, default=datetime.utcnow)
    vendor = relationship("Vendor", back_populates="supplier_risk_scores")
