# VendorGraph AI — Demo Script

**DLA SBIR Topic:** DLA26BZ03-NV012 | **Platform:** MissionGraph AI v0.1.0

---

## Prerequisites
- Application running (`docker compose up`)
- Synthetic data loaded (`docker compose run seed`)
- Open browser to http://localhost:3000

---

## Step 1: Login
1. Navigate to http://localhost:3000
2. Login as `analyst@missiongraph.gov` / `analyst1234`
3. Observe classification banner: "UNCLASSIFIED // FOR OFFICIAL USE ONLY"

## Step 2: Platform Dashboard
1. View the MissionGraph AI landing dashboard
2. Note the two mission applications: VendorGraph AI and OrganizationTwin AI
3. Review recent audit events
4. Click **Launch VendorGraph AI**

## Step 3: VendorGraph Dashboard
1. Observe risk distribution pie chart
2. Note: ~30% of vendors are Critical or High risk
3. Review "Top 10 Highest-Risk Vendors" bar chart
4. Review High-Priority Vendor Review Queue table

**Talking Point:** "This dashboard gives DLA analysts an immediate view of which vendors pose the greatest economic dependency risk, without requiring manual analysis of transaction data."

## Step 4: Vendor List (Full Inventory)
1. Click **Vendor List** in the sidebar
2. Show search and filter capabilities (filter to "Critical" tier)
3. Note the DLA Revenue % column — vendors above 60% are highlighted in red
4. Note the CAGE code, business type, financial distress flags

## Step 5: Open High-Risk Vendor Profile
1. Click on the top-ranked vendor (first in critical tier)
2. Observe the Supplier Risk Score and Dependency Score breakdown
3. Walk through each score component:
   - **Revenue Concentration (40%):** "This vendor derives X% of revenue from DLA"
   - **Contract-Type Risk (15%):** "The portfolio includes sole-source and T&M contracts"
   - **Financial Distress (10%):** "No/significant distress signals detected"
4. Review the Revenue Trend chart (FY2021-2024)
5. Review the Contract Portfolio chart
6. Scroll to contract list — show contract types

**Talking Point:** "Every score component is linked to evidence from the data. The confidence score reflects data completeness — if we had certified financial statements, confidence would increase."

## Step 6: Ask AI for Explanation
1. Scroll to the AI Assistant panel
2. Click preset: **"Explain dependency score"**
3. Watch mock AI response generate
4. Point out:
   - Finding ID
   - Confidence percentage
   - Evidence citations (EV-XXXX)
   - Limitations section
   - Human review disclaimer
5. Click preset: **"Generate audit summary"**

**Talking Point:** "The AI assistant is designed for federal use. It cites evidence, states confidence, and always includes a limitations section. If evidence is insufficient, it says so — it cannot invent scores."

## Step 7: Vendor Relationship Graph
1. Click **Relationship Graph** in sidebar
2. Show the knowledge graph of vendor-parent company relationships
3. Point out color-coding by risk tier
4. Click on a critical-risk vendor node to show details panel
5. Show subsidiary connections to parent companies
6. Explain: "Foreign-owned subsidiaries appear here — ownership opacity is a scored risk factor"

## Step 8: Human Review Queue
1. Click **Review Queue** in sidebar
2. Show pending AI findings awaiting analyst review
3. Add a note: "Verified against CAGE file — owner confirmed"
4. Click **Approve** on one finding
5. Show confirmation message and audit log update

## Step 9: Export Report
1. Click **Reports** in sidebar
2. Click **Generate Report**
3. When complete, click **Open Report**
4. Walk through the HTML report:
   - Classification banner
   - Executive summary with risk counts
   - Vendor risk ranking table
   - Methodology section with formula weights
   - Limitations and caveats section
5. "This report is audit-ready and generation is logged to the audit trail"

## Step 10: Audit Log
1. Click **Audit Log** in sidebar
2. Show events from this demo session:
   - USER_LOGIN
   - SCORE_CALCULATED
   - AI_RESPONSE_GENERATED
   - HUMAN_REVIEW_DECISION
   - REPORT_EXPORTED

**Closing:** "MissionGraph AI provides DLA with a Phase I technical feasibility demonstration of automated vendor dependency scoring, evidence-grounded AI explanation, human-in-the-loop review, and audit-ready reporting — all from a reusable, modular core platform."
