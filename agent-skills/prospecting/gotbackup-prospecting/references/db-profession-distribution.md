# people_unified.people.people — Profession Distribution & Quality Guide

**Updated:** Cycle #338 (2026-08-11)

## Overview

The `people_unified.people.people` table holds **1,679 MN prospects with emails** — the primary Got Backup lead reservoir. However, profession distribution is heavily skewed toward wellness/fitness/healthcare. Understanding this distribution prevents wasted query time and sets realistic expectations for lead diversity.

## Profession Distribution (Approximate)

| Category | ~Count | % of DB | Quality | Notes |
|----------|--------|---------|---------|-------|
| Personal Trainers | 250+ | ~15% | High | Most from verified scrapes (lidy_june11_prospect) |
| Yoga/Pilates Instructors | 150+ | ~9% | Medium-High | Mixed sources |
| Massage Therapists | 80+ | ~5% | High | Verified practices common |
| Chiropractors | 120+ | ~7% | High | Often have practice websites |
| Health Coaches | 80+ | ~5% | Medium-High | Primal Health Coach certified subset |
| Registered Dietitians | 50+ | ~3% | High | Licensed professionals |
| Acupuncturists | 30+ | ~2% | High | 🪡 CYCLE #337: Vertical OPENED — 5 deployed across #337-#338, ~25 fresh. Licensed (L.Ac.), premium income tier |
| ICF Certified Coaches | 9+ | <1% | High | 🔥 CYCLE #338: NEW SOURCE `icf_minnesota`. Professional coaching association — 7 deployed, 2+ fresh. Self-employed solo operators. |
| Dentists | 1+ | <1% | HIGHEST | 🦷 CYCLE #338: Vertical OPENED — Karl Anderson (sedation implant). Premium income, self-employed, physically demanding. MASSIVE untapped potential via dental associations. |
| Estheticians / PMU Artists | 3+ | <1% | High | 💄 CYCLE #338: Vertical OPENED — Deanna deployed, Restart Day Spa + Dani Klath held. Solo beauty professionals = pure gig economy, no benefits. |
| Physical Therapists | 30+ | ~2% | High | Licensed professionals |
| Mental Health Therapists | 100+ | ~6% | High | Psychology Today scrapes |
| Teachers | 120+ | ~7% | **LOW** | Mostly initials-only first names, @isd271.org emails |
| Pastors | 30+ | ~2% | **LOW** | Mostly SearXNG junk (garbled names) |
| Nurses/NPs | 15+ | ~1% | Medium | Few but real — prioritize when found |
| Insurance Agents | <10 | <1% | Low | Hard to find in this DB |
| Real Estate Agents | <5 | <1% | **NEAR ZERO** | This DB has almost no RE leads |
| Small Biz Owners (non-fitness) | <10 | <1% | Low | Mostly fitness-adjacent |

## Quality Tags Reference

### ✅ High Quality (prioritize these)
- `lidy_june11_prospect` — Verified personal emails, real names, lidy scraper source. BEST quality.
- `oliabo,edina_prospect` + personal email domain — Generally good, especially with `chiropractor`, `physical_therapist`, `dietitian` tags.
- `verified: true` in extra_data — Externally verified.

### ⚠️ Medium Quality (use with scrutiny)
- `oliabo,six_state,mn` — Holistic directory scrapes. Real people but lower verification.
- `oliabo,daily` tags — Mixed quality, verify names.
- `edina_premium` tag — Good but small subset.

### ❌ Low Quality (avoid for Got Backup)
- `oliabo,edina,50mi_searxng` — SearXNG scrapes. Consistently garbled names (e.g., "Kdso Nier", "Rvp Road"), role-based emails, junk occupations misclassified. **Never deploy these without manual name verification.**
- `school district staff directory email` occupation — Almost always role-based emails or garbled names.
- `church staff pastor email` occupation — Mostly SearXNG junk. Real pastors in this DB are rare; the `Pastor` occupation with `geo:edina_50mi` tag (lower IDs like 3032177) is more reliable.
- `chamber of commerce member directory` occupation — Garbled names, role emails.

## Query Strategy by Profession Goal

### When you need PASTORS:
```sql
WHERE occupation = 'Pastor'  -- the exact match, NOT ILIKE '%pastor%'
  AND tags @> ARRAY['oliabo', 'edina_prospect']::text[]
  -- The 'church staff pastor email' occupation entries are SearXNG junk
```

### When you need NURSES:
```sql
WHERE occupation ILIKE '%nurse%' OR occupation ILIKE '%NP%' OR occupation ILIKE '%practitioner%'
  -- Nurses are RARE in this DB (~15). Snag them when found.
```

### When you need TEACHERS (with real names):
```sql
WHERE occupation = 'Teacher'
  AND first_name ~ '^[A-Z][a-z]+$'  -- filters out initials-only
  AND length(first_name) > 2
  -- But emails are almost all @isd271.org (school district) — low personalization
```

### When you need SMALL BIZ OWNERS:

### When you need ICF COACHES (professional coaches — Cycle #338 discovery):
```sql
WHERE source = 'icf_minnesota'
  AND primary_email IS NOT NULL
  -- Professional coaching association source. Fast (< 1s), no ILIKE needed.
  -- 9 discovered, 7 deployed, 2+ fresh remaining.
  -- Expansion: search for other ICF chapters (icf_chicago, icf_denver, etc.)
```

### When you need DENTISTS (🦷 Cycle #338 — HIGHEST VALUE vertical):
```sql
WHERE occupation ILIKE '%dentist%' OR occupation ILIKE '%dental%' OR occupation ILIKE '%DDS%' OR occupation ILIKE '%DMD%'
  AND primary_email IS NOT NULL
  AND state ILIKE 'MN'
  -- Only 1 found so far (fec_donor source). Expand via dental society directories, DDS/DMD license databases.
  -- Dentists = self-employed + high income + physical work = PERFECT GB fit.
```

### When you need ESTHETICIANS (💄 Cycle #338):
```sql
WHERE (occupation ILIKE '%esthetician%' OR occupation ILIKE '%PMU%' OR occupation ILIKE '%skin%' OR occupation ILIKE '%beauty%')
  AND primary_email IS NOT NULL
  AND state ILIKE 'MN'
  -- 3+ found: Deanna (deployed), Restart Day Spa + Dani Klath (held).
  -- Solo beauty pros = gig economy, no benefits. Expand via salon/spa directories.
```

### When you need SMALL BIZ OWNERS (legacy):
```sql
WHERE occupation ILIKE '%owner%' OR occupation ILIKE '%founder%'
  -- Mostly gym/studio owners. Non-fitness biz owners are extremely rare.
```

### When you need MENTAL HEALTH THERAPISTS (LMFT, LPC, LPCC, LICSW, psychotherapist):
```sql
WHERE state = 'MN'
  AND primary_email IS NOT NULL AND primary_email != ''
  AND deceased IS NOT TRUE
  AND (
    occupation ILIKE '%LMFT%'
    OR occupation ILIKE '%LPC%'
    OR occupation ILIKE '%LPCC%'
    OR occupation ILIKE '%LICSW%'
    OR occupation ILIKE '%psychotherapist%'
    OR occupation ILIKE '%mental health counselor%'
    OR occupation ILIKE '%clinical social worker%'
    OR occupation ILIKE '%licensed professional%'
    OR (occupation ILIKE '%counselor%'
        AND occupation NOT ILIKE '%massage%'
        AND occupation NOT ILIKE '%camp%'
        AND occupation NOT ILIKE '%school%'
        AND occupation NOT ILIKE '%financial%'
        AND occupation NOT ILIKE '%admission%')
    OR (occupation ILIKE '%therapist%'
        AND occupation NOT ILIKE '%massage%'
        AND occupation NOT ILIKE '%physical%'
        AND occupation NOT ILIKE '%occupational%'
        AND occupation NOT ILIKE '%radiation%'
        AND occupation NOT ILIKE '%respiratory%'
        AND occupation NOT ILIKE '%beauty%'
        AND occupation NOT ILIKE '%craniosacral%')
  )
  AND primary_email NOT ILIKE '%@isd%'
  AND primary_email NOT ILIKE '%@district%'
ORDER BY id DESC;
```
**⚠️ CRITICAL:** The `ILIKE '%therapist%'` pattern matches massage therapists, physical therapists, occupational therapists, radiation therapists, and craniosacral therapists. Always add exclusion clauses (`NOT ILIKE '%massage%'`, etc.) or you'll get ~30% noise. The `ILIKE '%counselor%'` pattern likewise catches camp counselors, school counselors, financial counselors, and admissions counselors — exclude them. Mental health therapists are the largest untapped vertical (~100+ in DB, ~90+ fresh remaining as of Cycle #336) and deploy at a ~42% fresh rate from candidate pools.

### When DIVERSITY is the goal (Cycle #331 pattern):
Rotate through different profession filters deliberately rather than taking top 10 by recency. This prevents the list from becoming 100% personal trainers.

## Remaining Reservoir Estimate

- **Total MN prospects with emails:** ~1,679
- **Deployed to date:** ~41 explicit people_unified IDs + many more via other sources
- **Estimated remaining untapped:** ~143 from this DB
- **At 10/cycle:** ~14 cycles remaining from this source
- **ICF Coaches specifically:** 9 discovered, 7 deployed (#3224-#3230), 2+ fresh remaining — professional coaching association source. First non-wellness source diversification success.
- **Mental health specifically:** ~86+ fresh therapists (LMFT, LPC, LPCC, LICSW, psychotherapist, counselor) — the single largest untapped vertical. Deploy rate: ~42% fresh from candidate pools (as of Cycle #337). 11 MH therapists deployed across cycles #334-#337.
- **Dental specifically:** 1 found, 1 deployed — MASSIVE untapped potential. Expand via dental society directories, state license databases.
- **Esthetics specifically:** 3 found, 1 deployed, 2 held in reserve. Expand via salon/spa directories, state cosmetology boards.
- **After that:** Browser automation (Psychology Today ~700-800 leads) or new scraping sources needed

## Pitfalls

1. **Don't trust the occupation field blindly.** Many entries have garbled occupation data from SearXNG scrapes. Cross-reference with tags and extra_data.
2. **The `pastor` keyword in occupation is misleading.** 95% of matches are SearXNG junk. Use `occupation = 'Pastor'` exactly.
3. **Teacher emails are impersonal.** @isd271.org and @district112.org emails go to school district addresses, not personal inboxes. Low deliverability for Got Backup outreach.
4. **Non-wellness professions are scarce.** If you need insurance agents, real estate agents, or teachers with personal emails, this DB is the wrong source.
5. **Duplicate people.** Same person can appear under multiple IDs (e.g., Maggie Britis = #231739473 and #231329710). Cross-reference by email before deploying.
