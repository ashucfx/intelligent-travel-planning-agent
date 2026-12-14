# Backend architecture

## Modules

- `src/models`: Pydantic request, research, cost, itinerary, and validation contracts.
- `src/tools`: SerpAPI adapter and result normalization with timeout and error boundaries.
- `src/agents`: structured LangChain itinerary generation.
- `src/graph`: typed LangGraph state, nodes, bounded routing, and human approval interrupt.
- `src/services`: research composition, deterministic itinerary validation, and approval-gated SendGrid delivery.
- `src/api`: FastAPI routes and response schemas.
- `src/database`: SQLAlchemy persistence for trip state and itinerary versions.
- `migrations`: Alembic schema migration.

## Workflow status

`queued -> running -> awaiting_approval -> approved|rejected`; failures are recorded as `failed`. An itinerary can be previewed while approval is pending. The graph pauses at `interrupt()` after persisting its checkpoint. Approval resumes the same `thread_id`; email delivery remains a separate request and requires persisted approval.

## Operational limitation

The API currently uses an in-process `ThreadPoolExecutor`. The database and PostgreSQL graph checkpointer preserve trip and graph state, but they do not make the thread-pool queue durable. A process crash before a job starts can strand a row in `queued`; multi-process deployments can duplicate work. Use a persistent worker/queue or implement safe database job claiming before scaling beyond one process.
