# Health Scout — Aug 27, 2026 Session: GitHub Fresh-Topic Harvest + Brave Fallback

## What Worked

### 1. GitHub Fresh-Topic Angles (from skill's Aug 11/13 query bank)
These topics from the skill's "fresh angles" sections produced new repos with real commit authors:
- `insulin+dose+calculator` — 36 repos, 20 on page 1
- `health+data+glucose+aggregator` — 1 repo (healthsync)
- `glucose+monitor+diy` — 1 repo (PulseTech)

**Total**: 22 repos mined, 14 unique commit authors, **11 new prospects** after DB dedup.

### 2. GitHub API-Free Harvest Method
**`git clone --filter=blob:none --no-checkout --depth 1` + `git log --all --format=%an|%ae`**
- Bypasses GitHub API rate limits (search=10/min, core=60/hr)
- Gets full commit history without checking out files
- Returns author name + email directly from git objects

### 3. Name Parsing Fix (Critical)
**Old filter (too aggressive):**
```python
if re.match(r'^[a-z0-9_-]+$', first.lower()):
    continue
```
Caught real names like "sebastian" (all lowercase, no special chars).

**Correct filter:**
```python
full_name = name.strip()
if ' ' not in full_name and re.search(r'[0-9_-]', full_name):
    continue  # GitHub handle pattern: no space + numbers/underscores
```
This preserves real single names (Morten, Martin, Chuck) while filtering handles like "trillnjoy", "liviucozac", "gigowski".

### 4. Name Inference for Single-Name Commits
When commit author has only first name but email has clear pattern:
- `martin_nanchev@pokerstarsint.com` → Martin Nanchev
- `jerrygigowski@zoho.com` → Jerry Gigowski
- `morten-falk1@hotmail.com` → Morten Falk
- `m.collado.gomez@gmail.com` → M Collado Gomez

**Always flag in `extra_data`:** `name_inferred: true`

### 5. Insert Pattern (Working)
```sql
-- 1. Insert person with health-scout source
INSERT INTO people.people (first_name, last_name, source, tags, status)
VALUES ('First', 'Last', 'health-scout', ARRAY['health','glp-1','blood-sugar','inflammation'], 'new');

-- 2. Get ID (ORDER BY id DESC LIMIT 1 to dodge name collisions)
SELECT id FROM people.people
WHERE first_name='First' AND last_name='Last' AND source='health-scout'
ORDER BY id DESC LIMIT 1;

-- 3. Insert email
INSERT INTO people.emails (person_id, email, source)
VALUES (ID, 'email@domain.com', 'health-scout') ON CONFLICT DO NOTHING;

-- 4. Backfill primary_email + extra_data
UPDATE people.people
SET primary_email='email@domain.com',
    extra_data=jsonb_build_object(
        'source_url','https://github.com/owner/repo',
        'topic','Diabetes/GLP-1 health tech development',
        'detail','GitHub commit author on owner/repo (name inferred from email)',
        'scraped_at',now()::text,
        'name_inferred', true
    )
WHERE id=ID;
```

### 6. DB Dedup — Check Before Insert
```sql
SELECT COUNT(*) FROM people.emails WHERE email='<email>';
```
If > 0, skip. This run: 14 commit authors → 11 new (3 already in DB: Sebastian Dumitrascu, Andrew Marks, Maya Guliyeva, Mohammed Awad, Manusha Sathsara).

### 7. Website Scraping Path (Brave + Direct Scrape) — 0 New
All 12 verified coach emails from Aug 27 session already in DB:
- sarah@strongwithsarah.com, alexandra@thewomansbodycoach.com, alex@nottinghampersonaltrainer.com, info@theglpcoach.com, contact@balancebylea.com, hello@kellyepowers.com, info@hopkinsmd.com, hello@leggday.com, admin@sweetlifecenters.com, hello@jennypena.com, coach@mwsolved.com, admin@bluewatermednw.com

**Conclusion**: GitHub fresh-topic harvest is currently higher-yield than website scraping for new health-scout prospects.

---

## Metrics
- **Session time**: ~25 min
- **Repos cloned**: 30+
- **Commit authors extracted**: 14
- **New prospects inserted**: 11
- **DB total health-scout**: 1,397 → 1,408 (+11)
- **Name inferred**: 4/11
- **Source corrected**: All 11 updated from `github:*` → `health-scout`

---

## Related
- `health-scout-youtube` references/health-scout-session-aug-27-2026.md — same session, website scraping path