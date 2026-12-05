# Dossier Extraction (Jun 2026)

Pattern for extracting emails/phones from JSONB arrays in `lead_scraper.lead_dossiers`.

## The Approach

1. **Export all dossiers to TSV** using `\COPY` via `sudo -u postgres` (superuser)
2. **Read TSV in Python**, parse JSONB arrays, match names to `people.people`
3. **Batch INSERT** in groups of 500 with `ON CONFLICT DO NOTHING`

## Why Not Individual INSERTs

Each psql subprocess call takes ~0.5s round-trip. With 4,800+ dossiers each having up to 90 emails, individual INSERTs would take 30+ minutes. Batch INSERTs (500 values per statement) finish in ~10s.

## Why Match Rate Is Low

Dossiers reference the old `lead_scraper.people` table (~1.3M records) via UUIDs. The new `people.people` table (1.77M records) shares very few names — only ~1% matched in production. This is by design: the two databases had different people populations.

## Code

The production script lives at:
`~/.hermes/profiles/altair/scripts/extract_dossiers.py`

Key section:
```python
# Load TSV
with open('/tmp/dossiers.tsv') as f:
    lines = f.read().strip().split('\n')

# For each dossier: parse name, find person, extract emails/phones
for line in lines:
    parts = line.split('\t')
    name = parts[0].strip()
    # ... name parsing, person lookup ...
    
    emails = json.loads(parts[1])  # JSON array
    phones = json.loads(parts[2])  # JSON array
    
    # Batch collect
    email_upserts.append(f"({pid}, '{email}', 'dossier')")
    phone_upserts.append(f"({pid}, '{pc}', 'dossier')")

# Batch INSERT
for i in range(0, len(email_upserts), 500):
    batch = email_upserts[i:i+500]
    exec(f"INSERT INTO people.emails (person_id, email, source) VALUES {','.join(batch)} ON CONFLICT DO NOTHING")
```

## Results (Jun 15, 2026 — Complete Run)

- 4,867 dossiers exported
- 50 matched to people in `people.people` (1%)
- 1,893 new emails inserted
- 420 new phones inserted (limited by missing `source` column on `people.phones` — see main SKILL.md pitfall)

## Results (Jun 15, 2026 — Partial Run, Schema-Drop Kill)

A re-run found 4,745 dossiers but was killed mid-stream (exit -1) when `DROP SCHEMA lead_scraper CASCADE` ran in the foreground. Despite the interrupt:

- 26 people matched (partial — script hadn't gotten through all dossiers)
- 2,280 new emails inserted
- 7,546 new phones inserted

**Why partial recovery worked:** The script inserts each email/phone immediately and independently. When the PG connection died, whatever had been committed stayed committed. The `ON CONFLICT DO NOTHING` clause meant no duplicates were created when re-run.

**What was lost:** The completion marker (`people.migration_dossiers` table was empty), and any dossiers not yet processed by the loop iteration. No way to know exactly how many — the old DB's schema was gone.

**Lesson:** Don't background-extract from a source you're about to drop. If you must, run extraction in foreground with a generous timeout, or copy the source data to a temp table first.

## Remaining Unextracted Sources (Jun 15, 2026)

After `ecosystem_central.lead_scraper.lead_dossiers` was dropped, these sources still hold extractable enrichment data:

| Source DB | Table | Rows | Coverage |
|-----------|-------|------|----------|
| `lead_scraper` | `enriched_leads` | 45,870 | 2,922 with names, 1,700 with emails, 107 phones, JSONB enrichment_data |
| `leads_db` | `leads_enriched` | ? | Needs access check |
| `leads_db` | `couple_enrichment` | ? | Couple-level enrichment data |
| `leads_db` | `intel_buffer` | ? | Gamma-era intel buffer |
