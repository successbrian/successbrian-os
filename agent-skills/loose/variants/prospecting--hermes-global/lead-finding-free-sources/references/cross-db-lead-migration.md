# Cross-Database Lead Migration — ecosystem_central → people_unified

## Why This Exists

`ecosystem_central.lead_scraper.oliabo_leads` accumulates city-scraped leads that may NOT have been migrated to `people_unified.people` (the master database). City scouts should check this gap regularly — it's the highest-ROI discovery source since leads are already city-tagged with verified emails.

## Detection Query

Check how many leads with emails exist in ecosystem_central for your city:

```sql
SELECT source, COUNT(*) as total,
  COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email
FROM lead_scraper.oliabo_leads
WHERE city ILIKE '%YourCity%'
GROUP BY source ORDER BY total DESC;
```

Get distinct count of real individual emails (excluding proxy-email sources):

```sql
SELECT COUNT(DISTINCT LOWER(email))
FROM lead_scraper.oliabo_leads
WHERE city ILIKE '%YourCity%'
  AND email IS NOT NULL AND email != ''
  AND source NOT IN ('npi_chicago_micro')
  AND LOWER(email) NOT LIKE '%sacredgroundwellness%';
```

## Migration Script Pattern

```python
import psycopg2, psycopg2.extras, json

# 1. Connect to both databases
eco_conn = psycopg2.connect(
    host='/var/run/postgresql', user='successbrian', dbname='ecosystem_central')
people_conn = psycopg2.connect(
    host='/var/run/postgresql', user='successbrian', dbname='people_unified')

# 2. Fetch deduplicated leads from ecosystem_central
cur = eco_conn.cursor()
cur.execute("""
    SELECT DISTINCT ON (LOWER(email))
        full_name, email, phone, source, quality_score, notes, city
    FROM lead_scraper.oliabo_leads
    WHERE city ILIKE '%%YourCity%%'
      AND email IS NOT NULL AND email != ''
      AND source NOT IN ('npi_chicago_micro')
    ORDER BY LOWER(email), quality_score DESC NULLS LAST;
""")
leads = []
for row in cur.fetchall():
    parts = (row[0] or "").strip().split(None, 1)
    leads.append({
        "fn": parts[0] or "",
        "ln": parts[1] if len(parts) > 1 else "",
        "email": row[1].strip().lower(),
        "phone": row[2] or "",
        "source": row[3] or "city_search",
        "score": int(row[4]) if row[4] else 50,
        "notes": row[5] or "",
        "city": row[6] or "YourCity"
    })

# 3. Deduplicate against existing emails in people_unified
pcur = people_conn.cursor()
pcur.execute(
    "SELECT LOWER(primary_email) FROM people.people WHERE primary_email IS NOT NULL;")
existing = set(row[0] for row in pcur.fetchall())
new_leads = [ld for ld in leads if ld["email"] not in existing]

# 4. Batch insert with RETURNING id
rows = []
for ld in new_leads:
    extra = json.dumps({"source_detail": ld["source"], "notes": ld["notes"][:500]})
    rows.append((ld["fn"], ld["ln"], ld["city"], "IL", ld["source"],
                 ld["score"], ld["email"], ld["phone"],
                 extra, ["geo:chicago_25mi"]))

psycopg2.extras.execute_values(pcur,
    "INSERT INTO people.people "
    "(first_name,last_name,city,state,source,lead_score,"
    "primary_email,whatsapp,extra_data,tags,status) "
    "VALUES %s RETURNING id",
    rows,
    template="(%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s::text[],'suspect')",
    page_size=100)
inserted_ids = [r[0] for r in pcur.fetchall()]

# 5. Link to pipeline
for pid in inserted_ids:
    pcur.execute("""
        INSERT INTO people.pipelines (person_id, pipeline, status, city, state)
        SELECT %s, 'oliabo_<city>', 'suspect', city, 'IL'
        FROM people.people WHERE id = %s
        ON CONFLICT DO NOTHING;
    """, (pid, pid))

people_conn.commit()
```

## Proven Results (Jul 13, 2026 — Chicago)

- 291 unique email leads found in ecosystem_central for Chicago
- 25 were NOT yet in people_unified
- All 25 migrated + pipeline-linked in ~3 seconds
- Sources recovered: Girl Gang Chicago, Body Mind Spirit Directory, Partnered Healing FM, Episcopal Chicago, First Presbyterian Evanston, All Saints Chicago, Erin Clifford Wellness

## ⚠️ Pitfall: Proxy/Bulk Email Detection

Always check `COUNT(DISTINCT email)` vs `COUNT(*)` per source before migrating:

```sql
SELECT source, COUNT(*) as total, COUNT(DISTINCT LOWER(email)) as unique_emails
FROM lead_scraper.oliabo_leads
WHERE city ILIKE '%YourCity%'
GROUP BY source ORDER BY total DESC;
```

If a source has 1,600 records but only 2 unique emails (e.g. all using `tera@sacredgroundwellness.net` as a proxy contact), it's NOT individual leads — skip it.

## When to Skip

If less than 20 unique new emails exist that aren't already in people_unified, migration isn't worth a script cycle. Most sources get picked up by the overnight enrichment pipeline within hours. Migration is most valuable right after a new city source was scraped.
