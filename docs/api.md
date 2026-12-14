# REST API

Base path: `/api/v1`. FastAPI OpenAPI is available at `/docs`.

| Method | Path | Success | Behavior |
|---|---|---:|---|
| `GET` | `/healthz` | `200` | API and database readiness |
| `POST` | `/api/v1/trips` | `202` | Validate and store request, schedule in-process workflow, return trip ID |
| `GET` | `/api/v1/trips/{trip_id}` | `200` | Request, status, research, itinerary, validation, approval, and email status |
| `GET` | `/api/v1/trips/{trip_id}/status` | `200` | Actual persisted workflow status |
| `GET` | `/api/v1/trips/{trip_id}/itinerary` | `200` | Reviewable itinerary and validation report |
| `POST` | `/api/v1/trips/{trip_id}/revise` | `501` | Manual revision is not implemented yet |
| `POST` | `/api/v1/trips/{trip_id}/approve` | `200` | JSON `{ "approved": true|false }`; resumes the graph interrupt |
| `POST` | `/api/v1/trips/{trip_id}/email/preview` | `200` | Render escaped HTML preview without sending |
| `POST` | `/api/v1/trips/{trip_id}/email` | `200` | Validate recipient and send only when persisted approval is approved |

Workflow states include `queued`, `running`, `awaiting_approval`, `approved`, `rejected`, and `failed`. Email begins at `not_requested`, changes to `accepted` after SendGrid returns 2xx, or `failed` after a provider error. `accepted` does not prove inbox delivery.

Validation failures return `422`; unknown trip IDs return `404`; invalid state transitions return `409`; missing provider configuration returns a safe `503`. Unexpected exception details are not returned to clients.

## Access control

The API has no authentication, authorization, per-user ownership checks, or distributed rate limits. CORS is restricted to one configured frontend origin but is not an access-control mechanism. Do not expose it publicly with real trip data until identity and ownership checks exist.
