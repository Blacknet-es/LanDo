# Copilot instructions for LanDo

Before planning or implementing repository changes, read the root [ROADMAP.md](../ROADMAP.md) and account for its audit findings and priorities. Update it when work changes the verified project state or completes a listed item; the user's explicit request takes precedence over roadmap ordering.

## Stack and layout

- Monorepo: `apps/mobile` is React Native 0.88 / Expo 58 with TypeScript and Expo Router; `packages/shared` contains shared API types, client, and localization; `apps/api` is Python 3.11+, FastAPI, Pydantic v2, SQLModel/SQLAlchemy, LangGraph/LangChain, and provider integrations (Ollama, Google, Anthropic, OpenAI).
- Runtime services in `docker-compose.yml`: API, a separate outbox worker, PostgreSQL 13 with pgvector, and n8n. PostgreSQL migrations live in `apps/db/migrations`; startup deliberately does not create or migrate tables.
- Backend follows a layered/hexagonal structure: `domain` (entities, value objects, protocols) → `application` (use cases and DTOs) ← `infrastructure` (SQLModel repositories, LLM, event/webhook adapters); `routers` expose HTTP and wire use cases via `presentation/http/dependencies.py`. Keep inner layers independent of FastAPI, LangChain, and persistence.

## Request, event, and data flows

- Mobile calls the versioned `/api/v1` FastAPI API using shared TypeScript types/client. User routes authenticate with a bearer JWT and scope settings, events, locations, and agent tools to the current user's UUID.
- Chat request → router/use case → LangGraph agent → tools for events/locations → SQLModel/PostgreSQL. Provider/model and encrypted API keys come from per-user settings. LangGraph's `MemorySaver` is process-local; it is not durable chat history.
- Event create/reschedule persists domain data and records supported domain events in `event_outbox`. The independent worker claims pending rows with `SKIP LOCKED`, POSTs to `N8N_WEBHOOK_URL` with the shared secret and an `Idempotency-Key`, then marks success or retries with capped exponential backoff. Delivery is at-least-once; downstream n8n workflows must deduplicate stable event IDs. A failed n8n delivery must not undo the committed API operation.
- Inbound `/api/v1/webhooks/location-trigger` and `/external-event` require `X-LanDo-Webhook-Secret` (legacy `X-Webhook-Secret` is accepted) and a `user_id`; verify resource ownership/tenant scope. Do not assume inbound webhook calls are automatically idempotent.
- `memory_items` stores per-user text and pgvector embeddings; `SqlModelUserMemoryRepository` supports cosine similarity search. This storage is not currently connected to the LangGraph chat flow, so do not claim a complete RAG pipeline exists. Persistent relational/vector data uses PostgreSQL; schema changes require ordered SQL migrations.

## Implementation conventions

- At HTTP/config boundaries use Pydantic v2 `BaseModel`, `Field` constraints, `field_validator`/`model_validator`, and typed response models. Use `model_config` and v2 APIs (`model_validate`, `model_dump`) rather than legacy v1 APIs. Keep TypeScript shared request/response types aligned with API contracts.
- Type public functions, use cases, repository protocols, and data structures. Keep business validation/invariants in domain/application; validate syntax, shape, and ranges at the request boundary.
- Follow existing sync behavior unless deliberately converting the full path: SQLModel `Session`, current repositories, LangGraph invocation and several route handlers are synchronous; outbound n8n uses synchronous `httpx.post`. Use `async`/`await` only when the operation is genuinely asynchronous, and never block an `async def` route with synchronous I/O.
- Map known domain/not-found/validation failures to appropriate HTTP status codes. For unexpected failures, log contextual details server-side and return a safe generic error; don't suppress exceptions, leak secrets, or return success-shaped fallbacks.
- Preserve tenant filters in every repository query. Use transactional persistence for event and outbox records. The outbox's unique `event_id`, retry behavior, and outbound idempotency header are part of the delivery contract; preserve them when changing event publication.
- Keep credentials in environment variables; never commit `.env` or secrets. Production requires strong `SECRET_KEY` and `LLM_SECRETS_ENCRYPTION_KEY`.

## Verification commands

Run backend tests from the API workspace (pytest config and tests are under `apps/api`):

```sh
cd apps/api && uv run pytest
cd apps/api && uv run pytest tests/unit
```

Build/start the Docker stack and inspect service logs:

```sh
docker compose up --build -d
docker compose ps
docker compose logs -f api outbox-worker
docker compose down
```

For a fresh database, start `db` and apply the ordered migration commands in `README.md` before testing. The stack smoke test is `docker compose exec -T api uv run python scripts/e2e_stack.py`; it also depends on reachable Ollama with a usable model and n8n. Do not claim this E2E check passed merely because containers started.

## Repository checks

- API: run pytest for backend changes; focused tests live in `apps/api/tests/unit` and `apps/api/tests/integration`. Ruff is configured in `apps/api/pyproject.toml`.
- Mobile: `npm run mobile -- --web` starts Expo web; `npm --workspace=apps/mobile run lint` runs ESLint.
- Root scripts include `npm run api:dev`, `npm run docker:up`, and `npm run docker:down`. There is no root `npm test` script.

Consult [ROADMAP.md](../ROADMAP.md) before proposing new features or architectural changes.
