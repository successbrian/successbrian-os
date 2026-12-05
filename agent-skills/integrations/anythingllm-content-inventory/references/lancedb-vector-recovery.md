# LanceDB Vector-Store Recovery

AnythingLLM stores ingested text in LanceDB tables, NOT in Postgres. When source files
(custom-documents/*.json) are deleted, the text survives in the vector store — it is the
recovery source.

## Locations
- Tables: /home/successbrian/anything-llm/storage/lancedb/*.lance (17 workspaces)
- Key table: `dealsdesk` = 91,754 chunks (vendor/inventory garbage AND real docs mixed)
- Embedding-only cache (no text): /home/successbrian/anything-llm/storage/vector-cache/ (~41K files) — USELESS for recovery
- Postgres is empty of text: `workspace_parsed_files` (0 rows) and `cache_data` (0 rows); `document_vectors` is metadata-only

## Prerequisite
pylance must be in the hermes-agent venv (lancedb 0.30.0's to_lance() needs it):
  /home/successbrian/.hermes/hermes-agent/venv/bin/python -m pip install pylance

## Read the text (no pandas — use pyarrow to_pylist)
```python
import lancedb
from collections import Counter
db = lancedb.connect("/home/successbrian/anything-llm/storage/lancedb")
t = db.open_table("dealsdesk")
tbl = t.to_lance().scanner().to_table()   # ALL rows
titles = tbl.column("title").to_pylist()
texts  = tbl.column("text").to_pylist()
# schema: id, url, title, docAuthor, description, docSource, chunkSource,
#         published, wordCount, token_count_estimate, text, vector
# distinct titles: Counter(titles).most_common()
```

## Cross-check disk vs vector (find vector-only docs)
For each table's distinct titles, check whether any file in custom-documents/
(uuid-stripped) matches. Titles with no disk match = `vector_only` (at risk).
`knowledge_inventory.py` automates this; its `canonical()` normalizes names by
lowercase → strip extension → strip `raw-` prefix (re.sub, NOT lstrip which is a
char-set) → strip trailing uuid.

## Data landscape (Sep 2026)
- custom-documents: 93,634 files = 89,046 raw-* sweep logs + ~4,289 real docs
- raw-* breakdown: raw-vendor 78,943 (0% email yield; "companies" were HTML/JS/CSS
  fragments + "Co" appended, e.g. "DOMCo", "GradientBasedCo"), raw-inventory 6,447
  (random strings), raw-meghan-alpha-memory 894 (100% "0 intel processed"),
  raw-learning 583 (duplicate metrics already in agent_learnings/agent_dreams)
- 24 raw-* files were REAL signal (Arc B70 decision, EPYC 7001 exclusion, vLLM SOP,
  FLEET ARCHITECTURE directive, PRIME DIRECTIVE, DealsDesk audits) — raw-* is NOT
  uniformly fluff
- ~264 docs exist ONLY in the vector store (source files gone): DEAL_DESK_SPEC.md,
  00_STRATEGIC_OPERATIONS, 2026-06-12-fleet-inventory.md, build/grader scripts,
  node-foxtrot spec, AND personal email drafts (interview follow-up, language
  lessons, life coaching)
- Generators still active (Sep 2026): "Daily Vendor Discovery Pipeline (Slot 1)"
  cron every 6h (0% yield), Meghan's memory cycle (0 intel), learn_loop, and
  `daily-knowledge-sharing-reflection` (9pm daily on oliabo-lead; prompt literally
  says "extract ONE generic concept learned, not domain-specific") — this is why
  oliabo-lead writes generic fluff: 735 files / only 17 unique dates, one date
  re-ingested 465x (re-ingestion loop bug)
- Workspace drift (Sep 2026): 16 .lance tables vs 15 workspaces; only ~6 map; 10
  orphaned (dealsdesk 91K, agent-ecosystem 2.9K, oliabo-lead-gen 188), 9 empty
  shells (a2a-hub, developer-hub, oliabo-campaign, successbrianos, ...)

## Root-cause of the garbage
The DealsDesk "Discovery Pipeline v2.0" scraped random URLs (Home Depot IR docs,
Delta PDFs, Pepper Lunch locations, NYC open data) and ran a broken entity
extractor that glued "Co" onto code fragments. Zero leads from 85K files.
