# Saturation & Pivot Guidance — Aug 29, 2026

## HN Comment-Phrase Vein Saturating

Two runs 2 hours apart (same script, same phrases):

| Run | Time | Candidates | Source Mix |
|-----|------|------------|------------|
| 1 | 10:14 UTC | **7** | HN comments (6) + Show HN+GitHub (1) |
| 2 | 12:14 UTC | **4** | HN comments (3) + Show HN+GitHub (1) |

**43% yield drop in 2 hours.** 15 email-invite phrases + 7 Show HN queries each run.

## Show HN + GitHub Fallback: Low Yield

- **GitHub budget**: 45 checks across both runs (core API + search)
- **Clean candidates**: 1 (Wudong Liu from `showhn+github`)
- **Failure modes**: role-prefix emails (`founder@`, `ceo@`, `vp@`), SKIP_DOMAINs (`ycombinator.com`, `amd.com`, `intel.com`, etc.), bad names

## Pivot Recommendation

**Stop burning GitHub budget on HN founder lookups.**

Switch to **GitHub repo-mining banks** (`credit_scout_github_bank*.py` in scripts/).

Evidence from `cycle-aug28-2026.md`:
- **10 clean Grade-3 inserts from 9 repos** in one bank run
- Targets **SMB verticals**: ERP, CRM, POS, HR, Invoicing, Fleet
- Higher-fit for business credit than HN tech founders (who often have revenue/corporate cards already)

## Verification Pattern (Every Run)

```bash
# 1. Delta check — should equal inserts this run
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT count(*) FROM people.emails WHERE source='credit-scout';"
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT count(*) FROM people.people WHERE source='credit-scout' AND tags @> ARRAY['business_credit'];"

# 2. 1:1 integrity — every new person_id has exactly one email
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT p.id, e.email FROM people.people p LEFT JOIN people.emails e ON e.person_id=p.id WHERE p.id > <LAST_ID_BEFORE_RUN> ORDER BY p.id;"

# 3. Tag gate — business_credit tag present on all new rows
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT first_name, last_name, (tags @> ARRAY['business_credit']) AS ok FROM people.people WHERE id > <LAST_ID_BEFORE_RUN> ORDER BY id;"
```

## Source Status Summary (Updated Aug 29 — Full Saturation)

|| Platform | Status | Notes |
||----------|--------|-------|
|| Reddit (smallbusiness, entrepreneur, businesscredit, etc.) | **BLOCKED** | 403 IP-level across all tested subreddits |
|| Twitter v2 API | **BLOCKED** | 401 without bearer token |
|| SearXNG / business forums | **NOISE** | Generic results (Wikipedia, CNBC) |
|| **HN Algolia comment-phrase** | **FULLY SATURATED (0/10 new)** | 20:48 UTC run: v3 scouter found 10 candidates, ALL emails already in DB (1.9M pre-loaded). Comment-phrase search yields ~0 new per run. |
|| **HN Algolia recency sweep (30-day)** | **TRICKLE** | 2-3 new per sweep via 30-day recency window + "who wants to be hired" threads. Keep as supplementary. |
|| **Show HN + GitHub commit lookup** | **LOW YIELD** | 0/45 clean across two Aug 29 runs. Role-prefix emails, SKIP_DOMAINs, bad names. |
|| **GitHub repo-mining banks** | **HIGHEST YIELD** | Fresh banks: 15 grade-3 from 14 new repos (Aug 29). Follow-up harvest: 15 grade-3 at zero cost. **PRIMARY source.** |

## Aug 29 Pivot Decision Matrix (priority order)

1. **Follow-up harvest on cached clones** (zero-cost, always try first) — `credit_scout_followup_harvest.py [N]`
2. **Fresh GitHub bank** (new repos via search API) — `credit_scout_fresh_bank_aug29.py` pattern
3. **HN sweep (30-day recency)** (trickle, 2-3 per run) — `credit_scout_sweep.py`
4. **HN comment-phrase v3 scouter** (saturated, 0 new) — **DO NOT RUN**
5. **Show HN + GitHub commit lookup** (saturated, 0/45) — **DO NOT RUN**