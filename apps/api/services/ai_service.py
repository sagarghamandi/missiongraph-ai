"""
AI service abstraction. Supports mock mode (no API key required) and OpenAI.
All responses must cite evidence IDs and state uncertainty explicitly.
If evidence is insufficient, the AI returns a guardrail response.
"""
import json
import re
from typing import Optional
from core.config import settings

INSUFFICIENT_EVIDENCE_MSG = (
    "INSUFFICIENT EVIDENCE: The available data does not provide enough information "
    "to answer this question with acceptable confidence. More data is needed before "
    "a reliable determination can be made."
)

# ── Mock AI response library ──────────────────────────────────────────────────

MOCK_RESPONSES = {
    "vendor_dependency": lambda ctx: f"""
## Economic Dependency Analysis

**Finding ID:** {ctx.get('finding_id', 'N/A')}
**Confidence:** {ctx.get('confidence', 0.82):.0%}
**Evidence Sources:** {', '.join(ctx.get('evidence_ids', ['EV-001', 'EV-002', 'EV-003']))}

**Assessment:**
Based on the available transactional and financial data, **{ctx.get('vendor_name', 'this vendor')}**
shows significant economic dependency on DLA. The analysis identified that approximately
**{ctx.get('dla_revenue_pct', 73)}%** of estimated annual revenue derives from DLA contracts,
exceeding the 60% threshold for high-dependency classification.

**Key Evidence:**
- Revenue concentration score: {ctx.get('revenue_concentration', 0.73):.2f} (derived from FY2023-2024 contract obligations)
- Contract type risk: {ctx.get('contract_type_risk', 0.68):.2f} (sole-source and T&M contracts represent 65% of portfolio value)
- Financial indicators: {ctx.get('financial_distress', 0.2):.2f} risk score (no distress signals detected)

**Limitations:**
Revenue estimates are derived from USASpending.gov proxy data and vendor-reported figures.
Actual private revenue may differ. Confidence reflects data completeness of {ctx.get('data_quality', 85)}%.

**Recommended Action:**
Prioritize for analyst review. Consider requesting certified financial statements to validate revenue concentration.
""",

    "vendor_contract_risk": lambda ctx: f"""
## Contract-Type Risk Assessment

**Finding ID:** {ctx.get('finding_id', 'N/A')}
**Confidence:** {ctx.get('confidence', 0.79):.0%}

**Assessment:**
The contract portfolio for **{ctx.get('vendor_name', 'this vendor')}** presents elevated risk.
{ctx.get('sole_source_pct', 42)}% of total obligated value is through sole-source awards, creating
competition risk and limiting DLA's negotiating leverage.

**Contract Mix:**
- Fixed-Price: {ctx.get('fp_pct', 28)}% (low risk)
- Cost-Reimbursement: {ctx.get('cr_pct', 18)}% (moderate risk)
- Time & Materials: {ctx.get('tm_pct', 12)}% (high risk)
- Sole-Source: {ctx.get('ss_pct', 42)}% (critical risk)

**Evidence:** Contract award data from FPDS-NG synthetic extract (FY2022-2024).

**Limitations:** Contract type classifications are based on award type codes.
Hybrid contracts may be miscategorized.
""",

    "org_readiness": lambda ctx: f"""
## Mission Readiness Assessment

**Finding ID:** {ctx.get('finding_id', 'N/A')}
**Confidence:** {ctx.get('confidence', 0.85):.0%}

**Assessment:**
**{ctx.get('org_unit', 'This organization')}** has a Mission Readiness Score of **{ctx.get('readiness_score', 0.67):.0%}**,
classified as **{ctx.get('risk_tier', 'MEDIUM')}** risk.

**Key Findings:**
- Workforce capacity at {ctx.get('workforce_capacity', 0.71):.0%} of authorized headcount
- Skill coverage gaps identified in: {', '.join(ctx.get('skill_gaps', ['data analysis', 'cybersecurity']))}
- {ctx.get('bottleneck_count', 3)} high-severity workflow bottlenecks detected
- Manual work burden: {ctx.get('manual_hours_weekly', 240)} hours/week across {ctx.get('worker_count', 12)} workers

**Top Risk:** Single point of failure in the {ctx.get('spof_role', 'Senior Contract Specialist')} role —
only one qualified incumbent, no documented succession.

**Evidence:** Workforce data extracted from synthetic HR system records.
Bottleneck analysis based on workflow task timing data.
""",

    "automation_candidates": lambda ctx: f"""
## Automation Candidate Prioritization

**Finding ID:** {ctx.get('finding_id', 'N/A')}
**Confidence:** {ctx.get('confidence', 0.82):.0%}

**Assessment:**
Analysis of {ctx.get('task_count', 40)} manual work items identified **{ctx.get('candidate_count', 8)}**
high-priority automation candidates with a combined estimated savings of
**{ctx.get('total_hours_saved', 180)} hours/week**.

**Top 3 Automation Candidates:**

1. **{ctx.get('top1_name', 'Requisition Data Entry')}** — Score: {ctx.get('top1_score', 0.88):.2f}
   - Type: RPA/rule-based automation
   - Est. savings: {ctx.get('top1_hours', 45)} hrs/week
   - Evidence: High repeatability (rule-clarity score 0.90), structured data format

2. **{ctx.get('top2_name', 'Contract Status Reporting')}** — Score: {ctx.get('top2_score', 0.81):.2f}
   - Type: AI-assisted document generation
   - Est. savings: {ctx.get('top2_hours', 32)} hrs/week

3. **{ctx.get('top3_name', 'Invoice Matching and Routing')}** — Score: {ctx.get('top3_score', 0.77):.2f}
   - Type: ML classification + workflow automation
   - Est. savings: {ctx.get('top3_hours', 28)} hrs/week

**Limitations:** Automation feasibility scores are estimates. Actual implementation
complexity requires detailed process analysis and system integration assessment.
""",

    "surge_scenario": lambda ctx: f"""
## Surge Scenario Analysis: 35% Workload Increase

**Finding ID:** {ctx.get('finding_id', 'N/A')}
**Confidence:** {ctx.get('confidence', 0.74):.0%}

**Scenario:** Workload increases by 35% due to operational surge requirements.

**Projected Impact:**
- Current capacity utilization: {ctx.get('baseline_utilization', 78)}%
- Projected utilization under surge: {ctx.get('surge_utilization', 105)}%
- **Projected capacity shortfall: {ctx.get('shortfall_pct', 27)}%**
- Estimated backlog accumulation: {ctx.get('backlog_days', 14)} days within 30 days

**Critical Bottlenecks Under Surge:**
- {ctx.get('bottleneck1', 'Contract review queue: 340% above sustainable throughput')}
- {ctx.get('bottleneck2', 'Document triage: insufficient staff for increased volume')}
- {ctx.get('bottleneck3', 'Approval workflow: single-reviewer dependency creates chokepoint')}

**Recommended Mitigations:**
1. Activate surge staffing plan (pre-identified positions)
2. Implement triage automation for document routing (saves est. 60 hrs/week)
3. Enable dual-reviewer approval for non-critical items

**Uncertainty:** This simulation uses historical throughput data. Actual surge
composition and timing may differ from modeled assumptions.
""",

    "general_insufficient": lambda ctx: INSUFFICIENT_EVIDENCE_MSG,
}


def _build_mock_response(query_type: str, context: dict) -> dict:
    handler = MOCK_RESPONSES.get(query_type, MOCK_RESPONSES["general_insufficient"])
    text = handler(context).strip()
    confidence = context.get("confidence", 0.75)
    evidence_ids = context.get("evidence_ids", [])

    return {
        "response_text": text,
        "confidence": confidence,
        "evidence_ids": evidence_ids,
        "query_type": query_type,
        "ai_mode": "mock",
        "guardrail_triggered": query_type == "general_insufficient",
        "disclaimer": (
            "This response was generated by MissionGraph AI Mock Mode. "
            "All findings cite synthetic evidence. Human review is required before operational use."
        ),
    }


async def _openai_response(prompt: str, system_prompt: str) -> dict:
    try:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        resp = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        text = resp.choices[0].message.content
        confidence = 0.85
        evidence_ids = re.findall(r"EV-\d+", text)
        return {
            "response_text": text,
            "confidence": confidence,
            "evidence_ids": evidence_ids,
            "query_type": "openai",
            "ai_mode": "openai",
            "guardrail_triggered": "INSUFFICIENT EVIDENCE" in text,
            "disclaimer": "Generated by OpenAI model. Human review required.",
        }
    except Exception as e:
        return {
            "response_text": f"AI service error: {str(e)}",
            "confidence": 0.0,
            "evidence_ids": [],
            "query_type": "error",
            "ai_mode": "error",
            "guardrail_triggered": True,
            "disclaimer": "AI service unavailable.",
        }


SYSTEM_PROMPT = """You are MissionGraph AI, a federal mission intelligence assistant.
Your role is to analyze vendor dependency, organizational readiness, and operational risk.

RULES:
1. Always cite evidence IDs (format: EV-XXXX) when making claims.
2. Always state your confidence level explicitly (e.g., "Confidence: 82%").
3. If evidence is insufficient, respond ONLY with "INSUFFICIENT EVIDENCE: [reason]".
4. Never fabricate specific numbers not supported by the provided context.
5. Always include a LIMITATIONS section.
6. Recommend human review for all high-stakes findings.
"""


async def ask_ai(
    query_type: str,
    context: dict,
    user_prompt: Optional[str] = None,
) -> dict:
    """
    Main AI entrypoint. Routes to mock or live backend based on settings.ai_mode.
    """
    if settings.ai_mode == "mock":
        return _build_mock_response(query_type, context)

    if settings.ai_mode == "openai" and settings.openai_api_key:
        prompt = user_prompt or json.dumps(context, indent=2)
        return await _openai_response(prompt, SYSTEM_PROMPT)

    # Fallback to mock if no API key configured
    return _build_mock_response(query_type, context)
