---
name: postgres-batch-insert-patterns
description: "Use when batch inserting into Postgres. Temp table + COPY."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [postgresql, batch-insert, copy, temp-table, dedup, etl]
    related_skills: [fresno-cron-execution, fresno-scout-cycle, postgres-oliabo-inserts]
---

# PostgreSQL Batch Insert Patterns

Proven patterns for high-volume deduplicated inserts into PostgreSQL from cron-mode agents. Hard-learned from Fresno prospecting cycles (Aug 2026).

## Pattern 1: Temp Table + COPY (Single Session Required)

**Critical pitfall:** `CREATE TEMP TABLE ... ON COMMIT DROP` + `\copy` **must run in the same psql session**. Temp tables are session-scoped. If you create the table in one subprocess and COPY in another, the table won't exist.

### ❌ Broken Pattern (multi-subprocess)
```python
# Step 1: Create temp table
subprocess.run(["psql", "-c", "CREATE TEMP TABLE _t (...) ON COMMIT DROP;"])

# Step 2: COPY data (FAILS - different session!)
subprocess.run(["psql", "-c", "\\copy _t FROM STDIN;"], input=data)
```

### ✅ Working Pattern (single psql process)
```python
# Write full script to file, execute once with stdin for COPY
script = """
BEGIN;
CREATE TEMP TABLE _new_leads (first_name text, last_name text, ...) ON COMMIT DROP;
\copy _new_leads FROM STDIN;

INSERT INTO target_table (...)
SELECT n.* FROM _new_leads n
WHERE NOT EXISTS (SELECT 1 FROM target_table t WHERE ...);

COMMIT;
"""

with tempfile.NamedTemporaryFile(mode='w', suffix='.sql', delete=False) as f:
    f.write(script)
    script_path = f.name

proc = subprocess.Popen(
    ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "db",
     "-v", "ON_ERROR_STOP=1", "-f", script_path],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
stdout, stderr = proc.communicate(input=copy_data, timeout=300)
```

### COPY Data Format
```python
# Tab-delimited, newline-separated, escape tabs/newlines in values
copy_lines = []
for lead in leads:
    safe_first = lead['first'].replace('"', '""').replace('\t', ' ').replace('\n', ' ')
    safe_last = lead['last'].replace('"', '""').replace('\t', ' ').replace('\n', ' ')
    copy_lines.append(f"{safe_first}\t{safe_last}\t{lead['city']}\tCA\t{lead['occupation']}\t{lead['email']}\t{lead['phone']}\t{lead['score']}")

copy_data = "\n".join(copy_lines)
```

## Pattern 2: Batch INSERT with RETURNING id (for pipeline linking)

```sql
INSERT INTO people.people (...)
SELECT n.* FROM _new_leads n
WHERE NOT EXISTS (SELECT 1 FROM people.people p WHERE ...)
RETURNING id, first_name, last_name, city;
```

**Parsing RETURNING output with `-tA` flag:**
```python
# psql -tA returns: id|first_name|last_name|city
lines = stdout.strip().split('\n')
person_ids = []
for line in lines:
    parts = line.split('|')
    if len(parts) >= 4:
        try:
            pid = int(parts[0].strip())
            person_ids.append((pid, parts[1].strip(), parts[2].strip()))
        except (ValueError, IndexError):
            pass
```

## Pattern 3: Pipeline Linking (Batch)

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country, entry_method, notes)
SELECT p.id, 'pipeline_name', 'suspect', p.lead_score, LOWER(p.city), p.state, p.country,
       'batch_entry_method', 'Batch inserted leads'
FROM people.people p
WHERE p.id IN (123, 456, 789)
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pl WHERE pl.person_id = p.id AND pl.pipeline = 'pipeline_name');
```

## Pattern 4: Deduplication at Insert Time

```sql
INSERT INTO target (...)
SELECT n.* FROM _new_leads n
WHERE NOT EXISTS (
    SELECT 1 FROM target t
    WHERE LOWER(t.first_name) = LOWER(n.first_name)
      AND LOWER(t.last_name) = LOWER(n.last_name)
      AND LOWER(t.city) = LOWER(n.city)
      AND t.state = n.state
);
```

**Performance:** Uses indexes on `lower(first_name)`, `lower(last_name)`, `lower(city)`, `state`.

## Pattern 5: people_unified Schema (Fresno/Oliabo)

```sql
-- people.people columns (NOT full_name, NOT notes, NOT phone)
first_name, last_name, source, sources[], city, state, country,
whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result,
searxng_date, searxng_result, tags[], deceased, birthdate, extra_data (jsonb),
created_date, last_contact, mlm_companies[], status, occupation,
smoker, diabetic, weightloss, pain, interests[], last_processed_by,
enriched_at, relationship_to_deceased, vera_date, vera_result

-- Phone numbers go in SEPARATE table:
INSERT INTO people.phones (person_id, phone, phone_type, source) VALUES (...);

-- Pipeline linking:
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country, entry_method, notes, date_entered)
VALUES (...);
```

**Critical constraints:**
- `pipelines.status` CHECK constraint: ONLY `'suspect'`, `'prospect'`, `'customer'`, `'downline'`, `'upline'`, `'crossline'`, `'closed_won'`, `'closed_lost'`, `'dormant'`, `'never_approached'` — **NO `'new'`**
- `people.people` has NO `notes` column — use `extra_data` jsonb
- `people.people` has NO `phone` column — use `whatsapp` or `people.phones` table
- `pipelines` has NO `source` column — use `entry_method`

## Pattern 6: NPI Saturation Spot-Check (Fast Verification)

```python
# Instead of full crawl, spot-check 3 cities × 3 taxonomies
CITIES = ["fresno", "clovis", "madera"]
TAXONOMIES = ["chiropractor", "nutritionist", "massage therapist"]

tested = existing = 0
for city in CITIES:
    for tax in TAXONOMIES:
        results = fetch_npi(city, tax, limit=200)
        for prov in results:
            npi = str(prov.get("number", ""))
            first = prov.get("basic", {}).get("first_name", "").strip()
            last = prov.get("basic", {}).get("last_name", "").strip()
            if not first or not last or not npi:
                continue
            tested += 1
            exists = pg(f"SELECT COUNT(*) FROM people.people WHERE LOWER(first_name)='{first.lower()}' AND LOWER(last_name)='{last.lower()}' AND state='CA' AND LOWER(city) IN (...) LIMIT 1;")
            if int(exists or 0) > 0:
                existing += 1
            else:
                new += 1
        time.sleep(0.15)

# If tested == existing → 100% saturated
```

**Verified (Aug 29, 2026):** 286 tested, 286 existing, 0 new → pipeline saturated in ~2 minutes.

## Pattern 7: Orphan Reconciliation (NOT IN Subquery)\n\n```sql\n-- Fast: NOT IN against indexed pipelines table (not JOIN against 200M people.people)\nINSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score, entry_method, date_entered)\nSELECT p.id, 'pipeline', 'suspect', p.city, p.state, p.lead_score, 'orphan_recon', NOW()::date\nFROM people.people p\nWHERE p.state = 'CA' AND LOWER(p.city) IN ('fresno','clovis',...)\n  AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'pipeline')\nLIMIT 500;\n```\n\n**Why fast:** Subquery returns ~750K IDs; PostgreSQL uses hash anti-join. `pipelines` has `person_id` index + `state`/`city` columns.\n\n### Enhanced Pattern: Batched Orphan Reconciliation for Cron Safety (Sep 2026)\n\nWhen orphan reconciliation yields thousands of leads, process in batches to avoid statement timeouts and provide progress visibility:\n\n```bash\n# Batched orphan reconciliation - processes 500 leads at a time\n# Safe for cron mode: visible progress, avoids timeouts, check-pointable\nBATCH_SIZE=500\nTOTAL_INSERTED=0\n\nwhile true; do\n  # Insert batch and get count of inserted rows\n  INSERTED=$(psql -h 127.0.0.1 -U memory_writer -d people_unified -tA -c \"\n    INSERT INTO people.pipelines\n        (person_id, pipeline, status, lead_score, city, state, country, entry_method, date_entered, created_at, updated_at)\n    SELECT\n        p.id, 'oliabo_nashville', 'suspect', p.lead_score, LOWER(p.city), p.state, p.country,\n        'orphan_reconciliation_batch', NOW(), NOW(), NOW()\n    FROM people.people p\n    WHERE p.state = 'CA'\n      AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')\n      AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_nashville')\n    LIMIT $BATCH_SIZE\n    RETURNING person_id;\n  \" | wc -l)\n  \n  # Break if no more leads to insert\n  if [ \"$INSERTED\" -eq 0 ] || [ -z \"$INSERTED\" ]; then\n    echo \"Orphan reconciliation complete: $TOTAL_INSERTED total leads inserted\"\n    break\n  fi\n  \n  TOTAL_INSERTED=$((TOTAL_INSERTED + INSERTED))\n  echo \"Batch complete: $INSERTED leads inserted (running total: $TOTAL_INSERTED)\"\n  \n  # Optional: Add verification check every 5 batches\n  if [ $((TOTAL_INSERTED / BATCH_SIZE)) -gt 0 ] && [ $((TOTAL_INSERTED / BATCH_SIZE)) % 5 -eq 0 ]; then\n    # Run quick verification - check 5 random recent inserts\n    psql -h 127.0.0.1 -U memory_writer -d people_unified -tA -c \"\n      SELECT p.first_name || ' ' || p.last_name as name, p.city, p.lead_score\n      FROM people.pipelines pl\n      JOIN people.people p ON p.id = pl.person_id\n      WHERE pl.pipeline = 'oliabo_nashville'\n        AND pl.entry_method = 'orphan_reconciliation_batch'\n        AND pl.date_entered >= NOW() - INTERVAL '5 minutes'\n      ORDER BY RANDOM()\n      LIMIT 5;\n    \"\n  fi\ndone\n\n# Final verification\npsql -h 127.0.0.1 -U memory_writer -d people_unified -tA -c \"\n  SELECT \n    COUNT(*) as total_inserted,\n    COUNT(CASE WHEN p.primary_email IS NOT NULL AND p.primary_email != '' THEN 1 END) as with_email,\n    MIN(p.lead_score) as min_score,\n    MAX(p.lead_score) as max_score\n  FROM people.pipelines pl\n  JOIN people.people p ON p.id = pl.person_id\n  WHERE pl.pipeline = 'oliabo_nashville'\n    AND pl.entry_method = 'orphan_reconciliation_batch'\n    AND pl.date_entered >= NOW() - INTERVAL '1 hour';\n\"\n```\n\n**Verified Results (Sep 3, 2026 - Nashville scout executing Fresno orphan reconciliation):**\n- Batch size: 500\n- 5 batches processed\n- Total inserted: 2,462 Fresno metro CA leads\n- Email yield: 0% (expected - NPI-sourced leads are phone-only)\n- Lead score range: 30-40 (preserved from source data)\n- Processing time: ~4 minutes\n- Final pipeline count: 937,623 (up from 935,161)\n\n**Reference:** `references/sep3-2026-nashville-fresno-orphan-reconciliation.md` — Full session logs and verification queries\n\n## Pattern 8: Duplicate Pipeline Link Cleanup\n
```sql
DELETE FROM people.pipelines
WHERE id IN (
  SELECT id FROM (
    SELECT id, ROW_NUMBER() OVER (PARTITION BY person_id, pipeline ORDER BY created_at) as rn
    FROM people.pipelines
    WHERE pipeline = 'pipeline_name'
  ) t WHERE rn > 1
);
```

**Verified (Aug 29, 2026):** 7,658 duplicates removed in <5s.

## References

| File | Content |
|------|---------|
| `references/npi-saturation-spotcheck.md` | NPI spot-check pattern details |
| `references/temp-table-copy-session-scope.md` | Temp table session scope pitfall and fix |
| `references/people-unified-schema-pitfalls.md` | Schema gotchas for people_unified inserts |
| `scripts/npi_saturation_check.py` | Runnable NPI saturation verification script |
| `scripts/batch_insert_template.sql` | Template for temp table + COPY + INSERT batch |