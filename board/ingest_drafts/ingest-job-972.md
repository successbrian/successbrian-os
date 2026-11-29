# Ingest draft — job 972 (2026-11-27T20:33:00)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=972 captures=[3639] usage={'prompt_tokens': 528, 'completion_tokens': 251, 'total_tokens': 779, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3639
FACTS:
- Schema: person_id(uuid), organization_id(uuid), first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes(text), created_at(tz), occupation(text)
- No address column
- No enrichment_state column
- 100% email complete (0 null)
- 100% occupation complete (0 null)
- 77.8% phone missing (28/36 null)
- 22.2% phone complete (8/36)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27T20:27:06-06:00 — filed by altair via atlas_manage
OPEN_ITEMS:
- No enrichment sub-tables
- people_preferred_queue exists but is auto-buy config (depth 0)
- successbrian_os.email_people_candidates has 778 records
- V4Pro exhausted at -/usr/bin/bash.01
- Ollama running but zero models loaded
- No enrichment scripts for phone lookup available
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3639 — 2026-11-27T20:33:00

**Enrichment-People Schema Audit 2026-11-27** (capture #3639)
- Schema: person_id(uuid), organization_id(uuid), first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes(text), created_at(tz), occupation(text)
- No address column
- No enrichment_state column
- 100% email complete (0 null)
- 100% occupation complete (0 null)
- 77.8% phone missing (28/36 null)
- 22.2% phone complete (8/36)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3639): 2026-11-27T20:27:06-06:00 — filed by altair via atlas_manage -> calendar / record
- [ ] OPEN (from #3639): No enrichment sub-tables -> follow-up
- [ ] OPEN (from #3639): people_preferred_queue exists but is auto-buy config (depth 0) -> follow-up
- [ ] OPEN (from #3639): successbrian_os.email_people_candidates has 778 records -> follow-up
- [ ] OPEN (from #3639): V4Pro exhausted at -/usr/bin/bash.01 -> follow-up
- [ ] OPEN (from #3639): Ollama running but zero models loaded -> follow-up
- [ ] OPEN (from #3639): No enrichment scripts for phone lookup available -> follow-up
