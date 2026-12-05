# Recovering purged content from the AnythingLLM vector store (LanceDB)

When a purge deleted source files that had already been ingested into AnythingLLM, the TEXT survives in the vector store. This is the recovery path for "did we lose anything?" after an over-aggressive purge.

## Where the text actually lives
- **LanceDB tables**: `/home/successbrian/anything-llm/storage/lancedb/*.lance` (one dir per workspace). The `text` column holds the full chunk text. Other columns: `title`, `url`, `docAuthor`, `docSource`, `chunkSource`, `wordCount`, `vector`.
- **vector-cache** (`storage/vector-cache/*.json`) = embeddings ONLY (`{"id": ..., "values": [...]}`), no text. NOT a recovery source.
- **Postgres** (`anythingllm` DB): `document_vectors` + `cache_data` are metadata-only (no text); `workspace_documents` is just active workspace links (~720 rows, no text).

## Prerequisites
- `pylance` is required to read Lance files. The hermes-agent venv is uv-managed (no `pip` binary on PATH). Install with:
  ```
  /home/successbrian/.hermes/hermes-agent/venv/bin/python -m pip install pylance
  ```
- That venv has `pyarrow` but NOT `pandas` — do NOT use `to_pandas()`; use pyarrow `to_pylist()`.

## Reading rows (no pandas)
```python
import lancedb
db = lancedb.connect("/home/successbrian/anything-llm/storage/lancedb")
for tname in db.list_tables():            # NOT table_names() (deprecated)
    t = db.open_table(tname)
    tbl = t.to_lance().scanner().to_table()   # pyarrow Table
    titles = tbl.column("title").to_pylist()  # list
    texts  = tbl.column("text").to_pylist()
```
- `to_lance()` needs `pylance`; without it you get an import error.
- `to_pandas()` raises `ModuleNotFoundError: No module named 'pandas'` in the sandbox.

## Cross-store canonical matching (same doc across disk / vector / registry / recovered)
`canonical(name)` = lowercase → strip extension (`.json/.md/.txt/.py/.pdf/.csv`) → strip leading `raw-` prefix → strip trailing uuid (`-8hex-4hex-4hex-4hex-12hex`).
- Disk files are `{original}-{uuid}.json`: strip the uuid+json FIRST, then `canonical()` strips the inner extension.
- Vector titles are the original name (`.md`/`.py`/`.txt`).
- Use `re.sub(r'^raw-', '', t)` for the prefix — NOT `str.lstrip("raw-")`, which strips a character set (`"raw-ai_appliance".lstrip("raw-")` → `"i_appliance"`).

## Reconstruct a doc (chunks → one file)
```python
from collections import defaultdict
by_canon = defaultdict(list)
for tt, txt in zip(titles, texts):
    by_canon[canonical(tt)].append(txt)
full = "\n\n".join(c for c in by_canon[key] if c and c.strip())
open(f"{key}.txt", "w").write(full)
```
Chunks concatenate in table order (≈ ingestion order). Content is preserved even if chunk order is imperfect — the goal is "don't lose the info", not a byte-perfect reconstruction.

## Real recovery (Sep 2026)
264 docs existed ONLY in the vector store (source files gone): DEAL_DESK_SPEC.md, 00_STRATEGIC_OPERATIONS, 2026-06-12-fleet-inventory.md, scripts (ai_deal_hunter.py, deal_grader.py, build_scout.py…), and Brian's personal email drafts. Recovered to `recovered_vector_only/` (1.3 MB, 0 empty), registered in `recheck_registry` (category `vector-recovered`).

## The fix that prevents this: a cross-store inventory
Content lives in FOUR stores with nothing tying them together (disk files, LanceDB vectors, registry, recovered dirs). The durable fix is an inventory table + daily scanner that merges all four by `canonical()` title and flags gaps (`vector_only` = in vector but NOT on disk = at risk; `untracked` = on disk but unclassified). Then "find all the data" is a query, not a manual cross-check. (Table `altair.knowledge_inventory`; scanner `~/.hermes/scripts/knowledge_inventory.py`; cron `knowledge-inventory-refresh`.)
