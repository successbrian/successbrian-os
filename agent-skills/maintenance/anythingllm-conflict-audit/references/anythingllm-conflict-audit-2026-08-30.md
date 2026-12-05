# AnythingLLM Conflict Audit — 2026-08-30

## Session Summary
Performed conflict audit on AnythingLLM as per the anythingllm-conflict-audit skill.

## Current Reality Verified (Aug 30, 2026)
- A2A Hub: 19/19 agents active and healthy (all heartbeats < 2min)
- Profiles: 41 exist (verified via ls)
- PostgreSQL: leads_db EXISTS, knowledge_bridge has 1807 entries
- Hardware: R730 is floor (R720 deprecated), mini PC fleet standard
- Vera: ACTIVE (not STALE as falsely reported in distills)

## Conflicts Identified and Queued (6 total)
1. ID 198: 2026-08-30-ecosystem-knowledge-sync.md is a STUB (section headers only)
2. ID 199: ECOSYSTEM_ARCHITECTURE.md claims 55 agents/63+ profiles (actual: 19/41); contains Gamma-era references
3. ID 200: ecosystem-knowledge-2026-08-29.md falsely claims '14 profiles missing fallback_providers' (those profiles don't exist)
4. ID 201: daily-distill-2026-08-29.md reports Vera as STALE (Vera is ACTIVE, last heartbeat 109s ago)
5-6. ID 202: daily-distill-2026-08-11.md & daily-distill-2026-08-27.md both claim '16 agents active' (actual: 19 on A2A)

## Actions Completed
- Queued 6 new conflict questions in altair.question_engine (IDs 198-202)
- Wrote dream to altair-dreams/dream-2026-08-30_07-03-35.md: 'AnythingLLM conflict audit: 6 conflicts found. 6 queued for Brian.'
- Posted summary to A2A hub for Brian review
- Added action item to SBOS (altair.public.action_items) with priority 'this_week'

## Verification Steps
- Confirmed new questions in altair.question_engine (IDs 198-202)
- Dream file exists at the specified path
- SBOS action item inserted (verified via query)
- A2A message sent (logs show transmission)

## References Used During Audit
- A2A hub agents/list endpoint
- PostgreSQL queries for leads_db, knowledge_bridge, altair.question_engine, altair.public.action_items
- ls ~/.hermes/profiles/ for profile count
- grep -rl searches on AnythingLLm directories
- Various README and markdown files in AnythingLLM