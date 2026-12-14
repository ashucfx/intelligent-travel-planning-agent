# Planning workflow

The backend compiles a LangGraph `StateGraph` with explicit input validation, research planning, SerpAPI retrieval, source normalization, structured itinerary generation, deterministic validation, bounded revision, and a human approval interrupt.

1. `validate_input` parses `TravelRequest` and serializes it to JSON-compatible state.
2. `plan_research` creates four destination query categories.
3. `destination_research` performs bounded SerpAPI searches; each query has a timeout and normalized provider errors.
4. `normalize_research` validates each URL/snippet and deduplicates source URLs.
5. `generate_itinerary` invokes a LangChain structured-output model and stores JSON-compatible itinerary data.
6. `validate_itinerary` checks exact trip-day coverage/order, pace density, duplicate activities, source membership, sourced estimates, budget currency, and missing research.
7. `revise_itinerary` regenerates while the configured counter remains under the fixed maximum.
8. `approval_checkpoint` marks the preview pending; `human_approval` raises a LangGraph interrupt with the itinerary and validation result.
9. The API resumes the checkpoint with an explicit approval or rejection decision. Email remains a separate, approved-only API action.

Validation errors after retry exhaustion remain visible and block approval. Validation warnings are displayed for review. Checkpoint state contains JSON-compatible dictionaries; graph nodes revalidate those values into Pydantic models at boundaries.

## Current execution model

FastAPI creates the persisted trip row and submits the workflow to a bounded in-process `ThreadPoolExecutor`. PostgreSQL mode uses LangGraph's PostgreSQL checkpointer; SQLite development mode uses an in-memory saver. The thread pool itself is not durable, so a queued job can be stranded on process exit and multiple API workers can process duplicate jobs. Use a durable worker and database-safe job claim before horizontal scaling.
