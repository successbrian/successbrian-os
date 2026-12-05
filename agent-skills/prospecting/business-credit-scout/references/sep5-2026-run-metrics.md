# Business Credit Scout — Sep 5 2026 Run Metrics

## Session Summary
**Total new prospects: 18** (3 HN + 15 fresh GitHub bank)

## HN Comment Search (credit_scout_hn.py)
- **Prospects:** 3
- **Phrases tested:** 6 (all Sep 2026 working list)
- **Comments scanned:** 42 total across all phrases
- **Duplicates skipped:** 5 (already in DB)
- **Yield trend:** Continued saturation — Aug 29: 7→4/run, Sep 3: 2, Sep 4: 3, Sep 5: 3

| Phrase | Comments | Prospects |
|--------|----------|-----------|
| "email me at" | 22 | 1 |
| "reach me at" | 3 | 0 |
| "contact me at" | 3 | 0 |
| "my email is" "gmail" | 3 | 0 |
| "drop me an email" | 1 | 0 |
| "shoot me an email" | 9 | 1 |

## Fresh GitHub Bank (credit_scout_fresh_bank_aug29.py)
- **Repos cloned:** 14/14 (all fresh, unmined verticals)
- **Unique valid emails harvested:** 370
- **Founder-grade candidates (grade≥2):** 83
- **Inserted (MAX_INSERT=15):** 15
- **Skipped (exists/err):** 59

**Verticals covered:** Invoicing (4), CRM (2), ERP/business-mgmt (5), WMS/inventory (3), Property-mgmt (1)

## Followup Harvest (credit_scout_followup_harvest.py)
- **Cached clones found:** 0 (`/tmp/bizcredit_repos*` empty)
- **Result:** No harvest possible — caches cleared between runs

## Database State Post-Run
- **Total credit-scout records:** 9,106
- **New records created:** 18 (IDs 288650343–288650395)
- **Cross-email duplicates detected:** 41 emails shared across 2+ person_ids (known issue, not from this run)

## Observations
1. **HN saturation accelerating** — yield plateauing at ~3 prospects/run despite 6 phrases
2. **Fresh GitHub bank = primary yield engine** — 15/18 = 83% of inserts
3. **Cache persistence unreliable** — `/tmp/bizcredit_repos*` directories missing, followup harvest yields 0
4. **HN script missing `created_date`** — 3 HN prospects inserted without timestamp (legacy insert pattern)
5. **All fresh bank prospects have full timestamps** — modern insert() pattern in credit_scout_v3.py

## Recommendations
1. Continue fresh bank approach with new verticals (accounting, POS, BPM, marketplace)
2. Investigate `/tmp` cleanup policy — caches disappearing breaks zero-cost followup harvest
3. Consider backfilling `created_date` for HN-inserted records
4. Monitor HN phrase rotation — may need new phrase discovery cycle