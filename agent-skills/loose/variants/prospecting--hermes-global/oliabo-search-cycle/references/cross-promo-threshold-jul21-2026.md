# Cross-City Contamination Threshold Check — Jul 21, 2026 Update

**Purpose:** Verify cross-promo viability before pursuing cross-city messaging.

## Threshold Requirements

| Requirement | Minimum |
|-------------|---------|
| Target-state wellness/MLM leads in target scout pipeline | ≥10 |
| Email coverage on target-state leads | ≥50% |
| No same-day competitor event | Must not exist |

## Atlanta Scout Verification (Jul 21, 2026)

```sql
-- Atlanta pipeline GA leads (target state)
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'GA';
-- Result: 0 (FAILS)

-- Atlanta pipeline CA contamination
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'CA';
-- Result: 100 (FAILS)

-- GA wellness/MLM in ecosystem_central (NOT in Atlanta pipeline)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%');
-- Result: 1,668 (but NOT in correct pipeline)
```

## Same-Day Competitor Check (Aug 15, 2026)

```sql
SELECT event_name, event_date, city, state FROM people.events WHERE event_date = '2026-08-15';
-- Result: 
-- - Dream Big Fresno (Fresno, CA) - target event
-- - Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) - SAME-DAY COMPETITOR
```

## Atlanta Cross-Promo Assessment (Jul 21, 2026)

| Check | Result | Status |
|-------|--------|--------|
| GA leads in oliabo_atlanta pipeline | 0 | ❌ FAIL |
| CA contamination in oliabo_atlanta | 100 | ❌ FAIL |
| Same-day competitor in Atlanta | Yes | ❌ FAIL |
| GA wellness/MLM email coverage | 17% | ❌ FAIL |
| **Cross-promo viable** | **NO** | **BLOCKED** |

## Key Lessons

1. **Always check the scout's OWN pipeline for target-state leads**, not just ecosystem_central totals
2. **GA wellness/MLM leads (1,668) exist in ecosystem_central but are NOT assigned to oliabo_atlanta**
3. **Contamination check must happen BEFORE cross-promo evaluation**
4. **Email coverage must exclude 'email_needed' placeholders** for accurate assessment