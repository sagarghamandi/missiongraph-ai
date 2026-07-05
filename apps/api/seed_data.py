"""
Synthetic data seeder for MissionGraph AI MVP.
Generates realistic DLA-style vendor, contract, and organization data.
Run: python seed_data.py
"""
import sys
import os
import random
import json
from datetime import datetime, timedelta
from faker import Faker

sys.path.insert(0, os.path.dirname(__file__))

from core.database import SessionLocal, engine
from core.database import init_db
from models.base_models import (
    User, MissionApp, Dataset, DataSource, SourceDocument,
    EvidenceSpan, Recommendation, ReviewStatus
)
from models.vendorgraph_models import (
    ParentCompany, Vendor, SubsidiaryRelationship,
    Contract, PurchaseOrder, Invoice, RevenueRecord,
    PublicFinancialExcerpt, DependencyScore, SupplierRiskScore
)
from models.organizationtwin_models import (
    OrgUnit, Role, SyntheticWorker, Skill, Workflow,
    WorkflowTask, SystemDependency, ManualWorkItem,
    AutomationCandidate, ReadinessScore
)
from routers.auth import get_password_hash
from services.scoring_service import (
    calculate_dependency_score, calculate_supplier_risk_score,
    calculate_readiness_score
)

fake = Faker()
random.seed(42)
Faker.seed(42)

CONTRACT_TYPES = ["fixed_price", "cost_reimbursement", "time_materials", "sole_source", "idiq"]
NAICS_CODES = ["332710", "336411", "488510", "541330", "541512", "541519", "561210", "811219"]
PSC_CODES = ["1560", "2510", "5820", "6640", "7010", "9015", "R408", "D302"]
STATES = ["VA", "MD", "TX", "CA", "FL", "OH", "PA", "GA", "NC", "CO"]
BUSINESS_TYPES = ["LLC", "Corporation", "S-Corp", "Partnership", "Sole Proprietor"]
CLEARANCES = ["None", "Secret", "Top Secret", "TS/SCI"]

VENDOR_NAMES = [
    "Apex Defense Solutions", "Nexus Logistics Group", "Quantum Supply Chain LLC",
    "Atlas Systems Inc", "Meridian Technical Services", "Cornerstone Federal Solutions",
    "Vanguard Procurement Partners", "Sentinel Supply Co", "Horizon Integration Services",
    "Patriot Defense Contractors", "Summit Aerospace LLC", "Eagle Eye Analytics",
    "Liberty Technical Group", "Fortress Supply Chain", "Pinnacle Government Services",
    "Ironclad Logistics", "Crestview Defense LLC", "Starpoint Systems",
    "Keystone Federal Partners", "Granite Technical Services", "Bluestone Analytics Corp",
    "Redstone Defense LLC", "Clearwater Supply Solutions", "Westbrook Federal Group",
    "Northgate Procurement Inc", "Southshore Systems Corp", "Eastport Defense Services",
    "Westfield Contract Solutions", "Lakeview Federal LLC", "Riverside Technical Group",
    "Highland Defense Partners", "Valley Systems Inc", "Coastal Supply Chain LLC",
    "Inland Federal Solutions", "Mountain State Contractors", "Prairie Defense Group",
    "Desert Storm Supply LLC", "Ocean View Logistics", "Tundra Systems Corp",
    "Glacier Defense Inc", "Cascade Technical Services", "Evergreen Federal Group",
    "Redwood Contract Partners", "Sequoia Supply Solutions", "Aspen Defense LLC",
    "Birch Federal Services", "Cedar Systems Corp", "Maple Logistics Inc",
    "Oak Technical Group", "Pine Federal Solutions",
]

PARENT_COMPANY_NAMES = [
    "DynaCorp International", "TechStar Holdings", "Federal Integrated Systems Corp",
    "Northfield Defense Group", "Pacific Rim Technologies", "Atlantic Defense Holdings",
    "Continental Supply Corp", "Global Federal Solutions Inc",
]

ORG_UNIT_NAMES = [
    ("J1 - Manpower & Personnel", "J1", "directorate"),
    ("J2 - Intelligence", "J2", "directorate"),
    ("J3 - Operations", "J3", "directorate"),
    ("J4 - Logistics", "J4", "directorate"),
    ("J6 - Command, Control & Communications", "J6", "directorate"),
    ("J8 - Programs & Resources", "J8", "directorate"),
    ("Contracting Division", "CONT", "division"),
    ("Acquisition Support Branch", "ASB", "branch"),
]

ROLE_TITLES = [
    ("Director", "SES", True, True),
    ("Deputy Director", "GS-15", True, True),
    ("Chief of Staff", "GS-15", True, False),
    ("Senior Contract Specialist", "GS-13", False, True),
    ("Contract Specialist", "GS-12", False, False),
    ("Program Analyst", "GS-12", False, False),
    ("IT Specialist (INFOSEC)", "GS-13", False, True),
    ("Logistics Management Specialist", "GS-12", False, False),
    ("Financial Management Analyst", "GS-12", False, False),
    ("Administrative Specialist", "GS-9", False, False),
    ("Supply Chain Analyst", "GS-11", False, False),
    ("Operations Research Analyst", "GS-13", False, True),
    ("Data Scientist", "GS-13", False, True),
    ("Workforce Development Specialist", "GS-12", False, False),
    ("Procurement Analyst", "GS-11", False, False),
    ("Systems Analyst", "GS-12", False, False),
    ("Budget Analyst", "GS-12", False, False),
    ("Human Resources Specialist", "GS-11", False, False),
    ("Intelligence Analyst", "GS-13", False, True),
    ("Information Systems Security Officer", "GS-13", False, True),
    ("Training Coordinator", "GS-10", False, False),
    ("Records Manager", "GS-9", False, False),
    ("Project Manager", "GS-14", True, False),
    ("Acquisition Policy Advisor", "GS-14", False, True),
    ("Mission Support Specialist", "GS-11", False, False),
]

SKILL_NAMES = [
    "Federal Acquisition Regulation (FAR)",
    "Defense Federal Acquisition Regulation Supplement (DFARS)",
    "Contract Administration",
    "Price/Cost Analysis",
    "SQL and Data Analytics",
    "Python Programming",
    "Cybersecurity (NIST RMF)",
    "Supply Chain Risk Management",
    "Financial Management Systems (GFEBS)",
    "Process Improvement (Lean/Six Sigma)",
    "Project Management (PMP)",
    "SharePoint Administration",
    "SAP/ERP Systems",
    "Intelligence Analysis",
    "Geospatial Analysis",
    "Technical Writing",
    "Workforce Planning",
    "Budget Formulation",
    "Network Administration",
    "Data Visualization (Power BI)",
    "Risk Management",
    "Audit Readiness",
    "Emergency Management",
    "Stakeholder Engagement",
    "AI/ML Literacy",
    "RPA Development",
    "Procurement Systems (PIEE)",
    "Inventory Management",
    "Quality Assurance",
    "Training Development (ADDIE)",
]

WORKFLOW_DATA = [
    ("Contract Award Process", "acquisition", 320, 0.65, 18.5, "high", "high"),
    ("Invoice Processing and Payment", "financial", 450, 0.55, 8.2, "high", "critical"),
    ("Purchase Requisition Routing", "procurement", 380, 0.70, 4.5, "medium", "high"),
    ("Vendor Performance Assessment", "oversight", 85, 0.80, 24.0, "low", "high"),
    ("Inventory Replenishment", "logistics", 620, 0.40, 6.8, "high", "critical"),
    ("Security Clearance Processing", "personnel", 45, 0.90, 72.0, "medium", "high"),
    ("Budget Execution Reporting", "financial", 52, 0.75, 16.0, "medium", "high"),
    ("Audit Response Coordination", "compliance", 30, 0.85, 40.0, "high", "high"),
    ("Training Request Processing", "personnel", 120, 0.60, 5.0, "low", "medium"),
    ("IT Help Desk Ticket Routing", "it", 800, 0.45, 2.0, "high", "medium"),
    ("Document Declassification Review", "security", 60, 0.95, 32.0, "medium", "high"),
    ("Contract Modification Processing", "acquisition", 140, 0.72, 12.0, "high", "high"),
    ("Supplier Qualification Review", "acquisition", 35, 0.82, 28.0, "medium", "high"),
    ("Emergency Procurement", "acquisition", 15, 0.30, 96.0, "critical", "critical"),
    ("Workforce Analytics Reporting", "personnel", 24, 0.70, 8.0, "low", "medium"),
]

MANUAL_WORK_ITEMS = [
    ("Contract Data Entry into PIEE", "data_entry", 8.5, 6, True),
    ("Invoice Matching and Reconciliation", "data_entry", 12.0, 4, True),
    ("Weekly Status Report Compilation", "reporting", 6.0, 8, True),
    ("Email Routing and Response Triage", "coordination", 15.0, 12, True),
    ("Meeting Minutes and Action Item Tracking", "reporting", 4.0, 10, True),
    ("Vendor File Organization and Archiving", "data_entry", 3.5, 3, True),
    ("Physical Document Scanning and Indexing", "data_entry", 7.0, 4, True),
    ("Spreadsheet Data Aggregation", "data_entry", 9.0, 6, True),
    ("Performance Metric Collection", "reporting", 5.0, 5, True),
    ("Procurement Package Assembly", "coordination", 11.0, 3, False),
    ("Legal Review Coordination", "coordination", 6.5, 2, False),
    ("Budget Variance Explanation Preparation", "reporting", 4.5, 3, True),
    ("Training Record Updates", "data_entry", 2.5, 4, True),
    ("IT Ticket Status Follow-up", "coordination", 8.0, 7, True),
    ("Audit Evidence Collection", "data_entry", 14.0, 3, True),
    ("Contractor Invoice Validation", "data_entry", 10.0, 5, True),
    ("Approval Routing for Non-Delegated Actions", "coordination", 7.5, 4, False),
    ("SharePoint Document Updates", "data_entry", 3.0, 6, True),
    ("Daily Operational Report Pull", "reporting", 2.0, 8, True),
    ("Cross-System Data Reconciliation", "data_entry", 16.0, 3, True),
    ("Contract Closeout Documentation", "data_entry", 9.5, 2, True),
    ("Award Fee Board Preparation", "coordination", 12.0, 2, False),
    ("Monthly Reporting Package", "reporting", 8.0, 4, True),
    ("Inventory Count Reconciliation", "data_entry", 11.0, 5, True),
    ("Vendor Communication Tracking", "coordination", 6.0, 6, True),
    ("Policy Review and Annotation", "document_review", 5.5, 3, False),
    ("Exception Report Generation", "reporting", 3.5, 4, True),
    ("Salary Action Forms Processing", "data_entry", 4.0, 2, True),
    ("System Access Request Routing", "coordination", 5.0, 5, True),
    ("Lessons Learned Documentation", "reporting", 3.0, 4, False),
    ("Supply Order Status Checks", "data_entry", 7.0, 6, True),
    ("Compliance Checklist Completion", "document_review", 6.0, 4, False),
    ("Award Notification Drafting", "reporting", 4.5, 3, True),
    ("Metrics Dashboard Updates", "data_entry", 5.0, 5, True),
    ("Personnel Action Documentation", "data_entry", 6.5, 3, True),
    ("Conference Room and Travel Logistics", "coordination", 4.0, 8, True),
    ("Software License Tracking", "data_entry", 2.5, 3, True),
    ("Vendor Correspondence Filing", "data_entry", 3.0, 4, True),
    ("Financial Forecast Inputs", "data_entry", 7.0, 4, True),
    ("IT Change Management Documentation", "document_review", 5.0, 3, False),
]


def create_users(db):
    users = [
        ("admin@missiongraph.gov", "Admin User", "admin", "admin1234"),
        ("analyst@missiongraph.gov", "Jane Analyst", "analyst", "analyst1234"),
        ("reviewer@missiongraph.gov", "Bob Reviewer", "reviewer", "reviewer1234"),
    ]
    created = []
    for email, name, role, password in users:
        existing = db.query(User).filter_by(email=email).first()
        if not existing:
            u = User(email=email, full_name=name, role=role, hashed_password=get_password_hash(password))
            db.add(u)
            created.append(u)
    db.commit()
    print(f"  Users: {len(created)} created")
    return db.query(User).all()


def create_mission_apps(db):
    apps_data = [
        (
            "VendorGraph AI",
            "vendorgraph",
            "AI-powered tool for automated evaluation of vendor economic dependency. "
            "Identifies vendor relationships, calculates economic dependency scores, "
            "assesses contract-type risk, and generates auditable reports.",
            "DLA26BZ03-NV012",
        ),
        (
            "OrganizationTwin AI",
            "organizationtwin",
            "Digital twin of the organization for enhanced mission readiness. "
            "Models workforce capacity, process bottlenecks, skill gaps, "
            "automation opportunities, and scenario simulations.",
            "DLA26BZ03-NV011",
        ),
    ]
    created = []
    for name, slug, desc, sbir in apps_data:
        existing = db.query(MissionApp).filter_by(slug=slug).first()
        if not existing:
            app = MissionApp(name=name, slug=slug, description=desc, sbir_topic=sbir)
            db.add(app)
            created.append(app)
    db.commit()
    print(f"  MissionApps: {len(created)} created")
    return {a.slug: a for a in db.query(MissionApp).all()}


def create_vendorgraph_data(db, app):
    print("  Creating parent companies...")
    parents = []
    for name in PARENT_COMPANY_NAMES:
        existing = db.query(ParentCompany).filter_by(name=name).first()
        if existing:
            parents.append(existing)
            continue
        p = ParentCompany(
            name=name,
            duns=fake.numerify("##########"),
            cage_code=fake.lexify("?####", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
            country=random.choice(["USA", "USA", "USA", "USA", "UK", "Canada", "Germany"]),
            ticker=fake.lexify("????", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ") if random.random() > 0.4 else None,
            is_publicly_traded=random.random() > 0.4,
            annual_revenue_usd=random.uniform(50_000_000, 5_000_000_000),
            employee_count=random.randint(200, 25000),
        )
        db.add(p)
        parents.append(p)
    db.commit()

    print("  Creating vendors...")
    vendors = []
    for i, name in enumerate(VENDOR_NAMES):
        existing = db.query(Vendor).filter_by(name=name).first()
        if existing:
            vendors.append(existing)
            continue

        has_parent = random.random() > 0.55
        parent = random.choice(parents) if has_parent else None
        dla_pct = random.uniform(25, 95) if random.random() > 0.3 else random.uniform(5, 25)

        v = Vendor(
            name=name,
            duns=fake.numerify("##########"),
            cage_code=fake.lexify("?####", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
            sam_uei=fake.lexify("????????????", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"),
            country="USA",
            state=random.choice(STATES),
            naics_code=random.choice(NAICS_CODES),
            business_type=random.choice(BUSINESS_TYPES),
            is_small_business=random.random() > 0.45,
            annual_revenue_usd=random.uniform(1_000_000, 150_000_000),
            employee_count=random.randint(10, 1500),
            years_in_business=random.randint(3, 35),
            dla_revenue_pct=round(dla_pct, 1),
            total_dla_obligated_usd=random.uniform(500_000, 50_000_000),
            financial_distress_flag=random.random() > 0.88,
            parent_company_id=parent.id if parent else None,
        )
        db.add(v)
        vendors.append(v)
    db.commit()

    print("  Creating contracts...")
    base_date = datetime(2021, 10, 1)
    for v in vendors:
        num_contracts = random.randint(2, 7)
        for _ in range(num_contracts):
            ctype = random.choices(
                CONTRACT_TYPES,
                weights=[30, 20, 15, 20, 15],
            )[0]
            award = base_date + timedelta(days=random.randint(0, 900))
            value = random.uniform(100_000, 15_000_000)
            c = Contract(
                vendor_id=v.id,
                contract_number=f"SPE{random.randint(100,999)}-{random.randint(20,24)}-C-{random.randint(1000,9999)}",
                contract_type=ctype,
                description=f"Acquisition of {random.choice(['logistics services', 'IT support', 'maintenance', 'supply chain management', 'technical services', 'equipment', 'software licenses'])}",
                award_date=award,
                end_date=award + timedelta(days=random.randint(365, 1825)),
                total_value_usd=round(value, 2),
                obligated_usd=round(value * random.uniform(0.3, 1.0), 2),
                agency="DLA" if random.random() > 0.2 else random.choice(["Army", "Navy", "Air Force", "DLA"]),
                psc_code=random.choice(PSC_CODES),
                naics_code=v.naics_code,
                is_sole_source=(ctype == "sole_source"),
                performance_risk=random.choice(["low", "medium", "high"]),
                status=random.choice(["active", "active", "active", "expired", "closed"]),
            )
            db.add(c)
            db.flush()

            # Purchase orders
            num_pos = random.randint(1, 4)
            for _ in range(num_pos):
                po = PurchaseOrder(
                    contract_id=c.id,
                    po_number=f"PO-{random.randint(10000,99999)}",
                    amount_usd=round(value / num_pos * random.uniform(0.8, 1.2), 2),
                    issue_date=award + timedelta(days=random.randint(30, 180)),
                    status=random.choice(["open", "closed", "partial"]),
                )
                db.add(po)
                db.flush()

                # Invoices
                num_inv = random.randint(1, 3)
                for _ in range(num_inv):
                    overdue = random.randint(0, 60) if random.random() > 0.75 else 0
                    inv = Invoice(
                        contract_id=c.id,
                        purchase_order_id=po.id,
                        invoice_number=f"INV-{random.randint(100000,999999)}",
                        amount_usd=round(po.amount_usd / num_inv * random.uniform(0.9, 1.1), 2),
                        invoice_date=po.issue_date + timedelta(days=random.randint(30, 120)),
                        status=random.choice(["paid", "paid", "pending", "overdue"]),
                        days_overdue=overdue,
                    )
                    db.add(inv)

        # Revenue records (FY2021-FY2024)
        for fy in [2021, 2022, 2023, 2024]:
            total_rev = v.annual_revenue_usd * random.uniform(0.85, 1.15)
            dla_pct_val = (v.dla_revenue_pct or 0) / 100.0
            rr = RevenueRecord(
                vendor_id=v.id,
                fiscal_year=fy,
                total_revenue_usd=round(total_rev, 2),
                dla_revenue_usd=round(total_rev * dla_pct_val, 2),
                dod_revenue_usd=round(total_rev * min(dla_pct_val * 1.2, 1.0), 2),
                federal_revenue_usd=round(total_rev * min(dla_pct_val * 1.4, 1.0), 2),
                dla_revenue_pct=round(dla_pct_val * 100, 1),
                dod_revenue_pct=round(min(dla_pct_val * 120, 100), 1),
                federal_revenue_pct=round(min(dla_pct_val * 140, 100), 1),
                source="USASpending.gov proxy + vendor estimate",
                confidence=random.uniform(0.65, 0.92),
            )
            db.add(rr)

    db.commit()
    print(f"  Vendors: {len(vendors)}, seeded with contracts, POs, invoices, revenue")

    # Score all vendors
    print("  Scoring vendors...")
    for v in vendors:
        dep = calculate_dependency_score(db, v)
        calculate_supplier_risk_score(db, v, dep)
    db.commit()
    print("  Vendor scoring complete")

    # Create source documents / evidence spans
    print("  Creating evidence spans...")
    for v in vendors[:10]:
        src = SourceDocument(
            doc_type="revenue_estimate",
            external_id=f"REV-{v.duns}",
            title=f"Revenue Concentration Analysis: {v.name}",
            content_summary=f"Estimated DLA revenue for {v.name}: {v.dla_revenue_pct:.1f}% of total revenue",
            full_content=(
                f"Based on USASpending.gov transaction data and vendor-reported figures, "
                f"{v.name} (CAGE: {v.cage_code}) derived approximately {v.dla_revenue_pct:.1f}% "
                f"of annual revenue from DLA contracts in FY2023. Total DLA obligated value: "
                f"${v.total_dla_obligated_usd:,.0f}."
            ),
        )
        db.add(src)
        db.flush()

        span = EvidenceSpan(
            source_document_id=src.id,
            span_text=f"DLA revenue concentration: {v.dla_revenue_pct:.1f}%",
            span_type="revenue_metric",
            relevance_score=0.95,
            field_name="dla_revenue_pct",
            field_value=str(v.dla_revenue_pct),
        )
        db.add(span)
    db.commit()

    # Create recommendations for top-risk vendors
    print("  Creating recommendations...")
    top_vendors = db.query(Vendor).join(
        SupplierRiskScore, SupplierRiskScore.vendor_id == Vendor.id
    ).order_by(SupplierRiskScore.total_score.desc()).limit(10).all()

    for v in top_vendors:
        srs = db.query(SupplierRiskScore).filter_by(vendor_id=v.id).order_by(SupplierRiskScore.calculated_at.desc()).first()
        rec = Recommendation(
            title=f"Prioritize analyst review for {v.name}",
            description=f"Vendor exhibits high economic dependency indicators. DLA revenue concentration: {v.dla_revenue_pct:.1f}%.",
            priority="high" if (srs and srs.risk_tier in ["critical", "high"]) else "medium",
            confidence=srs.overall_confidence if srs else 0.75,
            ai_explanation=f"VendorGraph AI identified {v.name} as a high-priority review candidate based on revenue concentration and contract-type risk.",
            review_status=ReviewStatus.PENDING_REVIEW,
        )
        db.add(rec)
    db.commit()
    print(f"  Recommendations: {len(top_vendors)} created")

    # Dataset record
    ds = Dataset(
        mission_app_id=app.id,
        name="DLA Synthetic Vendor Dataset FY2021-2024",
        description="50 synthetic vendors, 200+ contracts, POs, invoices, revenue records",
        status="ready",
        record_count=f"{len(vendors)} vendors",
        ingested_at=datetime.utcnow(),
    )
    db.add(ds)
    db.commit()


def create_organizationtwin_data(db, app):
    print("  Creating org units...")
    org_units = []
    for name, code, unit_type in ORG_UNIT_NAMES:
        existing = db.query(OrgUnit).filter_by(code=code).first()
        if existing:
            org_units.append(existing)
            continue
        auth_headcount = random.randint(8, 25)
        headcount = int(auth_headcount * random.uniform(0.70, 0.98))
        ou = OrgUnit(
            name=name,
            code=code,
            unit_type=unit_type,
            mission_function=f"Provides {name.split(' - ')[1] if ' - ' in name else name.lower()} functions in support of DLA mission",
            headcount=headcount,
            authorized_headcount=auth_headcount,
            location=random.choice(["Fort Belvoir, VA", "Battle Creek, MI", "Columbus, OH", "Richmond, VA"]),
        )
        db.add(ou)
        org_units.append(ou)
    db.commit()

    print("  Creating roles...")
    roles = []
    ou_cycle = 0
    for title, grade, is_supervisory, is_critical in ROLE_TITLES:
        ou = org_units[ou_cycle % len(org_units)]
        ou_cycle += 1
        required_skills = random.sample(SKILL_NAMES, k=random.randint(2, 5))
        pos_count = random.randint(1, 4)
        filled = int(pos_count * random.uniform(0.7, 1.0))
        role = Role(
            org_unit_id=ou.id,
            title=title,
            grade=grade,
            is_supervisory=is_supervisory,
            is_critical=is_critical,
            is_single_point_of_failure=(is_critical and pos_count == 1 and filled == 1),
            required_clearance=random.choice(CLEARANCES),
            position_count=pos_count,
            filled_count=filled,
            required_skills=required_skills,
        )
        db.add(role)
        roles.append(role)
    db.commit()

    print("  Creating workers...")
    workers = []
    for i in range(75):
        ou = random.choice(org_units)
        role = random.choice([r for r in roles if r.org_unit_id == ou.id] or roles)
        yoe = random.uniform(1, 30)
        available_skills = random.sample(SKILL_NAMES, k=random.randint(2, 8))
        w = SyntheticWorker(
            org_unit_id=ou.id,
            role_id=role.id,
            worker_id=f"EMP-{i+1001:04d}",
            grade=role.grade,
            years_experience=round(yoe, 1),
            is_experienced=(yoe > 10),
            clearance_level=role.required_clearance,
            telework_eligible=random.random() > 0.4,
            skills=available_skills,
            availability_pct=random.uniform(0.75, 1.0),
            capacity_utilization=random.uniform(0.65, 0.95),
        )
        db.add(w)
        workers.append(w)
    db.commit()
    print(f"  Workers: {len(workers)} created")

    # Score org units
    print("  Scoring org units...")
    for ou in org_units:
        calculate_readiness_score(db, ou)
    db.commit()

    print("  Creating workflows...")
    workflows = []
    for wname, wtype, vol, manual_pct, cycle_time, bottleneck, criticality in WORKFLOW_DATA:
        existing = db.query(Workflow).filter_by(name=wname).first()
        if existing:
            workflows.append(existing)
            continue
        ou = random.choice(org_units)
        wf = Workflow(
            name=wname,
            description=f"Standard DLA process for {wname.lower()}",
            workflow_type=wtype,
            owning_org_unit_id=ou.id,
            avg_cycle_time_hours=cycle_time,
            volume_per_month=vol,
            manual_step_pct=manual_pct,
            bottleneck_severity=bottleneck,
            mission_criticality=criticality,
        )
        db.add(wf)
        workflows.append(wf)
    db.commit()

    print("  Creating workflow tasks...")
    for wf in workflows:
        num_tasks = random.randint(4, 10)
        for t_idx in range(num_tasks):
            is_manual = random.random() < (wf.manual_step_pct or 0.5)
            task = WorkflowTask(
                workflow_id=wf.id,
                name=f"{wf.name} — Step {t_idx+1}: {random.choice(['Review', 'Validate', 'Approve', 'Process', 'Submit', 'Verify', 'Route', 'Complete'])}",
                task_order=t_idx + 1,
                avg_duration_hours=round(random.uniform(0.5, 8.0), 1),
                is_manual=is_manual,
                is_automated=not is_manual and random.random() > 0.7,
                requires_clearance=random.random() > 0.7,
                error_rate_pct=round(random.uniform(0.01, 0.15), 3),
                rework_rate_pct=round(random.uniform(0.005, 0.08), 3),
                required_skills=random.sample(SKILL_NAMES, k=random.randint(1, 3)),
            )
            db.add(task)
    db.commit()

    print("  Creating manual work items and automation candidates...")
    for i, (name, mtype, hrs_per_wk, workers_affected, automatable) in enumerate(MANUAL_WORK_ITEMS):
        mwi = ManualWorkItem(
            name=name,
            description=f"Manual process: {name.lower()}",
            manual_type=mtype,
            hours_per_week=hrs_per_wk,
            workers_affected=workers_affected,
            total_hours_per_week=round(hrs_per_wk * workers_affected, 1),
            is_automatable=automatable,
            automation_notes=(
                "Candidate for RPA or AI-assisted automation based on rule clarity and data structure."
                if automatable else "Requires human judgment; not suitable for full automation."
            ),
        )
        db.add(mwi)
        db.flush()

        if automatable and i < 20:
            vol = random.randint(30, 500)
            ac = AutomationCandidate(
                manual_work_item_id=mwi.id,
                name=name,
                automation_type=random.choice(["rpa", "ml", "nlp", "rule_engine", "ai_agent"]),
                repeatability_score=round(random.uniform(0.60, 0.95), 3),
                rule_clarity_score=round(random.uniform(0.55, 0.95), 3),
                data_availability_score=round(random.uniform(0.65, 0.95), 3),
                volume_frequency_score=round(min(vol / 400.0, 1.0), 3),
                human_review_feasibility_score=round(random.uniform(0.50, 0.90), 3),
                risk_adjusted_feasibility_score=round(random.uniform(0.50, 0.85), 3),
                total_automation_score=round(random.uniform(0.55, 0.92), 3),
                estimated_hours_saved_weekly=round(hrs_per_wk * workers_affected * 0.6, 1),
                implementation_complexity=random.choice(["low", "medium", "high"]),
                priority=random.choice(["high", "high", "medium", "low"]),
                confidence=round(random.uniform(0.70, 0.90), 3),
            )
            db.add(ac)
    db.commit()
    print(f"  Manual work items and automation candidates created")

    # Dataset record
    ds = Dataset(
        mission_app_id=app.id,
        name="DLA Synthetic Organization Dataset",
        description="8 org units, 25 roles, 75 workers, 15 workflows, 100 tasks, 40 manual work items",
        status="ready",
        record_count="75 workers",
        ingested_at=datetime.utcnow(),
    )
    db.add(ds)
    db.commit()


def main():
    print("MissionGraph AI — Seeding synthetic data...")
    init_db()
    db = SessionLocal()

    try:
        print("\n[1/5] Creating users...")
        create_users(db)

        print("\n[2/5] Creating mission apps...")
        apps = create_mission_apps(db)

        print("\n[3/5] Creating VendorGraph data...")
        create_vendorgraph_data(db, apps["vendorgraph"])

        print("\n[4/5] Creating OrganizationTwin data...")
        create_organizationtwin_data(db, apps["organizationtwin"])

        print("\n[5/5] Done!")
        print("\nDefault accounts:")
        print("  admin@missiongraph.gov / admin1234")
        print("  analyst@missiongraph.gov / analyst1234")
        print("  reviewer@missiongraph.gov / reviewer1234")

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
