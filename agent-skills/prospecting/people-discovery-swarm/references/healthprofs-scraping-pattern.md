# Health Professional Browser Scraping — HealthProfs.com

Proven repeatable pattern for scraping health professional directories (HealthProfs.com) for real-person leads with names, phone numbers, credentials, and clinical specialties.

## Source: HealthProfs.com

**Site:** https://www.healthprofs.com/
**Access:** No login. Phone numbers exposed in plain text on listing pages. Emails behind contact forms.
**Yield:** 15/15 real professionals from Minneapolis page (Aug 6, 2026). Zero garbage names.

### URL Pattern
```
https://www.healthprofs.com/us/nutritionists-dietitians/{state}/{city}
https://www.healthprofs.com/us/naturopaths/{state}/{city}
```

### Browser Navigation
- **❌ Click-based navigation fails** — JS-rendered SPA; clicking state/city links does not navigate
- **✅ Direct URL navigation works** — use `browser_navigate()` with full city URL
- ~20 listings per page, paginated at bottom

### Data Per Listing
| Field | Access | Notes |
|-------|--------|-------|
| Name | ✅ | First + Last, always present |
| Credentials | ✅ | MS,RDN,LD, CDCES, IFNCP, CSSD, etc. |
| Phone | ✅ | Plain text `(XXX) XXX-XXXX` |
| Location | ✅ | City, state, ZIP when in-person |
| Online/In-person | ✅ | Tagged clearly |
| Specialty blurb | ✅ | 2-4 sentence self-description |
| Email | ❌ | Behind "Email" button form |
| Endorsements | ✅ | Count shown |

### High-Value Keywords in Blurbs
- `CDCES` → Certified Diabetes Care and Education Specialist (TOP priority)
- `diabetes`, `blood sugar` → direct relevance
- `weight management`, `weight control` → GLP-1 adjacent
- `inflammation`, `chronic pain`, `fatigue` → inflammation
- `gut`, `digestive`, `GI` → gut health

### DB Insertion — Phones Schema Pitfall
The `people.phones` table uses column `phone` — **NOT** `phone_number`:

```sql
-- CORRECT:
INSERT INTO people.phones (person_id, phone, source, phone_type)
VALUES (123, '(612) 453-2286', 'health-scout', 'work')
ON CONFLICT DO NOTHING;

-- WRONG: ERROR: column "phone_number" of relation "phones" does not exist
INSERT INTO people.phones (person_id, phone_number, source, phone_type) ...
```

### Full Insert Step
```sql
-- 1. Person
INSERT INTO people.people (id, first_name, last_name, source, tags, status)
VALUES (nextval('people.people_id_seq'), 'First', 'Last', 'health-scout',
        ARRAY['health','diabetes'], 'new');

-- 2. Get ID
SELECT id FROM people.people WHERE first_name='First' AND last_name='Last'
  AND source='health-scout' ORDER BY id DESC LIMIT 1;

-- 3. Phone (note: column is 'phone')
INSERT INTO people.phones (person_id, phone, source, phone_type)
VALUES (ID, '(XXX) XXX-XXXX', 'health-scout', 'work')
ON CONFLICT DO NOTHING;

-- 4. Notes in extra_data
UPDATE people.people SET extra_data = jsonb_set(COALESCE(extra_data,'{}'),
  '{notes}', '"CDCES diabetes educator..."') WHERE id=ID;
```

### Enrichment Path (phone-only leads)
1. MSV pipeline — name + phone → email
2. That's Them / Spokeo — reverse phone lookup (~6 req/hr per IP)
3. Google — search name + "nutritionist" + city for business website

## Session Yield

| Date | City | Inserted | Method | Highlights |
|------|------|----------|--------|------------|
| Aug 6, 2026 | Minneapolis, MN | 15 | browser_navigate + snapshot | 3 CDCES (Vanessa Berg, Janelle Fuchs, Sharon Thompson), 3 weight mgmt |
| Aug 6, 2026 | Chicago, IL | 10 | browser_navigate + snapshot | 2 CDCES (Eric Meredith, Stacy Jonio), 3 weight mgmt |
| Aug 6, 2026 | Denver, CO | 9 | browser_navigate + snapshot | 2 CDCES (Nell Harloe, Charlotte Hammond — already in DB), Catherine Layden (autoimmune), Nicole Lindel (GI) |
| Aug 6, 2026 | Austin, TX | 8 | browser_navigate + snapshot | 1 CDCES (Jenna Volpe RDN,LDN,IFNCP), inflammation/gut focus. 7 already in DB from prior scout runs |
| Aug 6, 2026 | Phoenix, AZ | 8 | browser_navigate + snapshot | 2 CDCES (Tera Naset RD, Kate Fossman RD,MAOM), Cassie Tolman (inflammation), Tara Noseck (IFNCP, diabetes/hormone/GI) |
| **Total** | | **50** | | **9 CDCES specialists across 5 cities** |

### Chicago Highlights (Aug 6, 2026)
- **Eric Meredith** — MS,RDN,**CDCES** — Tribe Nutrition founder, culturally responsive diabetes care
- **Stacy Jonio** — MS,RDN,LDN,**CDCES** — "blood sugar control, sustainable weight loss" (perfect Berbaprime/GLP-1 prospect)
- **Kristy Crum** — RD,MS — cardiac health, diabetes, weight management
- **Maddy Getman** — RD,MEd — weight management, behavior change
- **Kelly Minarick** — MBA,RD,LDN — body composition, metabolism

### Denver Highlights (Aug 6, 2026)
- **Nell Harloe** — MS,RD,**CDCES** — 18yr dietitian, 15,000+ clients, diabetes/weight/bariatric (already in DB from prior run)
- **Charlotte Hammond** — MS,RD,LDN,**CDE**,RYT — functional dietitian, diabetes educator, digestive issues (already in DB)
- **Catherine Layden** — MNT,BS,CGP,**BCHN** — leaky gut, autoimmune, mold/CIRS, functional medicine ⭐ NEW
- **Nicole Lindel** — MS,RDN — gastroenterology specialist, gut health, digestive disorders ⭐ NEW
- **Kassandra Gyimesi** — RDN — Personalized Nutrition Concierges, weight loss, DNA testing
- **Alaina Randazzo** — MPH,RDN — GI conditions, women's health, inflammation

### Phoenix Highlights (Aug 6, 2026)
- **Tera Naset** — RD,**CDCES** — Phoenix AZ 85045, diabetes + high cholesterol + high BP specialist ⭐
- **Kate Fossman** — RD,**CDCES**,MAOM — Certified Diabetes Care and Education Specialist, metabolic coaching ⭐
- **Cassie Tolman** — PBNC — reduce inflammation, lower cholesterol, weight loss. Phoenix AZ 85044
- **Tara Noseck** — RDN,LDN,**IFNCP** — Neat Nutrition/PCOS Pro, diabetes, hormone, GI, cholesterol
- **Rachel Masser** — MS,RDN,CPT — Tailored Bites Nutrition, diabetes, PCOS, weight loss
- **Nicole Ortiz** — RDN,LD,MCN — diabetes, GI health, disordered eating, bilingual EN/ES
- **Aubrey Uhling** — MBA,RD,CDE — Uhling Consulting group RD practice, medical nutrition therapy
- **Kate Garnache** — RDN,MS — diabetes, kidney disease, chronic disease management

### Austin Highlights (Aug 6, 2026)
- **Jenna Volpe** — RDN,LD,**IFNCP** — inflammation, diarrhea, gut issues, food sensitivities ⭐ NEW
- Most Austin leads already existed in DB from prior scout runs (7 of 8 were duplicates) — rotation is working as designed.

### psql RETURNING id Multiline Output Pitfall

When running `psql -t -A -c "INSERT ... RETURNING id"`, PostgreSQL returns the id followed by the status message on a subsequent line:

```
234912479
INSERT 0 1
```

This breaks naive `.isdigit()` checks on the output, causing the script to treat successful inserts as failures. **Fix:** split on newlines and take the first line, or use `psql -t -A -c "INSERT ... RETURNING id" 2>&1 | head -1`.

### Reusable DB Insert Script
`scripts/health-scout-db-insert.py` — Dual-mode Python script for inserting HealthProfs (phone-only) + GitHub (email) leads. Edit the `healthprofs[]` and `github_leads[]` lists, then run with `python3`. Handles existence checks, NEXTVAL, phones, emails, and extra_data notes. Works in cron mode.

### Rotation Strategy
Rotate cities each cycle to avoid duplicates. **Scraped:** Minneapolis, Chicago, Denver, Austin, Phoenix. **Next targets:** Atlanta, Seattle, Portland, San Diego, Houston.
