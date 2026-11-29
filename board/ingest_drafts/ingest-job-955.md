# Ingest draft — job 955 (2026-11-27T17:17:49)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=955 captures=[3593] usage={'prompt_tokens': 524, 'completion_tokens': 411, 'total_tokens': 935, 'model': 'penny'}
GAMMA: gamma verdict not landed within 600s (bus event 2546 dispatched; draft proceeds without it)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3593
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 — filed
- 2026-10-25 — Brian's ruling
- 14:13:07 — EVIDENCE dispatched
OPEN_ITEMS:
- NONE
FLAGS:
- near-duplicate / needs a deeper look

=== CAPTURE #3593: overdue_relevance.missing_sections has the same substring false-positive as the B27-3 investigation bug ===
CONTEXT: Filed by Muse (chat discovery dump to the Intel Bridge, Brian's ruling 2026-10-25) at 2026-11-27 14:15 CST. Follow-up to the B27-3 fix (improvement_log row 91, alpha commit 44177c4): the investigation collector's missing_investigation_sections matched section headers as bare substrings, so probe 187's WHAT prose ('Concrete evidence: ...') fooled it into skipping EVIDENCE. The same shape lives in overdue_relevance.missing_sections (tools/overdue_relevance.py:339): have = (text or '').upper(); return [x for x in want if (x + ':') not in have]. A deep-pass section's prose mentioning MONEY:/AUDIEN
RAW: tools/overdue_relevance.py:339-350 missing_sections; want = MONEY + AUDIENCE? + PLAN + FUTURE; substring check (x + ':') not in have. B27-3 proof: bus events 2485 WHAT done, 2487 TRIED dispatched (EVIDENCE skipped), fixed detector then dispatched EVIDENCE as event 2490 at 14:13:07.

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3593 — 2026-11-27T17:17:49

**overdue_relevance.missing_sections has the same substring false-positive as the B27-3 investigation bug** (capture #3593)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3593): 2026-11-27 — filed -> calendar / record
- [ ] DATE (from #3593): 2026-10-25 — Brian's ruling -> calendar / record
- [ ] DATE (from #3593): 14:13:07 — EVIDENCE dispatched -> calendar / record
