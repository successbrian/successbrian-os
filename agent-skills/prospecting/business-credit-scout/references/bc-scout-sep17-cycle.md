# Business Credit Scout — Sep 17, 2026 Cycle

## Source Status
- Reddit: DEAD (IP-level 403)
- Twitter: DEAD (401, no bearer token)
- HN Algolia comment phrase search: SATURATED (0 new from common phrases)
- HN Firebase about-field: 0/40 usable (~0% yield)
- HN Show HN → GitHub commits: PRIMARY SOURCE (28% hit rate)

## Pipeline Metrics
- HN Show HN authors checked: 150 (unique, from 10 HN Algolia queries)
- Valid prospects found: 37 (24.7% hit rate)
- Duplicates: 29 (78% of hits)
- Fresh leads inserted: 8
- Pipeline duration: ~18 min (150 checks x 7s GitHub sleep)
- Enrichment pipeline picked up 6/8 within minutes

## HN Algolia Query Filter
- Used: created_at_i>1758480000 (Sep 2025, TOO BROAD year-long window)
- Lesson: Use last 7-14 days only for HN Show HN queries to avoid saturated authors
- A tighter filter would have found fresher prospects with fewer checks

## Fresh Leads Inserted
| Name | Email | Person ID | Email ID | Status |
|------|-------|-----------|----------|--------|
| Daniel Jarrott | daniel.jarrott0@gmail.com | 290664400 | 16001769 | enriched |
| Milo Schwartz | mschwartz10612@gmail.com | 290664487 | 16001793 | enriched |
| Lukas Schmyrczyk | schmyrczyk@gmail.com | 290664580 | 16001809 | enriched |
| Verdi Kapuku | st0mxhack@gmail.com | 290664813 | 16001864 | enriched |
| Saken Tukenov | saken@tukenov.kz | 290664827 | 16001865 | enriched |
| Avneesh Muralitharan | avneesh.muralitharan@gmail.com | 290664896 | 16001867 | enriched |
| Davit Baghdasaryan | davit.baghdasaryan@gmail.com | 290664909 | 16001868 | new |
| Chamin Nalinda | chmk90@gmail.com | 290664910 | 16001869 | new |

## Pitfalls Observed
- Git config name artifacts: Daniel Jarrott0 (trailing digit), So Taikhoomcb (handle-based name mangling) — required manual review before insert
- Non-business emails: aegrumet@alum.mit.edu (.edu), vasilyt@chromium.org (.org) — filtered post-check
- Concurrent pipeline execution: sibling subagent modified /tmp/bc_scout_pipeline.py during run — verify script integrity before relying on output
- HN Show HN founder pool: 93%+ saturated for business credit (12/13 valid leads already in DB per Sep 17 notes)