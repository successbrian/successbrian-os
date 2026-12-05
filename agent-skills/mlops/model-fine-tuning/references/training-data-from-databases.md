# Training Data Curation from PostgreSQL Databases

**Added:** Jul 4, 2026 — extracting real-world examples from Brian's operational databases to enrich training datasets.

## Available Sources

| Database | Key Tables | Content | Best For |
|----------|-----------|---------|----------|
| `people_unified` | `people.people` (199M), `people.bios` (10K), `lead_discovery.scrape_contents` (3.7K), `people.search_discoveries` (42K) | Scraped people, bios, search results | Scraping brain, name extraction |
| `lead_scraper` | `deepseek_intel` (1.1K), `enriched_leads` (45K), `name_extractions` | Intel extractions, enriched leads | Scraping brain, intel analysis |
| `llm_trainer` | `altair.gemma4_training` (6.1K), `altair.training_runs` | Agent training data, run history | Coding brain |
| `leads_db` | `lead_scraps`, `leads_raw`, `enrichment_queue` | Raw scraped leads | Scraping brain |

## Extraction Pattern

```python
import psycopg2, json

conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='people_unified')
cur = conn.cursor()

# 1. Scraped pages with content
cur.execute("""
    SELECT source_url, normalized_text, source_type
    FROM lead_discovery.scrape_contents
    WHERE normalized_text IS NOT NULL AND length(normalized_text) > 100
    ORDER BY random() LIMIT 50
""")
for url, text, stype in cur.fetchall():
    example = {
        "text": f"<|user|>\nExtract names, businesses, intel:\n\n{text[:500]}\n<|end|>\n<|assistant|>\n...",
        "source": "scrape_contents"
    }
    examples.append(example)

# 2. Bios with names
cur.execute("""
    SELECT p.first_name, p.last_name, b.bio_text
    FROM people.people p JOIN people.bios b ON b.person_id = p.id
    WHERE p.first_name IS NOT NULL AND b.bio_text IS NOT NULL
    AND length(b.bio_text) > 50
    ORDER BY random() LIMIT 30
""")

# 3. DeepSeek intel extractions
conn2 = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='lead_scraper')
cur2 = conn2.cursor()
cur2.execute("""
    SELECT raw_snippet, deepseek_analysis, intel_type, enriched_name, enriched_company
    FROM deepseek_intel
    WHERE raw_snippet IS NOT NULL OR deepseek_analysis IS NOT NULL
    ORDER BY random() LIMIT 25
""")
```

## Column Discovery

Always verify column names before querying — schemas evolve:

```python
cur.execute("""
    SELECT column_name FROM information_schema.columns
    WHERE table_schema='lead_discovery' AND table_name='scrape_contents'
""")
cols = [r[0] for r in cur.fetchall()]
```

## Pitfalls

- Column names vary across DBs — always check `information_schema.columns` first
- `search_discoveries` stores URLs/phones/emails, not raw content — use `scrape_contents` for text
- `bios` table has `person_id` FK to `people.people` — JOIN needed for names
- `deepseek_intel` has `raw_snippet` and `deepseek_analysis` (not `content`)
- **Database names**: `people_unified` (not `leads_db`) has the people pipeline tables
- **Schema names**: Tables are in `lead_discovery.`, `people.`, `lead_scraper.` — not all in `public`
- 199M rows in `people.people` means random ordering is expensive — use `LIMIT` aggressively
