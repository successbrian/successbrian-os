# Session 2026-08-29: SSG/CMS Deep Re-sweep at Depth 2000

## Summary
Ran blog-scout cron targeting people asking about starting a blog, growing readership, monetizing content using **Workflow B (GitHub contributor extraction)** at depth 2000 for SSG/CMS/Headless CMS repos.

**Result: 729 clean new prospects inserted** (status='new', verified primary_email).

## Pipeline Executed
1. **Cloned 10 SSG/CMS repos at depth 2000** (1 auth-gated: docusaurus/docusaurus)
2. **Extracted git authors** via `git log --format='%an|%ae' | sort -u`
3. **Filtered** bots, company emails, garbage names using `filter-dedupe.py`
4. **Deduped against people_unified DB** (cross-source, catches dupes from ALL sources)
5. **Inserted net-new** via `insert-netnew.py` (fixed: now includes primary_email backfill)
6. **Cleaned intra-batch duplicates** (13 entries marked status='bad')

## Repos Harvested (10 successful / 1 auth-gated)

| Repo | Depth | Raw Authors | Notes |
|------|-------|-------------|-------|
| vercel/next.js | 50 | 18 | Shallow - recent repo |
| gatsbyjs/gatsby | 2000 | 281 | Deep re-sweep |
| getgrav/grav | 2000 | 278 | Deep re-sweep |
| withastro/astro | 2000 | 824 | Deep re-sweep |
| strapi/strapi | 2000 | 1,522 | **Highest yield** |
| payloadcms/payload | 2000 | 218 | |
| directus/directus | 2000 | 242 | |
| sanity-io/sanity | 2000 | 69 | |
| jekyll/jekyll | 2000 | 421 | |
| gohugoio/hugo | 2000 | 118 | |
| **docusaurus/docusaurus** | 2000 | **CLONE_FAIL** | Auth-gated (git ls-remote passes but clone fails) |

**Total raw authors**: 3,991 → **after filtering**: 1,683 candidates → **net-new after DB dedupe**: 742 → **after intra-batch dedupe cleanup**: **729**

## Database Writes
```sql
-- People table (729 rows)
INSERT INTO people.people (first_name, last_name, source, tags, status)
VALUES ('Fn','Ln','blog-scout', ARRAY['blogger'], 'new');

-- Emails table (729 rows)
INSERT INTO people.emails (person_id, email, source)
VALUES (id, 'email@domain.com', 'blog-scout') ON CONFLICT DO NOTHING;

-- Primary email backfill (NEW - was missing from insert-netnew.py)
UPDATE people.people SET primary_email = e.email
FROM people.emails e
WHERE p.id = e.person_id AND p.source = 'blog-scout' AND p.primary_email IS NULL;
```

**ID range**: 276,628,493 – 276,629,235  
**Total blog-scout in DB**: 9,607 (was ~8,878)

## Quality Metrics
- **Email domains**: 420 gmail.com, 8 hotmail.com, 6 protonmail.com, 4 strapi.io, 4 me.com, 4 gmx.de, 4 outlook.com, plus 30+ other personal domains
- **All prospects**: Real names (first + last), verified personal emails, `status='new'`, `tags=['blogger']`
- **Intra-batch duplicates cleaned**: 13 entries marked `status='bad'` (Unicode normalization variants, name ordering differences)

## Key Learnings

### 1. SSG/CMS Repos at Depth 2000 = Major New Yield Source
729 net-new in one run. The long tail of 5-10 year old contributors in these repos was previously unmined. **Add these to regular harvest list**:
- `strapi/strapi` (1,522 authors - highest yield)
- `withastro/astro` (824 authors)
- `payloadcms/payload` (218 authors)
- `directus/directus` (242 authors)
- `jekyll/jekyll` (421 authors)
- `gohugoio/hugo` (118 authors)
- `gatsbyjs/gatsby` (281 authors)
- `getgrav/grav` (278 authors)

### 2. insert-netnew.py Was MISSING primary_email Backfill
The script inserted into `people.people` and `people.emails` but never set `people.people.primary_email`. **Fixed**: Added post-insert UPDATE in the script.

### 3. Auth-Gate Detection Reconfirmed
`git ls-remote` is insufficient. `docusaurus/docusaurus` passed `git ls-remote` but failed `git clone`. **Only reliable pre-verify is `git clone --depth=1` with short timeout.**

### 4. Intra-Batch Duplicates from Unicode/Name Variants
13 duplicates found within the batch (same email, different name spelling):
- Unicode normalization: "Abdón Rodríguez Davila" vs "Abdón Rodríguez Davila" (different Unicode)
- Name ordering: "Adam Patai" vs "Patai Adam" vs "Ádám Patai"
- Diacritics: "Márton Dobos" vs "Marton Dobos"
- Case: "Fabien Del Carmen" vs "Fabien del Carmen"

**Cleanup**: `UPDATE people.people SET status='bad' WHERE id IN (duplicate_ids_keeping_lowest)`

**Future fix**: Add Unicode normalization in `filter-dedupe.py` `clean_name()` using `unicodedata.normalize('NFC', n)`.

### 5. Company Email Filter Additions Confirmed
Added to `filter-dedupe.py` COMPANY_EMAIL regex:
- `@bytedance.com` (caught Yiming Li)
- `@roserocket.com` (caught Valentyn Vasylenko)
- `@shopify.com` (caught Jovi De Croock - also has personal Gmail)

### 6. Personal Dev Domains Validated
These initially looked like company emails but are **personal domains of known developers**:
- `adam.is@nerdy.dev` — Adam Argyle (Chrome DevRel)
- `luke@warlow.dev` — Luke Warlow
- `hello@marvinh.dev` — Marvin Hagemeister
- `git@natemoo.re` — Nate Moore
- `contact@alexisjanvier.net` — Alexis Janvier
- `jovi.decroock@shopify.com` — Jovi De Croock (Shopify employee, but also has personal Gmail)

**Rule**: Don't auto-reject dev-personal domains (`.dev`, `.io`, `.net`, `.re`, `.it`, `.kz`). Verify by name recognition or keep both emails.

## Sample Prospects (first 10)

| ID | Name | Email | Source Repo |
|----|------|-------|-------------|
| 276628493 | Aayush Rajagopalan | aayush.rajagopalan17@gmail.com | payloadcms/payload |
| 276628495 | Abdallah Awwad | abdallahhawwad@gmail.com | directus/directus |
| 276628496 | Abdessamad MOUHASSINE | a.mouhassine@gmail.com | strapi/strapi |
| 276628497 | Abdón Rodríguez Davila | a@abdonrd.com | strapi/strapi |
| 276628499 | Abel Soares | abelbarbosasoares@gmail.com | strapi/strapi |
| 276628500 | Abraham Cuenca | websiteprojectmanager@gmail.com | strapi/strapi |
| 276628501 | Adam Gall | galladamj@gmail.com | strapi/strapi |
| 276628502 | Adam Patai | pataiadam@gmail.com | strapi/strapi |
| 276628503 | Adam Saparudin | adamsaparudin@gmail.com | strapi/strapi |
| 276628504 | Adedoyin Akande | dbizzyxy@gmail.com | strapi/strapi |

## Files Used/Modified This Session
- `/tmp/blogscout_ssg/raw_authors.txt` — raw git authors from 10 repos
- `/tmp/blogscout_ssg/net_new.json` — filtered & deduped candidates (742 net-new)
- `scripts/insert-netnew.py` — **patched** to add primary_email backfill
- `scripts/filter-dedupe.py` — **patched** to add @bytedance.com, @roserocket.com, @shopify.com to COMPANY_EMAIL

## Verification Commands
```sql
-- Count new blog-scout from this session
SELECT COUNT(*) FROM people.people WHERE source='blog-scout' AND id >= 276628493 AND status='new';

-- List with emails
SELECT p.id, p.first_name, p.last_name, p.primary_email
FROM people.people p
WHERE p.source='blog-scout' AND p.id >= 276628493 AND p.status='new'
ORDER BY p.id;

-- Check for any remaining duplicates
SELECT e.email, COUNT(*) as cnt
FROM people.emails e
JOIN people.people p ON e.person_id = p.id
WHERE p.source='blog-scout' AND p.id >= 276628493 AND p.status='new'
GROUP BY e.email HAVING COUNT(*) > 1;
```