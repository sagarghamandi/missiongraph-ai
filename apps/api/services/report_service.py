"""HTML report generation for VendorGraph and OrganizationTwin."""
from datetime import datetime
from typing import Optional
from jinja2 import Environment, BaseLoader
from sqlalchemy.orm import Session
from models.base_models import Report, MissionApp
from models.vendorgraph_models import Vendor, SupplierRiskScore, DependencyScore
from models.organizationtwin_models import OrgUnit, ReadinessScore, AutomationCandidate

VENDOR_REPORT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>VendorGraph AI — Vendor Risk Report</title>
<style>
  body { font-family: 'Segoe UI', sans-serif; color: #1a1a2e; margin: 0; padding: 0; }
  .header { background: #0a3d62; color: white; padding: 32px 48px; }
  .header h1 { margin: 0; font-size: 28px; font-weight: 700; letter-spacing: 0.5px; }
  .header .subtitle { margin: 8px 0 0; font-size: 14px; opacity: 0.8; }
  .classification { background: #e74c3c; color: white; text-align: center; padding: 8px; font-weight: 700; font-size: 12px; letter-spacing: 2px; }
  .section { padding: 32px 48px; border-bottom: 1px solid #eee; }
  .section h2 { color: #0a3d62; font-size: 20px; border-bottom: 2px solid #0a3d62; padding-bottom: 8px; }
  .risk-card { display: inline-block; background: #f8f9fa; border-left: 4px solid #e74c3c; padding: 16px 24px; margin: 8px; border-radius: 4px; min-width: 200px; }
  .risk-card.high { border-color: #e74c3c; }
  .risk-card.medium { border-color: #f39c12; }
  .risk-card.low { border-color: #27ae60; }
  .score-bar { height: 12px; border-radius: 6px; background: #eee; margin: 4px 0; }
  .score-fill { height: 100%; border-radius: 6px; }
  table { width: 100%; border-collapse: collapse; margin-top: 16px; }
  th { background: #0a3d62; color: white; padding: 12px; text-align: left; font-size: 13px; }
  td { padding: 10px 12px; border-bottom: 1px solid #eee; font-size: 13px; }
  tr:nth-child(even) td { background: #f8f9fa; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700; }
  .badge-critical { background: #fde8e8; color: #c0392b; }
  .badge-high { background: #fef0d7; color: #d35400; }
  .badge-medium { background: #fef9e7; color: #b7950b; }
  .badge-low { background: #e8f8f5; color: #1e8449; }
  .limitations { background: #fff8e1; border-left: 4px solid #f39c12; padding: 16px; border-radius: 4px; }
  .footer { background: #f8f9fa; padding: 24px 48px; font-size: 12px; color: #666; }
  .meta-row { display: flex; gap: 32px; margin-top: 16px; }
  .meta-item { flex: 1; }
  .meta-label { font-size: 11px; text-transform: uppercase; color: #666; letter-spacing: 1px; }
  .meta-value { font-size: 16px; font-weight: 700; color: #0a3d62; }
</style>
</head>
<body>
<div class="classification">UNCLASSIFIED // FOR OFFICIAL USE ONLY — SYNTHETIC DEMO DATA</div>
<div class="header">
  <h1>VendorGraph AI — Vendor Economic Dependency Risk Report</h1>
  <div class="subtitle">DLA Mission Intelligence Platform | MissionGraph AI v0.1.0 | Generated: {{ generated_at }}</div>
</div>

<div class="section">
  <h2>Executive Summary</h2>
  <p>This report presents the results of an automated vendor economic dependency analysis conducted by VendorGraph AI
  using the MissionGraph AI platform. The analysis evaluated <strong>{{ total_vendors }}</strong> vendors across
  <strong>{{ total_contracts }}</strong> contracts using synthetic DLA-style transaction and financial data.</p>
  <div class="meta-row">
    <div class="meta-item"><div class="meta-label">Vendors Analyzed</div><div class="meta-value">{{ total_vendors }}</div></div>
    <div class="meta-item"><div class="meta-label">High/Critical Risk</div><div class="meta-value" style="color:#c0392b">{{ critical_count }}</div></div>
    <div class="meta-item"><div class="meta-label">Medium Risk</div><div class="meta-value" style="color:#d35400">{{ medium_count }}</div></div>
    <div class="meta-item"><div class="meta-label">Low Risk</div><div class="meta-value" style="color:#1e8449">{{ low_count }}</div></div>
    <div class="meta-item"><div class="meta-label">Pending Review</div><div class="meta-value">{{ pending_count }}</div></div>
  </div>
</div>

<div class="section">
  <h2>Vendor Risk Ranking</h2>
  <table>
    <thead>
      <tr>
        <th>#</th><th>Vendor</th><th>CAGE Code</th><th>Dependency Score</th><th>Supplier Risk Score</th><th>Risk Tier</th><th>DLA Revenue %</th><th>Review Status</th>
      </tr>
    </thead>
    <tbody>
    {% for v in vendors %}
      <tr>
        <td>{{ loop.index }}</td>
        <td><strong>{{ v.name }}</strong></td>
        <td>{{ v.cage_code or '—' }}</td>
        <td>{{ "%.2f"|format(v.dep_score or 0) }}</td>
        <td>{{ "%.2f"|format(v.risk_score or 0) }}</td>
        <td><span class="badge badge-{{ v.risk_tier }}">{{ v.risk_tier|upper }}</span></td>
        <td>{{ v.dla_pct or '—' }}%</td>
        <td>{{ v.review_status or 'Pending' }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
</div>

<div class="section">
  <h2>Dependency Score Methodology</h2>
  <p>The Dependency Score is a composite metric calculated as:</p>
  <table>
    <thead><tr><th>Component</th><th>Weight</th><th>Description</th></tr></thead>
    <tbody>
      <tr><td>Estimated DLA Revenue Concentration</td><td>40%</td><td>Proportion of vendor revenue from DLA contracts</td></tr>
      <tr><td>Single-Agency Concentration</td><td>20%</td><td>Revenue concentration within a single agency</td></tr>
      <tr><td>Contract-Type Risk</td><td>15%</td><td>Portfolio risk from sole-source, T&M, cost-reimbursement</td></tr>
      <tr><td>Ownership/Parent Opacity</td><td>10%</td><td>Undisclosed parent relationships or foreign ownership</td></tr>
      <tr><td>Financial Distress Indicators</td><td>10%</td><td>Overdue invoices, distress flags</td></tr>
      <tr><td>Data Confidence Penalty</td><td>5%</td><td>Penalty for missing or low-confidence data fields</td></tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>Limitations and Caveats</h2>
  <div class="limitations">
    <strong>Important:</strong> This report is generated from synthetic demonstration data only.
    All vendor names, contract numbers, and financial figures are fabricated for demonstration purposes.
    Revenue estimates are derived from proxy calculations, not certified financial statements.
    AI-generated findings require human analyst review before operational use.
    Confidence scores reflect data completeness, not ground-truth accuracy.
  </div>
</div>

<div class="footer">
  MissionGraph AI v0.1.0 | VendorGraph AI | DLA SBIR Topic DLA26BZ03-NV012 | Generated: {{ generated_at }}
  <br>FOR DEMONSTRATION PURPOSES ONLY — SYNTHETIC DATA
</div>
</body>
</html>
"""

ORG_REPORT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>OrganizationTwin AI — Mission Readiness Report</title>
<style>
  body { font-family: 'Segoe UI', sans-serif; color: #1a1a2e; margin: 0; padding: 0; }
  .header { background: #1a3a5c; color: white; padding: 32px 48px; }
  .header h1 { margin: 0; font-size: 28px; font-weight: 700; }
  .header .subtitle { margin: 8px 0 0; font-size: 14px; opacity: 0.8; }
  .classification { background: #e74c3c; color: white; text-align: center; padding: 8px; font-weight: 700; font-size: 12px; letter-spacing: 2px; }
  .section { padding: 32px 48px; border-bottom: 1px solid #eee; }
  .section h2 { color: #1a3a5c; font-size: 20px; border-bottom: 2px solid #1a3a5c; padding-bottom: 8px; }
  table { width: 100%; border-collapse: collapse; margin-top: 16px; }
  th { background: #1a3a5c; color: white; padding: 12px; text-align: left; font-size: 13px; }
  td { padding: 10px 12px; border-bottom: 1px solid #eee; font-size: 13px; }
  tr:nth-child(even) td { background: #f8f9fa; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 700; }
  .badge-high { background: #e8f8f5; color: #1e8449; }
  .badge-medium { background: #fef9e7; color: #b7950b; }
  .badge-low { background: #fde8e8; color: #c0392b; }
  .limitations { background: #fff8e1; border-left: 4px solid #f39c12; padding: 16px; border-radius: 4px; }
  .footer { background: #f8f9fa; padding: 24px 48px; font-size: 12px; color: #666; }
  .meta-row { display: flex; gap: 32px; margin-top: 16px; }
  .meta-item { flex: 1; }
  .meta-label { font-size: 11px; text-transform: uppercase; color: #666; letter-spacing: 1px; }
  .meta-value { font-size: 16px; font-weight: 700; color: #1a3a5c; }
</style>
</head>
<body>
<div class="classification">UNCLASSIFIED // FOR OFFICIAL USE ONLY — SYNTHETIC DEMO DATA</div>
<div class="header">
  <h1>OrganizationTwin AI — Mission Readiness Report</h1>
  <div class="subtitle">DLA Mission Intelligence Platform | MissionGraph AI v0.1.0 | Generated: {{ generated_at }}</div>
</div>

<div class="section">
  <h2>Executive Summary</h2>
  <p>This report presents a digital twin analysis of organizational mission readiness,
  workforce capacity, process bottlenecks, and automation opportunities across
  <strong>{{ total_org_units }}</strong> organizational units with
  <strong>{{ total_workers }}</strong> synthetic workers.</p>
  <div class="meta-row">
    <div class="meta-item"><div class="meta-label">Org Units</div><div class="meta-value">{{ total_org_units }}</div></div>
    <div class="meta-item"><div class="meta-label">Avg Readiness</div><div class="meta-value">{{ avg_readiness }}%</div></div>
    <div class="meta-item"><div class="meta-label">Automation Candidates</div><div class="meta-value">{{ automation_count }}</div></div>
    <div class="meta-item"><div class="meta-label">Est. Hours Saved/Wk</div><div class="meta-value">{{ hours_saved }}</div></div>
  </div>
</div>

<div class="section">
  <h2>Baseline Readiness by Org Unit</h2>
  <table>
    <thead><tr><th>Org Unit</th><th>Readiness Score</th><th>Workforce Capacity</th><th>Skill Coverage</th><th>Bottleneck Severity</th><th>Risk Tier</th></tr></thead>
    <tbody>
    {% for ou in org_units %}
      <tr>
        <td><strong>{{ ou.name }}</strong></td>
        <td>{{ "%.0f"|format((ou.readiness_score or 0)*100) }}%</td>
        <td>{{ "%.0f"|format((ou.wc_score or 0)*100) }}%</td>
        <td>{{ "%.0f"|format((ou.sc_score or 0)*100) }}%</td>
        <td>{{ ou.bottleneck or 'Medium' }}</td>
        <td><span class="badge badge-{{ ou.risk_tier or 'medium' }}">{{ (ou.risk_tier or 'medium')|upper }}</span></td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
</div>

<div class="section">
  <h2>Top Automation Candidates</h2>
  <table>
    <thead><tr><th>Task / Process</th><th>Automation Score</th><th>Type</th><th>Est. Hrs Saved/Wk</th><th>Priority</th></tr></thead>
    <tbody>
    {% for ac in automation_candidates %}
      <tr>
        <td>{{ ac.name }}</td>
        <td>{{ "%.2f"|format(ac.total_automation_score or 0) }}</td>
        <td>{{ ac.automation_type or 'RPA' }}</td>
        <td>{{ ac.estimated_hours_saved_weekly or 0 }}</td>
        <td><span class="badge badge-{{ ac.priority or 'medium' }}">{{ (ac.priority or 'medium')|upper }}</span></td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
</div>

<div class="section">
  <h2>Readiness Score Methodology</h2>
  <table>
    <thead><tr><th>Component</th><th>Weight</th><th>Description</th></tr></thead>
    <tbody>
      <tr><td>Workforce Capacity</td><td>25%</td><td>Staff availability × fill rate vs authorized headcount</td></tr>
      <tr><td>Skill Coverage</td><td>20%</td><td>Ratio of required skills covered by current workforce</td></tr>
      <tr><td>Process Bottleneck Severity</td><td>20%</td><td>Inverse of bottleneck severity across critical workflows</td></tr>
      <tr><td>System Dependency Risk</td><td>15%</td><td>Risk from system outages and availability gaps</td></tr>
      <tr><td>Manual Work Burden</td><td>10%</td><td>Inverse of manual work hours as % of total capacity</td></tr>
      <tr><td>Automation Readiness</td><td>10%</td><td>Proportion of tasks eligible for automation</td></tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>Limitations and Caveats</h2>
  <div class="limitations">
    <strong>Important:</strong> This report uses synthetic demonstration data only.
    All workforce figures, org unit names, and workflow data are fabricated.
    Readiness scores are deterministic calculations from synthetic inputs.
    Simulation results represent modeled projections, not operational predictions.
    All AI findings require human analyst review before use in decision-making.
  </div>
</div>

<div class="footer">
  MissionGraph AI v0.1.0 | OrganizationTwin AI | DLA SBIR Topic DLA26BZ03-NV011 | Generated: {{ generated_at }}
  <br>FOR DEMONSTRATION PURPOSES ONLY — SYNTHETIC DATA
</div>
</body>
</html>
"""


def generate_vendor_report(db: Session, user_id: str, mission_app_id: str) -> Report:
    from models.vendorgraph_models import Vendor, SupplierRiskScore, DependencyScore

    vendors = db.query(Vendor).all()
    risk_data = []
    critical_count = medium_count = low_count = 0

    for v in vendors:
        srs = db.query(SupplierRiskScore).filter_by(vendor_id=v.id).order_by(SupplierRiskScore.calculated_at.desc()).first()
        dep = db.query(DependencyScore).filter_by(vendor_id=v.id).order_by(DependencyScore.calculated_at.desc()).first()
        tier = (srs.risk_tier if srs else "low")
        if tier in ("critical", "high"):
            critical_count += 1
        elif tier == "medium":
            medium_count += 1
        else:
            low_count += 1

        risk_data.append({
            "name": v.name,
            "cage_code": v.cage_code,
            "dep_score": dep.total_score if dep else None,
            "risk_score": srs.total_score if srs else None,
            "risk_tier": tier,
            "dla_pct": round(v.dla_revenue_pct or 0, 1),
            "review_status": "Pending Review",
        })

    risk_data.sort(key=lambda x: x.get("risk_score") or 0, reverse=True)

    contracts = []
    for v in vendors:
        contracts.extend(v.contracts)

    env = Environment(loader=BaseLoader())
    tmpl = env.from_string(VENDOR_REPORT_TEMPLATE)
    html = tmpl.render(
        generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        total_vendors=len(vendors),
        total_contracts=len(contracts),
        critical_count=critical_count,
        medium_count=medium_count,
        low_count=low_count,
        pending_count=len(vendors),
        vendors=risk_data,
    )

    report = Report(
        mission_app_id=mission_app_id,
        created_by_id=user_id,
        title=f"Vendor Economic Dependency Risk Report — {datetime.utcnow().strftime('%Y-%m-%d')}",
        report_type="vendor_risk",
        status="complete",
        html_content=html,
        completed_at=datetime.utcnow(),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def generate_org_report(db: Session, user_id: str, mission_app_id: str) -> Report:
    org_units = db.query(OrgUnit).filter(OrgUnit.parent_id == None).all()  # noqa: E711
    all_workers_count = db.query(OrgUnit).count()
    automation_candidates = db.query(AutomationCandidate).order_by(AutomationCandidate.total_automation_score.desc()).limit(10).all()

    ou_data = []
    readiness_scores = []
    for ou in org_units:
        rs = db.query(ReadinessScore).filter_by(org_unit_id=ou.id).order_by(ReadinessScore.calculated_at.desc()).first()
        score = rs.total_score if rs else 0.65
        readiness_scores.append(score)
        ou_data.append({
            "name": ou.name,
            "readiness_score": score,
            "wc_score": rs.workforce_capacity_score if rs else 0.7,
            "sc_score": rs.skill_coverage_score if rs else 0.65,
            "bottleneck": "High" if score < 0.6 else "Medium",
            "risk_tier": rs.risk_tier if rs else "medium",
        })

    avg_readiness = round(sum(readiness_scores) / max(len(readiness_scores), 1) * 100)
    total_hours_saved = sum(ac.estimated_hours_saved_weekly or 0 for ac in automation_candidates)

    env = Environment(loader=BaseLoader())
    tmpl = env.from_string(ORG_REPORT_TEMPLATE)
    html = tmpl.render(
        generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        total_org_units=len(org_units),
        total_workers=all_workers_count,
        avg_readiness=avg_readiness,
        automation_count=len(automation_candidates),
        hours_saved=round(total_hours_saved),
        org_units=ou_data,
        automation_candidates=automation_candidates,
    )

    report = Report(
        mission_app_id=mission_app_id,
        created_by_id=user_id,
        title=f"Mission Readiness Report — {datetime.utcnow().strftime('%Y-%m-%d')}",
        report_type="org_readiness",
        status="complete",
        html_content=html,
        completed_at=datetime.utcnow(),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
