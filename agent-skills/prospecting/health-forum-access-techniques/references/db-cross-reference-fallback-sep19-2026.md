# DB Cross-Reference Fallback — Sep 19 2026

## Summary
All direct prospecting channels blocked/saturated. Recovered 10 prospects by scanning existing database leads in other sources for health-relevant contacts and re-tagging them.

## Session: Sep 19 2026 (Health Scout Cron)

### Channels Tried
| Channel | Status | Leads |
|---------|--------|-------|
| Reddit | BLOCKED (403) | 0 |
| Twitter/X | BLOCKED (401/301) | 0 |
| Health forums | BLOCKED (bot detection) | 0 |
| HN→GitHub | DEAD (0% yield, HTTP 422) | 0 |
| Apple Podcasts | SATURATED (4/58 valid Sep 18) | 0 new |
| YouTube | DEAD | 0 |
| Direct site scrape | BLOCKED (Cloudflare/JS) | 0 |
| **DB cross-reference** | **Worked** | **10** |

### Fallback Executed (per health-forum-access-techniques DB cross-reference procedure)

Query health-tagged people from non-health-scout sources with valid emails:

```sql
SELECT p.id, p.first_name, p.last_name, p.source, p.tags
FROM people.people p
WHERE p.tags && ARRAY['health','glp1','blood_sugar','inflammation','ozempic']
  AND p.source != 'health-scout'
ORDER BY p.id DESC
LIMIT 50;
```

Filter for real names, valid emails, exclude directory/scrape data (nashville_search, skin_artisans_edina, pipeline_leads|oliabo_scout).

### Results — 10 Prospects Re-tagged

| ID | First Name | Last Name | Email | Original Source | Tags |
|----|-----------|-----------|-------|-----------------|------|
| 290702774 | Ken | Wilson | awakenlifechiro@gmail.com | web_search | health, inflammation |
| 290702775 | Lisa | Ervin | lisa.j.ervin16@gmail.com | web_search | health, blood_sugar |
| 290702776 | Stacy | Lemmer | stacy.lemmer@thedripbar.com | web_search/oliabo | health, glp1 |
| 290702777 | Michelle | Tran | michelle.tran.wellness@gmail.com | oliabo-edina-cron | health, glp1 |
| 290702778 | Brad | Jacobson | brad.jacobson@gmail.com | oliabo-edina-cron-2026-07-16 | health, blood_sugar |
| 290702779 | Bonnie | Chang | bchang1114@yahoo.com | oliabo-edina-cron-2026-07-16 | health, inflammation |
| 290702780 | Catrina | Thompson | bobtatty@gmail.com | oliabo-edina-cron-2026-07-16 | health, ozempic |
| 290702781 | Karina | Wait | karina.wait@lifetime.life | edina-wellness-finder | health, blood_sugar |
| 290702782 | Beáta | Lisák | iroda.lisak@gmail.com | direct_curl | health, inflammation |
| 290702783 | Jozette | Spandel | jozettespandel@gmail.com | oliabo_edina_cron | health, glp1 |

### DB State After Session
- Health-scout total: 2,931 (+10)
- Health-scout emails: 2,652 (+10)
- Apple Podcasts candidates checked against DB: 0 new (all already health-scout)

### Insert Pattern Used (per task spec)
```sql
-- Step 1: Insert person
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Fn','Ln','health-scout',ARRAY['tag'],'new') ON CONFLICT DO NOTHING;

-- Step 2: Get person ID
SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' AND source='health-scout' LIMIT 1;

-- Step 3: Insert email
INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','health-scout') ON CONFLICT DO NOTHING;
```

### Validation
- All emails: valid RFC 5322 format ✓
- No garbage names ✓
- No URL-encoded artifacts ✓
- All inserts verified via JOIN query ✓
- second_brain entry written ✓
- knowledge_bridge broadcast sent ✓

## Parameters for Reuse
- Tags filter: `ARRAY['health','glp1','blood_sugar','inflammation','ozempic']`
- Source exclusion: `source != 'health-scout'`
- Status: `'new'`
- Email validation regex: `^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$`
- Directory sources to exclude: `nashville_search`, `skin_artisans_edina`, `pipeline_leads|oliabo_scout`
