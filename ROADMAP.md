# LanDo Roadmap & Status

Snapshot: 2026-12-03 (base commit `ef79846`)

## 1. Done (Implemented)
- [x] Auth JWT & multi-tenant isolation (`user_id` scoping across routes/repositories)
- [x] Events & Locations API v1 + transactional `event_outbox` (`SKIP LOCKED`, exponential backoff, n8n publisher)
- [x] LLM per-user settings, encrypted API keys, and LangGraph agent event tools (108 API tests passing)
- [x] Expo 58 base home/login UI + `packages/shared` localization (`i18n`)
- [x] **Hito 1 — API & Webhook Hardening:** distinguish route/resource/generic 404s; return safe errors from `location-trigger`; keep SQLModel work out of async route execution; and deduplicate `external-event` by `(user_id, idempotency_key)` with payload conflict detection and migration `003`.
- [x] `location-trigger` does not need idempotency storage: its current use case validates ownership and has no persistent side effects.

## 2. In Progress
- No active tasks. Hito 1 is complete; the API suite, Ruff, shared typecheck, and mobile lint pass.

## 3. Next (Backlog Prioritized)
- [ ] **Mobile / Shared Contract Alignment:** unify `ApiEvent` and `packages/shared/src/types/event.ts` (snake_case), add missing client methods (`create/get/reschedule`, `locations`, `settings`), include `tool_outputs`, and replace silent mock fallback with explicit offline/error state.
- [ ] **PostgreSQL & Migration Verification:** run ordered migrations (`000` -> `001` -> `002` -> `003`) and outbox/webhook concurrency tests against real PostgreSQL/pgvector in CI.
- [ ] **Durable Memory & Checkpoints:** wire `SqlModelUserMemoryRepository` (`pgvector`) into LangGraph prompt retrieval and evaluate PostgreSQL checkpointer to replace in-memory `MemorySaver`.
- [ ] **Cleanup & CI:** migrate tests off `src.agent` shim to `src.infrastructure.agent` and automate pytest + ESLint + TypeScript typecheck.

## 4. Non-Goals (Out of Scope Now)
- Do NOT rewrite synchronous SQLModel repositories or LangGraph graph execution to `async` unless explicitly scoped in a milestone.
- Do NOT represent `memory_items` / `pgvector` or `MemorySaver` as durable RAG/chat history until Milestone 3 is completed.