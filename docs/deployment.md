# Deployment guide

This repository includes a Docker Compose setup for a single host and a practical managed-platform layout. Neither changes the current application security model: the API has no authentication or per-trip authorization, and workflow jobs run in the API process. Do not expose it publicly for real users or personal trip data until those limitations are addressed. Use synthetic data for a portfolio demo and restrict access at the platform or network layer.

## Credentials and environment variables

| Variable | Where it belongs | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | Backend secret store | Server-side itinerary generation through LangChain |
| `SERPAPI_API_KEY` | Backend secret store | Server-side Google Search research through SerpAPI |
| `DATABASE_URL` | Backend secret store | PostgreSQL connection; use `postgresql+psycopg://...` |
| `FRONTEND_ORIGIN` | Backend configuration | Exact HTTPS origin of the deployed frontend, without a trailing slash |
| `SENDGRID_API_KEY` | Backend secret store, optional | Email delivery after explicit approval |
| `SENDGRID_FROM_EMAIL` | Backend configuration, optional | Verified sender address for SendGrid |
| `VITE_API_BASE_URL` | Frontend build environment | Public base URL of the API; this is not a secret |

Create a SerpAPI account and copy the API key from its dashboard. Create a dedicated OpenAI project/service-account credential for the deployed backend. Keep both keys in the hosting platform's backend environment settings. Never use `VITE_` prefixes for provider keys: Vite embeds `VITE_*` values in browser assets. SerpAPI and OpenAI credentials must never be sent to the frontend.

## Run the full stack with Docker Compose

On a trusted development machine or private host:

1. Copy `.env.example` to `.env` and set a strong, unique `POSTGRES_PASSWORD`.
2. Add `OPENAI_API_KEY` and `SERPAPI_API_KEY`. Add SendGrid variables only when email delivery is configured.
3. Set `FRONTEND_ORIGIN=http://localhost:8080` for the default Compose ports.
4. Run `docker compose up --build -d`.
5. Verify `http://localhost:8000/healthz` and `http://localhost:8080`, then inspect `docker compose ps` and `docker compose logs backend`.

The Compose backend uses PostgreSQL for both application records and LangGraph checkpoints, and runs Alembic migrations before starting the API. The database volume is persistent. Back it up before upgrades or removing the stack. For a private VPS, allow inbound HTTPS through a reverse proxy and keep PostgreSQL inaccessible from the public network. Do not publish ports 5432 or the unauthenticated API to the internet.

## Example managed deployment layout

The application can be split into a managed PostgreSQL database, a Docker-based backend web service, and a static frontend service. Render is one example; equivalent services can be configured on other providers.

### 1. Create PostgreSQL

Create a managed PostgreSQL database and keep it in the same region as the backend. Copy its **internal** connection URL. Convert the URL scheme to `postgresql+psycopg://` for this project if the provider supplies `postgres://` or `postgresql://`; preserve the remaining connection string and URL encoding.

### 2. Deploy the backend

Connect the GitHub repository as a Docker web service. Keep the repository root as the build context and set the Dockerfile path to `backend/Dockerfile`. Configure a health check for `/healthz`. The image applies migrations at startup and listens on the platform's `PORT` variable (falling back to 8000 locally).

Set backend environment variables in the provider dashboard:

```text
DATABASE_URL=postgresql+psycopg://<database-credentials-and-host>
OPENAI_API_KEY=<server-side project credential>
OPENAI_MODEL=gpt-4o-mini
SERPAPI_API_KEY=<SerpAPI dashboard key>
FRONTEND_ORIGIN=https://<your-frontend-host>
```

Optionally set `SENDGRID_API_KEY` and `SENDGRID_FROM_EMAIL` after verifying the sending domain/address with SendGrid. Add observability settings only if a secured Phoenix collector is configured.

### 3. Deploy the frontend

Create a static site from the same repository with root directory `frontend`, build command `npm ci && npm run build`, and publish directory `dist`. Set the build-time variable `VITE_API_BASE_URL` to the backend's HTTPS origin. Add a rewrite from `/*` to `/index.html` so React Router routes load directly. Once the static site URL is assigned, set that exact origin in the backend's `FRONTEND_ORIGIN` and redeploy the backend.

The frontend build variable contains only the public API URL. Do not add `OPENAI_API_KEY`, `SERPAPI_API_KEY`, `SENDGRID_API_KEY`, or database credentials to frontend settings.

### 4. Verify and operate

Check the backend `/healthz`, frontend home page, and browser network requests. Try a synthetic trip after confirming the provider keys are present in the backend. A healthy API response confirms database readiness; it does not prove that SerpAPI, OpenAI, or SendGrid credentials are valid. Check provider logs and the trip's actual workflow status before treating a planning request or email as successful.

Use separate credentials for development and deployment. Restrict access to the demo, monitor provider usage, define database backups and retention, and rotate a key immediately if it is accidentally exposed. The existing API is not ready for an open public launch until authentication, per-trip authorization, request limits, durable background processing, and privacy controls are implemented.
