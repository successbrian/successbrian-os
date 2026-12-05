# AnythingLLM → recheck_registry sweep (Sep 2026)

## Reality check (re-verified against the live DB)
- Total docs: **720** (NOT 69K — that figure was stale).
- `document_vectors`: 7,382 rows (embedding chunks, not full text).
- `workspace_parsed_files`: **0 rows** (empty).
- `cache_data`: **0 rows** (empty).
- → Full text is NOT in the DB. It lives in source files on disk
  (`metadata->>'url'` → `file:///home/successbrian/anything-llm/collector/hotdir/...`).
- 16 workspaces. Two named "PC Builds & Hardware" (id 53 and 54 — a real duplicate
  workspace). A "test" workspace (slug `successbrian-ecosystem`) holds 218 docs —
  33% of the corpus mislabeled as "test".

## Dedup approach
Key = source URL, fallback to filename:
`COALESCE(NULLIF(metadata::jsonb->>'url',''), filename)`

Result: 720 → **568 unique** (152 exact re-ingests collapsed).

## Sweep SQL (two DBs — no cross-DB join without FDW)
Step 1 — extract deduped rows from `anythingllm` DB to a temp CSV:
```sql
COPY (
  SELECT DISTINCT ON (COALESCE(NULLIF(metadata::jsonb->>'url',''), filename))
    regexp_replace(COALESCE(NULLIF(metadata::jsonb->>'url',''), filename), '.*[/:]', '') AS subject,
    w.name || ' :: ' || COALESCE(NULLIF(metadata::jsonb->>'url',''), d.docpath) AS source,
    w.name AS category,
    14, '14d', now(), 'bootstrapped from anythingllm sweep'
  FROM workspace_documents d
  JOIN workspaces w ON d."workspaceId" = w.id
  ORDER BY COALESCE(NULLIF(metadata::jsonb->>'url',''), filename), d.id
) TO '/tmp/recheck_sweep.csv' WITH CSV HEADER;
```
Step 2 — load into `ecosystem_central`:
```sql
COPY altair.recheck_registry
  (subject, source, category, cadence_days, cadence_label, last_verified_at, note)
FROM '/tmp/recheck_sweep.csv' WITH CSV HEADER;
```

## Post-sweep breakdown (568 rows)
K11-Alpha Workspace 218 · test(=successbrian-ecosystem) 218 · gamma-intel 43 ·
SuccessBrian Skills 34 · Infrastructure & Nodes 15 · Ecosystem Policies & SOP 12 ·
Deal Desk 10 · Developer Hub 10 · SuccessBrianOS 3 · A2A Hub 3 · Oliabo Campaign 2.

Top two = 436/568 (77%). Not caught: NEAR-duplicates (same content, different
name) — that needs the content-level pass (DeepSeek broad → Chuck pairwise).

## Next steps (not yet built)
1. Daily scan cron → flip due rows to `pending_recheck`.
2. Re-ask flow → turn a due row into a clean one-at-a-time question for Brian.
3. Content-level drill → extract individual rules inside each doc (the
   "14B vs 13B" level), not just doc-level freshness.
