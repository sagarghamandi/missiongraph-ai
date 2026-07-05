# MissionGraph AI

**Secure, provenance-aware AI platform for federal mission intelligence.**

MVP Phase I Technical Feasibility Demonstration for DLA SBIR Solicitation 26.BZ, Topics NV011 & NV012.

---

## Mission Applications

| App | SBIR Topic | Description |
|-----|-----------|-------------|
| **VendorGraph AI** | DLA26BZ03-NV012 | AI-powered vendor economic dependency analysis |
| **OrganizationTwin AI** | DLA26BZ03-NV011 | Digital twin for organizational mission readiness |

---

## Quick Start (Docker Compose)

### Prerequisites
- Docker Desktop installed and running
- 4GB+ RAM available for containers

### 1. Clone and start

```bash
cd missiongraph-ai
docker compose up -d db redis
```

### 2. Seed synthetic data

```bash
docker compose run --rm seed
```

### 3. Start the API

```bash
docker compose up -d api
```

### 4. Verify API is running

```bash
curl http://localhost:8000/
# → {"message": "MissionGraph AI API", "version": "0.1.0"}
curl http://localhost:8000/api/v1/core/health
# → {"status": "ok", "ai_mode": "mock"}
```

### 5. Start the frontend

```bash
cd apps/web
npm install
npm run dev
```

Open http://localhost:3000

---

## Quick Start (Local Python, no Docker)

### Prerequisites
- Python 3.11+
- PostgreSQL 15+ running locally
- Node.js 20+

### Backend setup

```bash
cd apps/api

# Create virtualenv
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env: set DATABASE_URL to your local PostgreSQL

# Create database
createdb missiongraph
createuser missiongraph
psql -c "ALTER USER missiongraph PASSWORD 'missiongraph';"
psql -c "GRANT ALL PRIVILEGES ON DATABASE missiongraph TO missiongraph;"

# Initialize DB and seed data
python seed_data.py

# Start API
uvicorn main:app --reload --port 8000
```

### Frontend setup

```bash
cd apps/web
npm install

# Set API URL
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

npm run dev
```

Open http://localhost:3000

---

## Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Analyst | analyst@missiongraph.gov | analyst1234 |
| Reviewer | reviewer@missiongraph.gov | reviewer1234 |
| Admin | admin@missiongraph.gov | admin1234 |

---

## Synthetic Data

All data is synthetic — fabricated for demonstration purposes only.

| Dataset | Count |
|---------|-------|
| Vendors | 50 |
| Parent Companies | 8 |
| Contracts | ~200 |
| Purchase Orders | ~400 |
| Invoices | ~800 |
| Revenue Records | 200 (4 fiscal years) |
| Org Units | 8 |
| Roles | 25 |
| Workers | 75 |
| Workflows | 15 |
| Workflow Tasks | ~100 |
| Manual Work Items | 40 |
| Automation Candidates | ~20 |

---

## API Documentation

After starting the API, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

Key endpoints:
```
POST /api/v1/auth/token          Login
GET  /api/v1/vendorgraph/vendors  List vendors with risk scores
GET  /api/v1/vendorgraph/graph    Vendor relationship graph
POST /api/v1/vendorgraph/ai/query AI assistant query
POST /api/v1/vendorgraph/report   Generate vendor risk report
GET  /api/v1/organizationtwin/org-units  List org units
POST /api/v1/organizationtwin/simulate  Run scenario simulation
POST /api/v1/organizationtwin/ai/query  AI assistant query
GET  /api/v1/core/audit           Audit log
```

---

## AI Configuration

Default: **Mock mode** (no API key required)

To enable OpenAI:
```env
AI_MODE=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
```

AI guardrail behavior:
- If evidence is insufficient, the AI responds with `INSUFFICIENT EVIDENCE: [reason]`
- Every response includes confidence score and evidence citations
- Every response includes a LIMITATIONS section
- Human review is always recommended for high-stakes findings

---

## Running Tests

```bash
cd apps/api
pip install pytest pytest-asyncio
pytest tests/ -v
```

Tests cover:
- Vendor dependency scoring
- Supplier risk scoring
- Organizational readiness scoring
- Automation candidate scoring
- AI mock responses and guardrails
- Human review status transitions
- Audit event creation

---

## Demo Scripts

See `docs/demo-scripts/`:
- `vendorgraph_demo.md` — Step-by-step VendorGraph AI demo
- `organizationtwin_demo.md` — Step-by-step OrganizationTwin AI demo

---

## Architecture

See `docs/architecture/README.md` for full architecture documentation including:
- System diagram
- Data flow
- Core design principles
- Technology stack
- Known limitations
- Future roadmap

---

## Project Structure

```
missiongraph-ai/
├── apps/
│   ├── api/                    # FastAPI backend
│   │   ├── main.py
│   │   ├── models/             # SQLAlchemy models
│   │   ├── routers/            # API routes
│   │   ├── services/           # Business logic
│   │   ├── core/               # Config, database
│   │   ├── tests/              # Test suite
│   │   └── seed_data.py        # Synthetic data seeder
│   └── web/                    # Next.js frontend
│       └── src/
│           ├── app/            # Pages (App Router)
│           ├── components/     # Shared + domain components
│           └── lib/            # API client, utilities, store
├── docs/
│   ├── architecture/
│   └── demo-scripts/
├── docker-compose.yml
└── README.md
```

---

## Classification

**FOR DEMONSTRATION PURPOSES ONLY — SYNTHETIC DATA**

All data generated by this application is fabricated and does not represent real vendors,
contracts, personnel, or organizations. The platform demonstrates technical feasibility
for DLA SBIR Phase I evaluation.

---

## SBIR Alignment

| Element | VendorGraph (NV012) | OrganizationTwin (NV011) |
|---------|-------------------|------------------------|
| Core Need | Automated vendor dependency evaluation | Digital twin for mission readiness |
| Data Sources | Contract, financial, transaction data | Workforce, workflow, system data |
| AI Role | Evidence-grounded explanation | Readiness scoring + scenario simulation |
| Output | Dependency + risk scores | Readiness + automation scores |
| Reports | Vendor risk report | Mission readiness report |
| Human Review | Analyst approval workflow | Same core workflow |
| Audit | Full event log | Full event log |
