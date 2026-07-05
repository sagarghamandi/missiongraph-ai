# MissionGraph AI — Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    MissionGraph AI Platform                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐     ┌──────────────────────────────────────┐  │
│  │   Next.js    │────▶│         FastAPI Backend               │  │
│  │   Frontend   │◀────│                                      │  │
│  │              │     │  /api/v1/auth/                        │  │
│  │  - Dashboard │     │  /api/v1/core/                        │  │
│  │  - VendorG.  │     │  /api/v1/vendorgraph/                 │  │
│  │  - OrgTwin   │     │  /api/v1/organizationtwin/            │  │
│  └──────────────┘     └─────────────┬────────────────────────┘  │
│                                      │                           │
│              ┌───────────────────────┼──────────────────┐       │
│              │                       │                  │       │
│     ┌────────▼──────┐    ┌──────────▼──────┐  ┌───────▼────┐  │
│     │  PostgreSQL   │    │  Scoring Service │  │ AI Service │  │
│     │               │    │  (deterministic) │  │ (mock/OAI) │  │
│     │  - Core models│    │                  │  │            │  │
│     │  - VendorGraph│    │  DependencyScore  │  │ Evidence   │  │
│     │  - OrgTwin    │    │  SupplierRisk     │  │ Guardrails │  │
│     └───────────────┘    │  ReadinessScore   │  └────────────┘  │
│                          │  AutomationScore  │                   │
│                          └──────────────────┘                   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## Core Design Principles

### 1. Reusable Core Platform
All shared functionality (entities, relationships, risk signals, recommendations, reviews, audit log, reports) lives in the core data model and is shared across mission apps.

### 2. Mission App Modularity
VendorGraph and OrganizationTwin are separate modules that extend the core. New mission apps can be added by:
- Adding new SQLAlchemy models in `models/`
- Adding new FastAPI routers in `routers/`
- Adding new Next.js pages in `apps/web/src/app/`
- Registering in `MissionApp` table

### 3. Deterministic Scoring
All risk scores are calculated deterministically from evidence:
- No AI-generated scores
- Formula weights are documented and transparent
- Confidence reflects data completeness, not model uncertainty

### 4. Evidence Provenance
Every finding traces back to:
- Source document (SourceDocument)
- Evidence span (EvidenceSpan)
- Score inputs (component scores)
- Confidence score
- Calculated timestamp

### 5. Human Review Workflow
AI findings go through mandatory human review:
```
Draft → Pending Review → Approved | Rejected | Needs More Evidence | Escalated → Exported
```

### 6. Audit Trail
Every platform action is logged to `AuditEvent`:
- User login/register
- Dataset upload/ingestion
- Score calculation
- AI response generation
- Human review decision
- Report export

## Data Flow

```
1. Synthetic Data (CSV/JSON)
        │
        ▼
2. Ingestion Service
   - Parse and validate
   - Create DataSource + SourceDocument records
   - Create EvidenceSpan records
        │
        ▼
3. Entity Resolution Service
   - Create Entity records
   - Create Relationship records (vendor → parent company, etc.)
        │
        ▼
4. Scoring Service (deterministic)
   - Calculate DependencyScore / ReadinessScore
   - Create RiskSignal records
   - Generate Recommendation records
        │
        ▼
5. AI Agent Service
   - Generate evidence-grounded explanations
   - Cite EvidenceSpan IDs
   - State confidence and limitations
   - Guardrail: refuse if insufficient evidence
        │
        ▼
6. Human Review
   - Analyst reviews AI finding
   - Approve / Reject / Escalate
   - All decisions logged to AuditEvent
        │
        ▼
7. Report Export
   - Generate HTML report
   - Include evidence table
   - Log export to AuditEvent
```

## Security Design

- JWT authentication with configurable expiry
- Role-based access: analyst | reviewer | admin
- Classification banner on all pages
- No PII in synthetic data
- AI guardrails prevent hallucinated scores
- All actions audited

## Technology Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| Frontend | Next.js 14, React, TypeScript | Modern federal-enterprise UI |
| Styling | Tailwind CSS, shadcn/ui | Consistent component system |
| Charts | Recharts | Flexible, accessible charts |
| Graph Viz | React Flow | Knowledge graph visualization |
| State | Zustand, React Query | Simple, predictable state |
| API | FastAPI, Pydantic | Fast, type-safe Python API |
| ORM | SQLAlchemy 2.0 | Mature, flexible ORM |
| Database | PostgreSQL | Enterprise-grade RDBMS |
| Auth | JWT (python-jose) + bcrypt | Stateless authentication |
| Templating | Jinja2 | HTML report generation |
| AI | Mock mode (default) + OpenAI | Switchable AI backend |
| Infra | Docker Compose | Local development |

## Known Limitations (MVP)

1. **PostgreSQL only** — pgvector and Neo4j are not implemented in MVP
2. **No real data ingestion** — synthetic data only; no live API connectors
3. **Mock AI** — production would use Azure OpenAI with content filtering
4. **No RBAC enforcement** — role field exists but is not enforced in API routes
5. **No file upload UI** — data is seeded; upload endpoint stubbed
6. **No background jobs** — scoring is synchronous in MVP (Celery/Redis wired but not used)
7. **HTML reports only** — PDF generation requires WeasyPrint setup
8. **No SSO/CAC** — uses simple email/password for demo

## Future Roadmap (Phase II)

- Real DLA data connectors (FPDS-NG, SAM.gov, USASpending.gov, GFEBS)
- Azure OpenAI integration with content filtering
- CAC/PIV authentication
- pgvector semantic search across evidence spans
- Neo4j graph database backend
- Celery background processing
- Role enforcement and audit signing
- IL4/IL5 deployment configuration
- PDF report generation
- Entity resolution with fuzzy matching
- Continuous monitoring and alerting
