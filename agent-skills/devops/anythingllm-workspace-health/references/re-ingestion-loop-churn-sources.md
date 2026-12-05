# Re-Ingestion Loop — Churn Source Catalog

Evolving catalog of the doc families that drive the AnythingLLM re-ingestion loop (no dedup guard in the collector/auto-watcher). Each entry = a distinct churn source observed on K11-Alpha. The DURABLE signal for all of them is the SQLite `raw-%` duplicate-count query — NOT the disk file count (which sits flat in overwrite mode).

## 1. `daily-reflection-*` (first identified Aug 13 2026)

`daily-reflection-oliabo-lead-2026-08-10.md` = 465 copies, `2026-08-05-dealsdesk.md` = 322, `daily-reflection-dealsdesk-2026-08-07.md` = 194. Written to hotdir and re-picked every cycle with no dedup guard.

## 2. DealsDesk `raw-*` (escalation, Aug 19 2026)

Driven by the **collector process itself** (`cd collector && node index.js`), not the auto-watcher:
- `raw-vendor-contact-unknown` = **25,313 copies** (was 1 logical doc)
- `raw-inventory-lot-mixed-lot` = **9,588 copies**
- DealsDesk W7 ballooned 106 → 35,009 docs (~99.7% these two files)

Confirm live: `tail -5 /tmp/anythingllm-collector.log` shows `-- Working Raw Text doc Vendor Contact - Unknown --` repeating.

## 3. `raw-learning-*` namespace (dominant as of Aug 21 2026)

The loop is now in "slow" mode (~1K new files/day vs the old ~8K/day) but the `raw-learning-*` family drives most of the 24h writes:

- `raw-learning-node-zeroperformance<date>-<time>-<seq>` — node-zero CPU/memory telemetry, **2 files every 5 minutes** (~270/day), re-ingested as if it were knowledge. Single largest churn driver now. Telemetry, NOT knowledge.
- `raw-learning-{daily-huddle-with-*, *-dream, training, pipeline_status, lead_scout_cycle, content_task, ...}` — agent self-learning/huddle outputs, duplicated across two ingest timestamps per cycle.

**Read-side rule:** when scanning `find ... -mmin -1440` for genuinely-new docs, pipe the dedup'd list through `grep -vE '^raw-learning-'` first — it buries the ~15 real authored docs (decision logs, directives, briefs) under hundreds of telemetry/self-learning dups.

## 4. The real disk cost is the LanceDB vector store, not the files (Aug 26 2026)

File-count churn is a symptom, not the bill. Measured Aug 26:

| Layer | Size |
|-------|------|
| `storage/documents/custom-documents/` (86,307 raw .json) | 386 MB |
| `storage/lancedb/` (vector embeddings, 14 workspaces) | **176 GB** |
| `storage/vector-cache/` | 517 MB |

Every re-ingested doc gets a fresh UUID and re-embeds into LanceDB with no dedup/compaction → **~450x amplification**. Disk trajectory 585G free (Aug 19) → 388G free (Aug 26) = ~28GB/day, ~2 weeks to a full root volume. Measure with `du -sh /home/successbrian/anything-llm/storage/lancedb`; identify churning workspaces via `ls -lt .../lancedb/` (e.g. `trafficstreemz.lance`, `oliabo-lead-gen.lance`).

## Fix (all sources, needs Brian approval)

Add a dedup guard to the collector/auto-watcher: skip a hotdir file if a matching `docId` already exists in `workspace_documents`. Then purge the duplicate JSONs. Same root cause + same fix for all three sources — they differ only in which doc gets re-ingested and at what scale.

**⚠️ File dedup alone reclaims almost nothing (Aug 26).** The raw files total 386MB; the 176GB is in LanceDB. After the dedup guard stops NEW re-embeds, you must also de-duplicate + rebuild/compact the LanceDB vector store (drop UUID-duplicate vectors, re-embed the workspace) to actually recover disk. Secondary churn source: Meghan CEO's 15-min memory snapshots (~90/day of near-identical "routine heartbeat" content, each re-embedded) — hash-identical-snapshot dedup at write time removes ~90 files/day from the re-embed path.
