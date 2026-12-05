# Cycle #358 — Schema, Techniques & New Verticals

## DB Schema (lead_scraper.oliabo_leads)

```
Column              | Type
--------------------+-----------------------------
id                  | integer (PK)
npi_number          | varchar(20)
first_name          | varchar(200)
last_name           | varchar(200)
full_name           | varchar(400)  ← USE THIS, not "name"
address_line1       | varchar(500)
address_city        | varchar(100)
address_state       | varchar(20)
address_zip         | varchar(20)
phone               | varchar(50)
email               | varchar(255)
taxonomy_description| varchar(200)  ← PROFESSION CATEGORY
taxonomy_code       | varchar(50)
city                | varchar(100)  ← tag field (default 'atlanta')
source              | varchar(100)
location_city       | varchar(100)
location_state      | varchar(20)
source_url          | text
notes               | text
status              | varchar(50)
quality_score       | integer
metadata            | jsonb
```

## Query Patterns

### Discover profession categories
```sql
SELECT taxonomy_description, COUNT(*) as cnt
FROM oliabo_leads
WHERE email IS NOT NULL AND email != ''
  AND full_name IS NOT NULL AND full_name != ''
GROUP BY taxonomy_description
ORDER BY cnt DESC;
```

### Find leads by profession keyword
```sql
SELECT id, full_name, taxonomy_description, email, phone, address_city
FROM oliabo_leads
WHERE email IS NOT NULL AND email != ''
  AND full_name IS NOT NULL AND full_name != ''
  AND taxonomy_description ILIKE '%owner%'
ORDER BY id;
```

### Find leads NOT in Edina metro
```sql
SELECT id, full_name, taxonomy_description, email, phone, address_city
FROM oliabo_leads
WHERE email IS NOT NULL AND email != ''
  AND full_name IS NOT NULL AND full_name != ''
  AND address_city IS NOT NULL AND address_city != ''
  AND address_city NOT IN ('Edina','Minneapolis','Bloomington','Eden Prairie','Richfield','St Louis Park','Golden Valley','Chaska')
ORDER BY address_city;
```

### Get next lead number
```bash
grep -oP '^\| \K[0-9]+' /home/successbrian/gotbackup-agent-output/leads-found.md | sort -n | tail -1
```

## File Append Technique

**DO NOT use cat with heredoc in terminal** — fails with heredoc/backgrounding errors on large files.

**DO use execute_code with Python:**
```python
with open("/home/successbrian/gotbackup-agent-output/leads-found.md", "a") as f:
    f.write(new_content)
```

## Dedup Check

```bash
grep -c 'email@domain.com\|OtherEmail@domain.com' leads-found.md
# Exit code 1 with count 0 = NOT deployed (fresh). Exit code 0 with count >0 = DEPLOYED.
```

## Verticals Opened (as of Cycle #358)

| Vertical | Cycle | Count | Status |
|----------|-------|-------|--------|
| Mental Health Therapists | #1-#135 | ~497 | Psychology Today pages 1-15 scraped |
| Wellness/Fitness | #175 | 10 | oliabo_edina_leads |
| Chiropractic | #355, #357 | varies | Depleted, revived via oliabo_leads |
| Registered Dietitians | #357 | 6 | NEW vertical |
| Business Leaders/Owners | #357 | 5 | CEO, GM, Studio Owners |
| Pastors/Church | #271, #307-308 | 30+ | St. Patrick's, Wooddale, Meetinghouse, Fourth Pres |
| Educators | #271, #278 | 3 | Superintendent, Band Director, Dean |
| MLM/Network Marketing | #357 | 3 | Cross-fit prospects |
| **Chamber of Commerce** | **#358** | **4** | **NEW — Edina + Eden Prairie** |
| **Better Business Bureau** | **#358** | **3** | **NEW — Edina** |
| **Local Media/Newspaper** | **#358** | **3** | **NEW — Sun Sailor** |

## Remaining Pool (after Cycle #358)

- **Named + verified email:** ~455 leads (~45 cycles at 10/cycle)
- **Total emails (named + unnamed):** ~3,200+
- **Unique businesses (fresh):** Dr. Benoit Tano MD (Allergist), Serenity Spa, The Grind MPLS
- **Sun Sailor remaining:** Natalie Trimble, Nina Thompson
- **Nashville/Chicago unnamed:** ~900 emails needing name enrichment
