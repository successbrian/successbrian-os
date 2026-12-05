# Training Data Curation for LoRA Fine-Tuning

Pattern for building training datasets from multiple sources on SuccessBrianOS.

## Source Discovery

### Primary sources (already in JSONL format):
```bash
ls /tmp/*training*.jsonl
```
These are pre-built training files. Check line counts and sample content.

### Database sources:
- `people_unified.people.people` — 199M records with names
- `people_unified.people.bios` — 10K scraped bios
- `people_unified.lead_discovery.scrape_contents` — 3.7K scraped pages with normalized text
- `lead_scraper.public.enriched_leads` — 45K enriched leads
- `lead_scraper.public.deepseek_intel` — 1.1K intel extractions
- `llm_trainer.altair.gemma4_training` — 6.1K training examples

### Session data:
- `~/.hermes/state.db` — SQLite session store with FTS5 (use session_search tool)
  - Tables: `sessions` (92 sessions: 63 cli + 29 telegram), `messages` (2,715 messages: 1,472 assistant + 912 tool + 308 user)
  - Extract user→assistant pairs with tool context for real agent workflow training
- `~/.hermes/profiles/<name>/.sessions/` — JSON session transcripts per profile
- `llm_trainer.altair.gemma4_training` — 6,175 rows with JSONB `messages` column containing role/content arrays
  - Categories: infrastructure 1,727, lead_generation 1,049, lead_intel 848, enrichment 756, troubleshooting 545, general 484
  - Extract user→assistant pairs from the messages array: `for msg in messages: if msg['role']=='user'...`

### Session DB extraction (state.db):
```python
import sqlite3, json
conn = sqlite3.connect(os.path.expanduser("~/.hermes/state.db"))
conn.row_factory = sqlite3.Row
cursor = conn.cursor()
cursor.execute("""
    SELECT m.role, m.content, m.tool_calls, m.tool_name, s.source
    FROM messages m JOIN sessions s ON s.id = m.session_id
    WHERE m.role IN ('user','assistant','tool')
    ORDER BY m.session_id, m.id
""")
# Build user→assistant pairs, include tool output in assistant context
# Skip context compactions (check for "CONTEXT COMPACTION" in content)
```

### gemma4_training DB extraction:
```python
import psycopg2, json
conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='llm_trainer')
cur = conn.cursor()
cur.execute("SELECT messages, category, tags FROM altair.gemma4_training")
for row in cur.fetchall():
    messages = row[0]  # JSONB array of {role, content}
    if isinstance(messages, str):
        messages = json.loads(messages)
    # Group consecutive user→assistant turns
```

## Merging Pattern

```python
import json, random

sources = [
    ("/tmp/source_a.jsonl", "label_a"),
    ("/tmp/source_b.jsonl", "label_b"),
]
merged = []
for path, label in sources:
    with open(path) as f:
        for line in f:
            obj = json.loads(line)
            obj["source"] = label
            merged.append(obj)

random.shuffle(merged)
split = int(len(merged) * 0.9)
train, eval = merged[:split], merged[split:]

with open("train.jsonl", "w") as f:
    for ex in train: f.write(json.dumps(ex) + "\n")
```

## DB Enrichment Pattern

Pull real-world examples from PostgreSQL to supplement JSONL data:

```python
import psycopg2
conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='people_unified')
cur = conn.cursor()

cur.execute("""
    SELECT source_url, normalized_text, source_type
    FROM lead_discovery.scrape_contents
    WHERE normalized_text IS NOT NULL AND length(normalized_text) > 100
    ORDER BY random() LIMIT 50
""")
for url, text, stype in cur.fetchall():
    example = f"<|user|>\nExtract names and businesses:\n{text[:500]}\n<|end|>\n<|assistant|>\n..."
    merged.append({"text": example, "source": "db_enrichment"})
```

Always check column names first:
```sql
SELECT column_name FROM information_schema.columns 
WHERE table_schema='schema' AND table_name='table';
```

## Quality Mix Guidelines

**Coding brain** (Jul 4, 2026 — 10,441 examples):
- Agent coding sessions: 3,004 (29%)
- Business/ops knowledge: 2,553 (24%)
- Infrastructure DB records: 1,924 (18%)
- CEO decisions: 1,579 (15%)
- Librarian operations: 598 (6%)
- Live session transcripts: 201 (2%)
- DB general/overflow: 508 (5%)
- Research reasoning: 74 (1%)

**Scraping brain** (Jul 4, 2026 — 5,696 examples):
- Scraper operations: 1,966 (35%)
- Lead generation DB: 1,376 (24%)
- Lead intel DB: 1,064 (19%)
- Enrichment pipeline DB: 907 (16%)
- Real people extractions: 100 (2%)
- Search discoveries: 50 (1%)
- Organization extractions: 40 (1%)
- Scraped bios: 30 (1%)
- DeepSeek intel: 25 (<1%)
- Others: 138 (2%)

Rule of thumb: Coding brain = 40-50% domain operations + 30-40% infrastructure + 10-20% general knowledge.
Scraping brain = 30-40% scraper operations + 50-60% DB-derived real examples + 5-10% bios/intel.

## Output Format

All training data files use the Qwen-style chat format:
```
<|user|>
instruction/context here
<|end|>
<|assistant|>
response here
<|end|>
```

The `text` field contains the full conversation. The `source` field is metadata only — strip it during tokenization with `remove_columns=["text", "source"]`.
