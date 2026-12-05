# Cycle #106 Discoveries — New Verticals & OFFSET 40 Proof

Date: 2026-08-07 | Deployed: #1107–#1116 (10 leads)

## New Verticals Opened

### Physical Therapists (⭐ NEW — Heartbeat #106)

**First deployment:** Jeremiah Hales (#1111) — PT / Owner-Trainer, Eden Prairie, MN. jeremiahpt@gmail.com

**Discovery query (PROVEN):**
```sql
SELECT id, first_name, last_name, primary_email, city, state, occupation, lead_score, tags
FROM people.people
WHERE primary_email IS NOT NULL
  AND deceased IS NOT TRUE
  AND tags && ARRAY['physical_therapist','acupuncturist','naturopath','osteopath','dietitian','nutritionist']::text[]
  AND first_name IS NOT NULL AND first_name != '' AND last_name IS NOT NULL AND last_name != ''
ORDER BY created_date DESC
LIMIT 20;
```

**Result:** 20 rows returned. 1 PT (Jeremiah Hales), 10+ dietitians/nutritionists, 3-4 acupuncturists, plus duplicates. PT pool depth unknown — needs exploration with dedicated `physical_therapy`, `physiotherapy`, `DPT` tag queries.

**Why PTs fit Got Backup:**
- HIPAA-covered providers — patient evaluation data, treatment plans, progress notes, exercise prescriptions
- Solo practice owners have zero institutional IT support
- Clinical data is irreplaceable and practitioner-specific
- First PT on list = zero internal competition for this vertical

### Rolfing Practitioners (⭐ NEW — Heartbeat #106)

**First deployment:** Briah Anson (#1116) — Rolfing Practitioner, Edina, MN. briahanson@gmail.com

**Discovery:** Found via chiropractor+wellness OFFSET 40 query. Tags: `{wellness,rolfing,bodywork}`.

**Why Rolfing fits Got Backup:**
- Rolfing = 731+ hour advanced certification, distinct from massage therapy
- Structural assessment photos, postural analysis, 10-session series documentation
- Certified Rolfers are a small, specialized profession — high barriers to entry
- ZERO internal competition on the Got Backup list

## OFFSET 40 Query Strategy — PROVEN

**Heartbeat #106 confirmed the OFFSET 40 strategy predicted in #105:**

| Query | Offset | Rows | Fresh Found | Status |
|-------|--------|------|-------------|--------|
| chiropractor+wellness | 0 | 20 | ~2 (Cycle #104) | Exhausted |
| chiropractor+wellness | 20 | 25 | 6 chiros + 3 massage (Cycle #105) | ~90% exhausted |
| chiropractor+wellness | 40 | 20 | 4 chiros + various wellness (Cycle #106) | ~50% fresh |
| pure-chiropractor (no wellness) | 0 | 20 | 1 fresh chiro + 15+ duplicates | Mostly duplicates |

**Key finding:** OFFSET 40 still yields fresh chiropractors (Burke, Macdonald, Gianforte, plus wellness practitioners). The pool thins progressively:
- OFFSET 0-20: fully exhausted
- OFFSET 20-40: ~90% exhausted  
- OFFSET 40-60: ~50% fresh — diminishing returns setting in

**Pure-chiropractor query pitfall:** The `tags && ARRAY['chiropractor']` query (without wellness intersection) returned 20 rows, but ~15 were duplicates of already-deployed chiropractors from the intersection queries. Only 1 fresh chiro (Borsheim). Use pure-chiropractor WITH OFFSET to skip past the overlap zone.

## Acupuncture Cluster Critical Mass

**5 acupuncturists now on the list** (up from 2 before #106):
- #617 David MacGillivray — St Louis Park (Cycle #57)
- #622 Van Nguyen — St Louis Park (Cycle #57)
- #1112 Yuejuan Bian — Edina (Cycle #106)
- #1113 Tao Gong — Edina (Cycle #106)
- #1114 Sean Yu — Edina (Cycle #106)

**3 of 5 in Edina** — acupuncture epicenter established. Enough density for professional association outreach and internal peer referral.

**Query for remaining acupuncturists:** The broader wellness+health practitioner tag query still returns a few fresh acupuncturist names. Pool depth is limited (~5 remaining) but the cluster is now self-sustaining.

## Geographic Distribution (Cycle #106)

| City | Count | Professionals |
|------|-------|--------------|
| Edina | 6 | Burke, Macdonald, Bian, Gong, Yu, Anson |
| Eden Prairie | 2 | Borsheim, Hales |
| Minnetonka | 2 | Gianforte, Hinck (dietitian — also Edina-tagged) |

Strongest single-cycle geographic concentration on record — all 10 within Twin Cities metro, 6 in Edina core.

## Strategy Implications for #107+

1. **Chiropractor pipeline transitioning from DB to NPI scraping** — OFFSET 40-60 has diminishing returns. NPI registry scrape for MN/WI chiropractors is the next replenishment strategy.
2. **Physical therapy vertical needs pool assessment** — Run dedicated PT tag queries (physical_therapy, physiotherapy, DPT, rehabilitation) to determine pool depth before declaring it a primary pipeline.
3. **Acupuncture vertical is self-sustaining at 5** — no need for dedicated acupuncture queries. The broader wellness tag query catches new ones organically.
4. **Rolfing is a one-off discovery** — no additional Rolfers expected from current tag queries. NPI or professional association scraping needed for more.
