# LanDo agent guide

- Read [ROADMAP.md](./ROADMAP.md) before starting development. Use it as the current audit and prioritized work queue; update it when a roadmap item is completed or the verified project state changes. Follow the user's task if it explicitly changes scope or priority.
- This is a monorepo: `apps/api` is Python 3.11+ (FastAPI, SQLModel, LangGraph); `apps/mobile` is React Native/Expo with TypeScript; `packages/shared` contains shared TypeScript API types/client. PostgreSQL with pgvector, n8n, and the API/outbox worker are orchestrated by Docker Compose.
- Preserve the API's layered boundaries: `domain` has no framework/infrastructure imports; `application` uses domain contracts; `infrastructure` implements persistence/integrations; `routers` handle HTTP and dependency injection.
- API request/settings schemas use Pydantic v2 (`BaseModel`, `Field`, validators, `model_config`). Keep inputs and outputs typed; add validation at the boundary and enforce business invariants in the domain.
- Use `async`/`await` only for genuinely asynchronous I/O. Current SQLModel `Session`, repositories, agent calls, and several FastAPI handlers are synchronous; don't mark blocking work async without changing its I/O path.
- Scope every data access by authenticated `user_id`. Translate expected domain errors into appropriate HTTP errors, log unexpected failures without leaking internals, and never silently swallow failures.
- Keep event/outbox writes together in the database transaction. Delivery is retried and at-least-once; preserve stable event IDs and make webhook consumers idempotent. Incoming webhooks use `X-LanDo-Webhook-Secret` and a tenant `user_id`; don't assume they are deduplicated.
- `memory_items` plus pgvector support per-user cosine search, but the memory repository is not currently wired into chat. LangGraph chat checkpoints use process-local `MemorySaver`; don't describe either as durable RAG/chat history.
- Apply SQL migrations in `apps/db/migrations` explicitly; the API does not migrate/create tables at startup. Never commit `.env`, keys, or credentials.

## Checks and local run

```sh
cd apps/api && uv run pytest
cd apps/api && uv run pytest tests/unit
docker compose up --build -d
docker compose logs -f api outbox-worker
docker compose down
```

For a fresh Docker database, apply the ordered migrations documented in `README.md` before exercising the API. The Compose E2E smoke check is `docker compose exec -T api uv run python scripts/e2e_stack.py` and additionally requires the configured Ollama service/model.

Consult [ROADMAP.md](./ROADMAP.md) before proposing new features or architectural changes.
