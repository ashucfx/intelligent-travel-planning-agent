# Database and checkpoint design

## PostgreSQL tables

- `trips`: trip ID, lifecycle status, structured request JSON, latest research JSON, latest itinerary JSON, validation JSON, approval status, email status, safe error summary, and timestamps.
- `itinerary_versions`: one row for each changed persisted itinerary, linked to its trip with the associated validation report.

The initial schema is in `backend/alembic/versions/0001_initial.py`. SQLAlchemy repositories use bound ORM values rather than interpolating request content into SQL.

LangGraph PostgreSQL checkpoint tables are maintained by `PostgresSaver.setup()` and remain separate from application tables. Checkpoint thread ID equals trip ID. PostgreSQL mode supports resuming approval after an API restart.

## Local mode and data handling

SQLite is available for local development. Graph checkpoints use `MemorySaver` in that mode and are lost when the process exits. The application stores trip origins/destinations, dates, traveller count, preferences/constraints, sourced results, and itinerary history. It does not request passport numbers, payment credentials, or identity documents. There is no account table or retention job; define access and deletion policies before collecting personal travel data.
