# Librarian Onboarding Reference

Created July 22, 2026 as part of the fleet expansion night. Full context in session transcript.

## Why Librarian Exists

Brian identified that AnythingLLM was not actively improving — the DB was 495KB, documents were stale from May/June, and the ecosystem-knowledge-sync.md was an empty template. He wanted a dedicated knowledge curator that:

1. Runs autonomously every 30 min
2. Feeds AnythingLLM with real fleet output
3. Keeps knowledge clean (7-day retention, dedup, consolidation)

## Connection to AnythingLLM

AnythingLLM runs on Alpha at `http://localhost:3001` (health check confirmed 200 OK).
The hotdir at `collector/hotdir/workspace-files/` auto-ingests markdown files — no API call needed.
The weekly restart timer fires every Sunday 3am CDT (`anythingllm-weekly-restart.timer`).

## Connection to Logbeagle

Logbeagle was deployed first (v0.2.1) with full Lyra/Mavity partnership.
Librarian is watched by Logbeagle the same way — Logbeagle monitors `successbrian_os.logs WHERE source_agent = 'librarian'` for errors, silence, and throughput drops.

## Known Startup Bug (v0.1.0)

The `run_cycle()` function crashed on first launch because `agent_dreams` query returned `RealDictRow` objects that `.get()` wasn't resolving — fixed by switching to defensive `.get()` calls in `write_knowledge_sync_file()`. If Librarian starts failing on a KeyError, this is the pattern.

## Migration Priority

Currently Librarian reads outbox messages but does NOT:
- Write to AnythingLLM API directly (uses hotdir auto-ingestion — simpler)
- Query anythingllm.db for existing document inventory
- Consolidate duplicate knowledge entries across days
- Tag messages by topic for workspace routing

These are Phase 2 improvements.
