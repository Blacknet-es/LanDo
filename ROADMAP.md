# LanDo Roadmap & Status

Snapshot: 2026-12-03 (base commit `dd33cc0`)

## 1. Done (Implemented)
- [x] Auth JWT & multi-tenant isolation (`user_id` scoping across routes/repositories)
- [x] Events & Locations API v1 + transactional `event_outbox` (`SKIP LOCKED`, exponential backoff, n8n publisher)
- [x] LLM per-user settings, encrypted API keys, and LangGraph agent event tools (96 API test functions)
- [x] Expo 58 base home/login UI + `packages/shared` localization (`i18n`)

## 2. In Progress (Current Milestone: API & Webhook Hardening)
- [ ] **Fix uncommitted 404 i18n mapping** in `packages/shared/src/i18n.ts` (avoid mapping resource 404s to "API route missing") and verify all 96 pytest tests pass.
- [ ] **Remove exception leak in `location-trigger`:** return generic HTTP error instead of `str(exc)` and update integration test.
- [ ] **Fix blocking I/O in async routes:** convert `location-trigger`, `external-event`, and Ollama model routes to sync `def` (or full async I/O path) so SQLModel does not block the event loop.
- [ ] **Tenant-scoped inbound webhook deduplication:** prevent duplicate side effects on retries in `external-event` and `location-trigger`.

## 3. Next (Backlog Prioritized)
- [ ] **Mobile / Shared Contract Alignment:** unify `ApiEvent` and `packages/shared/src/types/event.ts` (snake_case), add missing client methods (`create/get/reschedule`, `locations`, `settings`), include `tool_outputs`, and replace silent mock fallback with explicit offline/error state.
- [ ] **PostgreSQL & Migration Verification:** run ordered migrations (`000` -> `001` -> `002`) and outbox concurrency (`SKIP LOCKED`) tests against real PostgreSQL/pgvector in CI.
- [ ] **Durable Memory & Checkpoints:** wire `SqlModelUserMemoryRepository` (`pgvector`) into LangGraph prompt retrieval and evaluate PostgreSQL checkpointer to replace in-memory `MemorySaver`.
- [ ] **Cleanup & CI:** migrate tests off `src.agent` shim to `src.infrastructure.agent` and automate pytest + ESLint + TypeScript typecheck.

## 4. Non-Goals (Out of Scope Now)
- Do NOT rewrite synchronous SQLModel repositories or LangGraph graph execution to `async` unless explicitly scoped in a milestone.
- Do NOT represent `memory_items` / `pgvector` or `MemorySaver` as durable RAG/chat history until Milestone 3 is completed.