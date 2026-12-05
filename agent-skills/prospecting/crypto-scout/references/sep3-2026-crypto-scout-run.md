# Sep 3, 2026 Crypto Scout Run — 10 Clean Leads, 76% Collision Rate

## Summary
- **Date**: 2026-09-03 (cron job)
- **Script**: `crypto_scout_targeted_cycle.py`
- **Repos cloned**: 59/60 (galacticcouncil 404)
- **Valid candidates**: 2,465
- **Existing emails loaded**: 2,549,535
- **After email dedup**: 692 (1,773 dupes)
- **After intra-dedup**: 463
- **Name collisions**: 351 (76% collision rate)
- **Final candidates**: 109
- **Leads inserted**: 10/10 verified
- **DB total (crypto-scout)**: 2,251

## New Prospects (IDs 288564020–288564029)
| # | Name | Email | Origin Repo (likely) |
|---|------|-------|---------------------|
| 1 | Thomas Holenstein | thomas.holenstein@gmail.com | — |
| 2 | Lake Denman | lake@lakedenman.com | — |
| 3 | Robert Backhaus | robbak@robbak.com | — |
| 4 | Julian Langschaedel | meta.rb@gmail.com | — |
| 5 | Dmitry Smirnov | onlyjob@member.fsf.org | — |
| 6 | Olivier Langlois | olivier@olivierlanglois.net | — |
| 7 | Roman Mindalev | r000n@r000n.net | — |
| 8 | Han Lin Yap | codler@gmail.com | — |
| 9 | Nils Schneider | nils.schneider@gmail.com | — |
| 10 | Vaclav Vobornik | git@vobornik.eu | — |

## Key Observations
1. **Saturation confirmed**: 76% name collision rate (351/463) — highest on record. The legacy 60-repo clone pool is decisively saturated.
2. **Zero cascade-deletes**: 4th consecutive clean cycle with no junk rows requiring post-insert cleanup. All quality filters (org-keyword surname block, corporate domain block, pseudonym filters) working.
3. **Clone phase**: 431.4s for 59 repos — within normal range.
4. **Step 2 email load**: 2.55M existing emails — still below the ~10M ceiling where the full-dump query would time out, but approaching the point where the targeted IN-list optimization (documented in pitfalls) should be implemented.

## Action Items for Next Cycle
- **Priority 1**: Fresh-repo mining via GitHub Search API (`topic:bitcoin created:>2026-07-01`, `bitcoin language:rust pushed:>2026-08-10`, etc.) + direct clone, with SCAM_WORDS blocklist applied before cloning.
- **Priority 2**: Implement targeted IN-list email dedup optimization to replace full-dump query before DB crosses ~10M emails.
- **Priority 3**: Expand repo pool with Rust Bitcoin ecosystem (already added) and Cosmos app chains (already added) — continue mining unmined pools.

## Verification
All 10 inserts verified via independent JOIN query:
```sql
SELECT p.id, p.first_name, p.last_name, e.email 
FROM people.people p 
JOIN people.emails e ON p.id=e.person_id 
WHERE p.id IN (288564020,288564021,288564022,288564023,288564024,288564025,288564026,288564027,288564028,288564029);
```
All 10 returned matching records.