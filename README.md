<div align="center">

# 🧭 Intelligent Travel Planning Agent

### Research-grounded itineraries, explicit constraints, and a human approval checkpoint.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-REST-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-orchestration-1C3C3C?logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![LangChain](https://img.shields.io/badge/LangChain-models%20%26%20tools-1C3C3C?logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-validation-E92063?logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-7-646CFF?logo=vite&logoColor=white)](https://vite.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![SerpAPI](https://img.shields.io/badge/SerpAPI-search-4285F4?logo=google&logoColor=white)](https://serpapi.com/)
[![SendGrid](https://img.shields.io/badge/SendGrid-email-00B3E6?logo=twilio&logoColor=white)](https://sendgrid.com/)
[![pytest](https://img.shields.io/badge/pytest-backend%20tests-0A9EDC?logo=pytest&logoColor=white)](https://pytest.org/)
[![Vitest](https://img.shields.io/badge/Vitest-frontend%20tests-6E9F18?logo=vitest&logoColor=white)](https://vitest.dev/)
[![License](https://img.shields.io/badge/license-not%20specified-lightgrey)](#license)

</div>

---

## ✈️ Product overview

Travel planning often means reconciling dates, interests, logistics, cost assumptions, and scattered destination information. This application turns a structured trip request into a source-linked itinerary draft, checks it against deterministic constraints, and pauses for a person to review it before approval or email delivery.

It is a **planning and research tool**, not a booking engine. It does not reserve flights or accommodation, guarantee opening hours, or establish current prices or availability. Confirm trip details directly with providers.

## ✨ Capabilities

- 📝 Collect origin, destination, travel dates, travellers, budget, currency, interests, pace, accommodation preferences, accessibility needs, and other constraints.
- 🔎 Research destination information, activities, local transport, and relevant visitor guidance through SerpAPI.
- 🔗 Retain returned source URLs and retrieval timestamps; show the difference between retrieved information and generated recommendations.
- 🗓️ Generate a structured, day-by-day itinerary with suggested time windows, locations, assumptions, warnings, and itemized sourced cost ranges where available.
- ✅ Validate dates, schedule density, repeated activities, source attribution, and cost-estimate labeling before presenting a reviewable draft.
- 🧑‍⚖️ Pause the LangGraph execution at a human approval interrupt. Approval and rejection are explicit API actions.
- 📧 Preview and send an approved itinerary through SendGrid only after a separate, explicit send confirmation.
- 📊 Expose request status, itinerary data, validation notes, and research sources through a versioned REST API.
- 🔭 Optionally trace LangChain/LangGraph execution to Arize Phoenix with input and output content redacted by default.

## 🧱 Technology stack

| Layer | Components | Responsibility |
|---|---|---|
| Web client | ⚛️ React · 🟦 TypeScript · ⚡ Vite · 🌬️ Tailwind CSS | Responsive trip request, progress, itinerary review, approval, and email preview flows |
| API | 🐍 Python · 🚀 FastAPI · 🧩 Pydantic | Request validation, typed responses, CORS, health check, and REST surface |
| Orchestration | 🕸️ LangGraph · 🔗 LangChain | Explicit planning graph, structured generation integration, bounded validation revision, and resumable approval checkpoint |
| Research | 🔍 SerpAPI · 🌐 Requests | Google search results with timeouts, status handling, URL validation, and retrieval timestamps |
| Persistence | 🐘 PostgreSQL · 🧰 SQLAlchemy · 🪜 Alembic | Trip records, research references, itinerary versions, approval and email statuses, and schema migrations |
| Delivery | ✉️ SendGrid | Approved itinerary email preview and provider-accepted delivery status |
| Observability | 🔭 Arize Phoenix · OpenTelemetry · OpenInference | Optional, content-redacted traces of model, tool, and graph execution |
| Quality | 🧪 pytest · 🧫 Vitest · 🧰 React Testing Library · 🦀 Ruff | Backend checks, UI tests, and Python linting |
| Local deployment | 🐳 Docker · 🐳 Compose · 🌐 Nginx | Containerized frontend, API, and PostgreSQL for local or single-host evaluation |

## 🏛️ Architecture

```mermaid
flowchart LR
    U[React + TypeScript] -->|JSON REST| API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> CP[(LangGraph PostgreSQL checkpoint)]
    API --> G[LangGraph planning graph]
    G --> R[SerpAPI research adapter]
    G --> L[LangChain structured model call]
    L --> O[OpenAI model]
    API -->|after approval| SG[SendGrid]
    G -. optional redacted traces .-> PX[Arize Phoenix]
```

```text
intelligent-travel-planning-agent/
├── backend/
│   ├── app/
│   │   ├── agents/          # Structured itinerary generation
│   │   ├── api/             # FastAPI routes and response schemas
│   │   ├── config/          # Validated environment configuration
│   │   ├── database/        # SQLAlchemy entities and repositories
│   │   ├── graph/           # LangGraph state, nodes, and routing
│   │   ├── models/          # Request, research, itinerary, and validation schemas
│   │   ├── observability/   # Optional Phoenix setup
│   │   ├── prompts/         # Versioned model instructions
│   │   ├── services/        # Research composition, validation, email
│   │   ├── tools/           # SerpAPI adapter
│   │   └── utils/           # Structured logging
│   ├── alembic/             # Database migrations
│   ├── evaluation/          # Representative evaluation inputs
│   ├── tests/
│   │   ├── unit/
│   │   └── integration/
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # Itinerary and shared UI components
│   │   ├── hooks/           # React Query workflow hooks
│   │   ├── layouts/         # Application shell/navigation
│   │   ├── pages/           # Dashboard, request, progress, review, email, history
│   │   ├── services/        # Typed API client
│   │   ├── types/           # Frontend contracts
│   │   └── utils/           # Shared date formatting
│   ├── Dockerfile
│   └── package.json
├── docs/
├── notebooks/original_travel_agent.ipynb
├── docker-compose.yml
└── README.md
```

See [architecture](docs/architecture.md), [workflow](docs/workflow.md), [API](docs/api.md), [database](docs/database.md), [deployment](docs/deployment.md), [security](docs/security.md), and [evaluation](docs/evaluation.md) notes.

## 🕸️ LangGraph workflow

```mermaid
flowchart TD
    A[Validate structured request] --> B[Plan research queries]
    B --> C[Retrieve destination results]
    C --> D[Normalize and deduplicate sourced records]
    D --> E[Generate structured itinerary]
    E --> F[Validate constraints and sources]
    F -->|invalid and revision budget remains| E
    F -->|valid or revision budget exhausted| G[Persist preview]
    G --> H{{LangGraph human approval interrupt}}
    H -->|approved| I[Approved state]
    H -->|rejected| J[Rejected state]
    I --> K[Email preview and optional SendGrid send]
```

Graph state stores JSON-compatible dictionaries so checkpoint serialization remains portable. Domain objects are validated at node boundaries. The revision limit is configured by `MAX_ITINERARY_REVISIONS` and bounded to at most three. The itinerary remains available for preview while the graph waits at approval.

## 🗃️ Persistence model

```mermaid
erDiagram
    TRIPS ||--o{ ITINERARY_VERSIONS : has
    TRIPS {
      string id PK
      string status
      json request_data
      json research_data
      json itinerary_data
      json validation_data
      string approval_status
      string email_status
      datetime created_at
      datetime updated_at
    }
    ITINERARY_VERSIONS {
      string id PK
      string trip_id FK
      int version
      json itinerary_data
      json validation_data
      datetime created_at
    }
```

Alembic migrations define the relational schema. LangGraph checkpoints are separate from the trip tables and use `PostgresSaver` in PostgreSQL mode. SQLite with an in-memory checkpoint saver is available for local development only and does not survive process restarts.

## 🔌 API surface

| Method | Path | Behavior |
|---|---|---|
| `GET` | `/healthz` | API and database readiness |
| `POST` | `/api/v1/trips` | Validate, persist, enqueue in-process workflow; returns `202` and a trip ID |
| `GET` | `/api/v1/trips/{trip_id}` | Retrieve request, status, research sources, itinerary, validation, and delivery state |
| `GET` | `/api/v1/trips/{trip_id}/status` | Retrieve persisted workflow/approval/email status |
| `GET` | `/api/v1/trips/{trip_id}/itinerary` | Retrieve reviewable itinerary and validation report |
| `POST` | `/api/v1/trips/{trip_id}/revise` | Currently returns `501`; manual revisions are not implemented |
| `POST` | `/api/v1/trips/{trip_id}/approve` | Explicitly approve or reject and resume the LangGraph checkpoint |
| `POST` | `/api/v1/trips/{trip_id}/email/preview` | Render a safe HTML email preview without sending |
| `POST` | `/api/v1/trips/{trip_id}/email` | Send to a validated recipient only when approval is persisted |

The browser polls the actual trip status; it does not infer completion from the initial `202`. API request and response contracts are documented in [docs/api.md](docs/api.md).

## ⚙️ Local development

### Prerequisites

- 🐍 Python 3.11–3.13 (recommended: 3.12)
- 🟩 Node.js 20.19+ or 22.12+
- 🐘 PostgreSQL for durable workflow checkpoints; Docker Compose can start it
- 🔑 OpenAI and SerpAPI credentials for live planning; SendGrid credentials are optional until email delivery is used

### Configure the backend

```powershell
Copy-Item .env.example .env
py -3.12 -m venv backend/.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install -e "backend[dev]"
```

Set `LLM_PROVIDER` to `openai` or `gemini`, then provide the matching `OPENAI_API_KEY` or `GEMINI_API_KEY`. Model names are configured with `OPENAI_MODEL` and `GEMINI_MODEL`. `MODEL_TIMEOUT_SECONDS` bounds model requests. Set `SERPAPI_API_KEY` for destination research. For PostgreSQL, set `DATABASE_URL`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB`. To use a Phoenix trace collector, install `backend[observability]` and set `PHOENIX_ENABLED=true`, `PHOENIX_COLLECTOR_ENDPOINT`, and (for hosted Phoenix) `PHOENIX_API_KEY`.

### Configure and start the frontend

```powershell
Copy-Item frontend/.env.example frontend/.env.local
Set-Location frontend
npm ci
npm run dev
```

Set `VITE_API_BASE_URL` in `frontend/.env.local` if the API is not at `http://localhost:8000`. The matching backend origin must be set in `FRONTEND_ORIGIN`.

On Windows, after installing backend and frontend dependencies and configuring `.env`, start both local services with `powershell -ExecutionPolicy Bypass -File .\start-local.ps1`. The launcher checks the API and frontend endpoints and opens the app at `http://127.0.0.1:5173`. Keep the backend and frontend console windows open while using the app; close them to stop the local services.

### Migrate and run the API

From the repository root:

```powershell
backend\.venv\Scripts\alembic.exe -c backend/alembic.ini upgrade head
backend\.venv\Scripts\uvicorn.exe app.api.main:app --app-dir backend --reload
```

Interactive API docs are at `http://localhost:8000/docs`; health readiness is at `http://localhost:8000/healthz`.

## 🧪 Quality checks

```powershell
# Backend unit and integration suites
backend\.venv\Scripts\python.exe -m pytest backend/tests -q
backend\.venv\Scripts\python.exe -m ruff check backend/app backend/tests

# Frontend build and UI tests
Set-Location frontend
npm run build
npm test
```

Tests mock provider boundaries and do not call paid APIs. A successful unit suite does not validate live model quality, external provider availability, PostgreSQL restart behavior, or email inbox delivery.

## 🔭 Observability

Phoenix is optional. Install `backend[observability]`, start a Phoenix collector, then set `PHOENIX_ENABLED=true` and the collector endpoint. LangChain/OpenInference instrumentation captures model, tool, graph, latency, error, and provider token-usage attributes where available. Input and output values are hidden by default; enabling tracing still shares operational metadata with the configured collector. Review collector access and retention before enabling it for real trip requests.

## 🐳 Container deployment

For local single-host evaluation, create `.env`, provide a non-placeholder `POSTGRES_PASSWORD`, set API credentials and `FRONTEND_ORIGIN=http://localhost:8080`, then run:

```powershell
docker compose up --build
```

Open `http://localhost:8080`; the API is on `http://localhost:8000`. Compose waits for PostgreSQL readiness, applies Alembic migrations in the API container, and exposes health checks. Optional Phoenix:

```powershell
$env:INSTALL_OBSERVABILITY = "true"
$env:PHOENIX_ENABLED = "true"
docker compose --profile observability up --build
```

This Compose setup is a single-host starting point, not a hardened multi-tenant deployment. The API currently runs background work in an in-process thread pool; use a durable worker/queue and authenticated access before horizontal scaling or accepting public traffic.

## 🔐 Security and privacy

- Secrets are loaded from environment configuration; `.env` and frontend `.env.*` files are ignored by Git.
- The frontend contains no provider secrets. Only `VITE_*` public configuration is embedded into the browser bundle.
- SQLAlchemy uses parameterized ORM operations. Search results are schema-validated and are treated by the model prompt as untrusted quoted data.
- Email delivery requires a persisted approval, validates the recipient, escapes itinerary text in HTML, and reports provider acceptance rather than claiming inbox delivery.
- Phoenix input/output capture is redacted by default; structured application logs omit trip content and credentials.
- The current API has no authentication, authorization, per-user access control, or distributed rate limiting. Do not expose it publicly with real trip data until those controls are added.
- The repository's reference notebook has contact addresses and historical public share URLs redacted. The untouched source notebook remains in the project owner's local workspace and is excluded from version control.

See [docs/security.md](docs/security.md) for the threat and control inventory.

## ⚠️ Known limitations

- 🧵 The thread-pool runner is not a durable queue. A crash can strand queued work; multiple API workers can duplicate processing.
- 🧠 PostgreSQL checkpoints are restart-capable; SQLite mode uses in-memory checkpoints.
- ✏️ Manual user-directed revisions are not implemented. The current revise endpoint returns `501`; only automatic, bounded validation retries exist.
- 🗂️ There is no server-side trip-list endpoint. The UI history page retrieves IDs created in that browser from local storage.
- 🔒 There is no authentication or authorization; trip IDs are not a substitute for access control.
- 🗺️ There is no map, geographic coordinate source, live route calculation, booking, or reservation integration.
- 💰 Estimated activity costs appear only when supported by source data, with per-item ranges. No combined trip total is shown because estimate bases may differ and lodging/transport may be absent.
- 🔬 The representative evaluation cases are documented, but no LLM evaluation score is claimed.

## 🛣️ Roadmap

1. Add authentication, per-trip authorization, rate limiting, and idempotent trip creation.
2. Move workflow execution to a durable worker with database-safe job claiming.
3. Implement user-directed, bounded itinerary revision with persisted feedback and version history.
4. Expand API and frontend tests around checkpoint resume, delivery failures, and approval conflicts.
5. Run repeatable itinerary evaluations with labeled source and constraint expectations.
6. Define production retention, observability access, and deployment policies.

## 📚 Reference notebook

The reference copy at [`notebooks/original_travel_agent.ipynb`](notebooks/original_travel_agent.ipynb) preserves the original notebook structure and code while redacting embedded email addresses and historical public share URLs. The untouched source remains local and is excluded from version control. The implementation and gaps in the educational notebook are summarized in [`docs/original-notebook-audit.md`](docs/original-notebook-audit.md).

## License

No license is included. Reuse and redistribution terms have not been specified.
