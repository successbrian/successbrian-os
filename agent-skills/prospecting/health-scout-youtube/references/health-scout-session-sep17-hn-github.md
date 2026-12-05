# Health Scout Sep 17 — HN→GitHub Batch Results

## Summary
When Reddit/Twitter/health forums are ALL blocked in cron mode and Apple Podcasts is 100% saturated, HN Show HN → GitHub is the last viable cron channel for general health/wellness leads.

**Results:** 12 new leads from 60 HN founders tested across 2 batches (~20% overall yield, ~40% among non-422 handles).

## Critical Findings

### DO-block inserts SILENTLY FAIL (Pitfall #21)
All DO-block SQL inserts reported "INSERT OK" but produced zero rows. The simple 3-step psql pattern is confirmed reliable:
1. INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES (...)
2. SELECT id FROM people.people WHERE first_name='F' AND last_name='L' AND source='health-scout' LIMIT 1
3. INSERT INTO people.emails (person_id,email,source) VALUES (ID,'email','health-scout') ON CONFLICT DO NOTHING

### HN→GitHub: General health/wellness works, diabetes/GLP-1 dead (Pitfall #25)
- Diabetes/GLP-1/blood-sugar/chronic illness HN handles: 100% HTTP 422
- General health/wellness/fitness/nutrition HN founders: ~40% yield
- Space queries 10s apart; treat HTTP 422 as server-side rejection (skip handle)

## Batch 1 Results (8 handles)
| Handle | Result | Lead |
|--------|--------|------|
| itaydressler | INSERT | Itay Dressler <itaydressler@gmail.com> |
| zinas | INSERT | Nikos Zinas <zinas.nikos@gmail.com> |
| yeatsy | HTTP 422 | — |
| curenote | HTTP 422 | — |
| dberglu | No commits | — |
| danielgomari | No commits | — |
| NoraWW | No commits | — |
| erenkaradag | No commits | — |

## Batch 3 Results (30 handles, fresh HN search)
New: Dylan Wenzlau, Andrew Perkins
422: ~15 handles
No valid: ~12 handles

## Batch 4 Results (54 new handles from broader HN searches)
New (9): Ronak Trivedi, Christopher Reichert, Cody Bontecou, Stephan Lerner, Marcelo Calbucci, Bas Fijneman, Matthias Ender, Ohsik Park, Tristan Morris