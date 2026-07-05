"""
Unit tests for deterministic scoring services.
Uses SQLite in-memory database — no PostgreSQL required.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.database import Base
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Use SQLite for tests
TEST_DB_URL = "sqlite:///:memory:"

@pytest.fixture(scope="module")
def db():
    engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
    # Import all models so they register with Base
    from models import base_models, vendorgraph_models, organizationtwin_models  # noqa
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()
    Base.metadata.drop_all(engine)


def make_vendor(db, dla_pct=75.0, has_parent=False, distress=False, n_contracts=2):
    from models.vendorgraph_models import Vendor, Contract, RevenueRecord
    from models.base_models import gen_uuid

    v = Vendor(
        id=gen_uuid(),
        name=f"Test Vendor {gen_uuid()[:6]}",
        country="USA",
        state="VA",
        dla_revenue_pct=dla_pct,
        annual_revenue_usd=10_000_000,
        total_dla_obligated_usd=dla_pct / 100.0 * 10_000_000,
        financial_distress_flag=distress,
    )
    db.add(v)
    db.flush()

    types = ["fixed_price", "sole_source"]
    for i in range(n_contracts):
        c = Contract(
            id=gen_uuid(),
            vendor_id=v.id,
            contract_number=f"SPE{i:04d}",
            contract_type=types[i % len(types)],
            total_value_usd=500_000,
            obligated_usd=400_000,
            agency="DLA",
            is_sole_source=(types[i % len(types)] == "sole_source"),
        )
        db.add(c)

    rr = RevenueRecord(
        id=gen_uuid(),
        vendor_id=v.id,
        fiscal_year=2023,
        total_revenue_usd=10_000_000,
        dla_revenue_usd=dla_pct / 100 * 10_000_000,
        dla_revenue_pct=dla_pct,
        confidence=0.85,
    )
    db.add(rr)
    db.commit()
    db.refresh(v)
    return v


class TestDependencyScoring:
    def test_high_dla_concentration(self, db):
        from services.scoring_service import calculate_dependency_score
        v = make_vendor(db, dla_pct=85.0)
        score = calculate_dependency_score(db, v)
        assert score.total_score > 0.5, "High DLA concentration should produce elevated score"
        assert score.revenue_concentration_score > 0.7

    def test_low_dla_concentration(self, db):
        from services.scoring_service import calculate_dependency_score
        v = make_vendor(db, dla_pct=15.0)
        score = calculate_dependency_score(db, v)
        assert score.total_score < 0.4, "Low DLA concentration should produce low score"

    def test_financial_distress_increases_score(self, db):
        from services.scoring_service import calculate_dependency_score
        v_clean = make_vendor(db, dla_pct=50.0, distress=False)
        v_distressed = make_vendor(db, dla_pct=50.0, distress=True)
        score_clean = calculate_dependency_score(db, v_clean)
        score_distressed = calculate_dependency_score(db, v_distressed)
        assert score_distressed.total_score > score_clean.total_score

    def test_score_range(self, db):
        from services.scoring_service import calculate_dependency_score
        for dla_pct in [10, 30, 50, 70, 90]:
            v = make_vendor(db, dla_pct=dla_pct)
            score = calculate_dependency_score(db, v)
            assert 0.0 <= score.total_score <= 1.0, f"Score out of range at {dla_pct}% DLA"

    def test_methodology_notes_present(self, db):
        from services.scoring_service import calculate_dependency_score
        v = make_vendor(db, dla_pct=60.0)
        score = calculate_dependency_score(db, v)
        assert score.methodology_notes is not None
        assert "DependencyScore" in score.methodology_notes

    def test_confidence_present(self, db):
        from services.scoring_service import calculate_dependency_score
        v = make_vendor(db, dla_pct=60.0)
        score = calculate_dependency_score(db, v)
        assert 0.0 < score.overall_confidence <= 1.0


class TestSupplierRiskScoring:
    def test_risk_tier_critical(self, db):
        from services.scoring_service import calculate_dependency_score, calculate_supplier_risk_score
        v = make_vendor(db, dla_pct=92.0, distress=True)
        dep = calculate_dependency_score(db, v)
        srs = calculate_supplier_risk_score(db, v, dep)
        assert srs.risk_tier in ["critical", "high"]

    def test_risk_tier_low(self, db):
        from services.scoring_service import calculate_dependency_score, calculate_supplier_risk_score
        v = make_vendor(db, dla_pct=8.0, distress=False)
        dep = calculate_dependency_score(db, v)
        srs = calculate_supplier_risk_score(db, v, dep)
        assert srs.risk_tier in ["low", "medium"]

    def test_score_monotonic_with_dependency(self, db):
        from services.scoring_service import calculate_dependency_score, calculate_supplier_risk_score
        scores = []
        for pct in [20, 40, 60, 80]:
            v = make_vendor(db, dla_pct=float(pct))
            dep = calculate_dependency_score(db, v)
            srs = calculate_supplier_risk_score(db, v, dep)
            scores.append(srs.total_score)
        assert scores == sorted(scores), "Risk scores should increase with DLA concentration"


class TestOrganizationScoring:
    def make_org_unit(self, db, n_workers=10, fill_rate=0.9):
        from models.organizationtwin_models import OrgUnit, Role, SyntheticWorker
        from models.base_models import gen_uuid
        auth_hc = 15
        hc = int(auth_hc * fill_rate)
        ou = OrgUnit(
            id=gen_uuid(),
            name="Test Directorate",
            code=f"TST{gen_uuid()[:3]}",
            unit_type="directorate",
            headcount=hc,
            authorized_headcount=auth_hc,
        )
        db.add(ou)
        db.flush()

        role = Role(
            id=gen_uuid(),
            org_unit_id=ou.id,
            title="Analyst",
            grade="GS-12",
            required_skills=["Python Programming", "SQL and Data Analytics"],
        )
        db.add(role)
        db.flush()

        for i in range(n_workers):
            w = SyntheticWorker(
                id=gen_uuid(),
                org_unit_id=ou.id,
                role_id=role.id,
                worker_id=f"W{i:04d}",
                grade="GS-12",
                years_experience=float(i + 2),
                availability_pct=0.90,
                skills=["Python Programming", "SQL and Data Analytics"],
            )
            db.add(w)
        db.commit()
        db.refresh(ou)
        return ou

    def test_readiness_score_range(self, db):
        from services.scoring_service import calculate_readiness_score
        ou = self.make_org_unit(db, n_workers=10, fill_rate=0.9)
        rs = calculate_readiness_score(db, ou)
        assert 0.0 <= rs.total_score <= 1.0

    def test_readiness_risk_tier_set(self, db):
        from services.scoring_service import calculate_readiness_score
        ou = self.make_org_unit(db, n_workers=8, fill_rate=0.75)
        rs = calculate_readiness_score(db, ou)
        assert rs.risk_tier in ["high", "medium", "low"]

    def test_underfilled_unit_lower_readiness(self, db):
        from services.scoring_service import calculate_readiness_score
        ou_full = self.make_org_unit(db, n_workers=15, fill_rate=1.0)
        ou_half = self.make_org_unit(db, n_workers=5, fill_rate=0.4)
        rs_full = calculate_readiness_score(db, ou_full)
        rs_half = calculate_readiness_score(db, ou_half)
        assert rs_full.workforce_capacity_score > rs_half.workforce_capacity_score


class TestAIService:
    @pytest.mark.asyncio
    async def test_mock_vendor_dependency_response(self):
        from services.ai_service import ask_ai
        ctx = {
            "vendor_name": "Apex Defense Solutions",
            "dla_revenue_pct": 78,
            "confidence": 0.82,
            "finding_id": "VG-TEST001",
        }
        result = await ask_ai("vendor_dependency", ctx)
        assert result["response_text"] is not None
        assert len(result["response_text"]) > 100
        assert result["confidence"] > 0
        assert result["ai_mode"] == "mock"

    @pytest.mark.asyncio
    async def test_guardrail_on_general_insufficient(self):
        from services.ai_service import ask_ai
        result = await ask_ai("general_insufficient", {})
        assert result["guardrail_triggered"] is True
        assert "INSUFFICIENT EVIDENCE" in result["response_text"]

    @pytest.mark.asyncio
    async def test_surge_scenario_response(self):
        from services.ai_service import ask_ai
        ctx = {"confidence": 0.74, "finding_id": "OT-SURGE001"}
        result = await ask_ai("surge_scenario", ctx)
        assert "surge" in result["response_text"].lower() or "workload" in result["response_text"].lower()
        assert result["ai_mode"] == "mock"


class TestAuditService:
    def test_audit_event_created(self, db):
        from services.audit_service import log_event
        event = log_event(
            db,
            event_type="SCORE_CALCULATED",
            resource_type="vendor",
            resource_id="test-vendor-id",
            description="Test score calculation",
        )
        assert event.id is not None
        assert event.event_type == "SCORE_CALCULATED"
        assert event.description == "Test score calculation"

    def test_audit_event_without_user(self, db):
        from services.audit_service import log_event
        event = log_event(db, event_type="INGESTION_RUN", description="System ingestion")
        assert event.user_id is None
        assert event.event_type == "INGESTION_RUN"


class TestReviewWorkflow:
    def test_review_status_transition(self, db):
        from models.base_models import Recommendation, ReviewStatus, gen_uuid
        rec = Recommendation(
            id=gen_uuid(),
            title="Test Recommendation",
            description="Test description",
            review_status=ReviewStatus.DRAFT,
            confidence=0.80,
        )
        db.add(rec)
        db.commit()

        rec.review_status = ReviewStatus.APPROVED
        db.commit()
        db.refresh(rec)
        assert rec.review_status == ReviewStatus.APPROVED

    def test_all_review_statuses_valid(self):
        from models.base_models import ReviewStatus
        expected = {"draft", "pending_review", "approved", "rejected", "needs_more_evidence", "escalated", "exported"}
        actual = {s.value for s in ReviewStatus}
        assert actual == expected
