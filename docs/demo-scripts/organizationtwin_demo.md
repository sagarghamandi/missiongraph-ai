# OrganizationTwin AI — Demo Script

**DLA SBIR Topic:** DLA26BZ03-NV011 | **Platform:** MissionGraph AI v0.1.0

---

## Prerequisites
- Application running (`docker compose up`)
- Synthetic data loaded (`docker compose run seed`)
- Open browser to http://localhost:3000

---

## Step 1: Login and Navigate
1. Login as `analyst@missiongraph.gov` / `analyst1234`
2. From Platform Dashboard, click **Launch OrganizationTwin AI**

## Step 2: OrganizationTwin Dashboard
1. Review Mission Readiness by Org Unit bar chart
2. Note the Readiness Dimensions radar chart (6 dimensions)
3. Review org unit table with readiness scores and risk tiers
4. Identify the lowest-scoring unit for demonstration

**Talking Point:** "This digital twin gives DLA leadership a single view of organizational readiness across all directorates — not just headcount, but skill coverage, process health, and automation readiness."

## Step 3: Workforce Capacity View
1. Click **Workforce View** in sidebar
2. Show each directorate's staffing fill rate vs authorized headcount
3. Point out units below 85% fill rate — highlighted in yellow/red
4. Explain readiness score components are visible per unit

## Step 4: Workflow Map
1. Click **Workflows** in sidebar
2. Show manual step percentage chart — Invoice Processing at 55% manual
3. Review bottleneck severity by workflow
4. Highlight critical workflows: Invoice Processing, Inventory Replenishment
5. Explain: "This analysis identifies WHERE manual work concentrates and which workflows create mission risk"

## Step 5: Automation Candidates
1. Click **Automation** in sidebar
2. Show total estimated hours saved per week
3. Review top automation candidates:
   - Invoice Matching: RPA, saves X hrs/week
   - Contract Data Entry: RPA, rule clarity 90%
   - Weekly Reports: AI-assisted generation
4. Open a candidate — walk through 6 score dimensions:
   - Repeatability, Rule Clarity, Data Availability, Volume, Human Review, Risk

**Talking Point:** "The automation scoring is deterministic — it scores based on evidence from the workflow and task data, not AI opinion. An analyst can verify every input."

## Step 6: Scenario Builder — Surge
1. Click **Scenario Builder** in sidebar
2. Select **Surge Scenario** (35% workload increase)
3. Click **Run Simulation**
4. Review results:
   - Workforce utilization jumps from 78% to projected 105%
   - Backlog accumulation: 14 days within 30 days
   - Critical finding: capacity shortfall
5. Review recommendations: surge staffing + triage automation

**Talking Point:** "This is a deterministic simulation — every delta is calculated from actual workflow throughput data. Confidence is shown explicitly."

## Step 7: Scenario Builder — Personnel Loss
1. Select **20% Personnel Loss** scenario
2. Click **Run Simulation**
3. Show critical skill gap findings
4. Note which roles are single points of failure
5. "20% loss of experienced personnel creates X% readiness degradation"

## Step 8: Scenario Builder — AI Teaming
1. Select **AI-Human Teaming** scenario
2. Click **Run Simulation**
3. Show positive readiness improvement (+18%)
4. Manual work burden reduction (240 → 180 hrs/week)
5. Backlog improvement

## Step 9: AI Assistant
1. Click preset: **"Which workflows create largest readiness risk?"**
2. Show evidence-grounded response with confidence
3. Click preset: **"Which manual tasks should be automated first?"**
4. Click: **"Generate leadership readiness report"**
5. Show the LIMITATIONS section — AI knows what it doesn't know

## Step 10: Export Report
1. Click **Reports** in sidebar
2. Generate the Mission Readiness Report
3. Open report — show:
   - Executive summary
   - Readiness by org unit table
   - Top automation candidates
   - Methodology
   - Limitations

**Closing:** "OrganizationTwin AI demonstrates that DLA can build a living digital twin of its organization from existing workforce, workflow, and system data — enabling scenario planning, readiness tracking, and automation prioritization without requiring new data infrastructure."
