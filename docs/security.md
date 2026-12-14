# Security review

## Implemented controls

- API keys load from environment as `SecretStr` settings and are not persisted in database records.
- The frontend bundle contains public `VITE_*` configuration only; provider credentials remain backend-side.
- Pydantic validates unexpected fields, date order, nonnegative budgets, currency format, and traveller counts.
- SQLAlchemy ORM uses bound values. CORS allows one configured frontend origin; CORS is not authentication.
- SerpAPI has explicit timeouts, HTTP/rate-limit handling, bounded result counts, URL validation, and safe error summaries.
- The generation prompt treats search snippets as untrusted quoted data and rejects instructions embedded in retrieved content.
- Logs omit prompts and trip details. Optional Phoenix traces hide input/output values by default.
- SendGrid delivery requires persisted approval, validates recipient, escapes HTML text, and reports provider acceptance rather than inbox delivery.
- `.env`, frontend environment files, DB files, caches, and build output are Git-ignored.

## Findings and residual risks

| Finding | Severity | Status |
|---|---|---|
| No authentication, authorization, or per-trip owner checks | High for public deployment | Open; UUIDs are not access control |
| No distributed rate limit or abuse protection | High for public deployment | Open; local in-process throttling would not cover multiple workers |
| Thread-pool scheduling is not durable or multi-worker safe | High for reliability | Documented; durable worker/job claims remain future work |
| Trip data and accessibility constraints may be personal information | Medium | Stored in DB; define access, retention, and deletion before production |
| Original notebook contains sample email addresses and a historical Gradio share URL | Review before public mirror | Preserved untouched as requested; notebook review found blank API-key assignments and no nonempty API key values |
| Dependency vulnerability scan | Partial | `npm install` reported 0 vulnerabilities for installed frontend tree; Python vulnerability audit was not run |
| Duplicate SendGrid requests after uncertain timeouts | Medium | Open; no idempotency key is implemented |

Never enable external tracing without reviewing collector access and retention. Redacted inputs/outputs still leave operational metadata in traces. No public production deployment has been verified.
