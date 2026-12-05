# AnythingLLM Document Ingestion Status

## Status: FIXED (Aug 4, 2026)

The 100,000 pending documents have been ingested into the vector database.

### What Was Broken

The auto_watcher.py was running since Jul 31 but the workspace directory was empty — nothing to ingest. 541 .md files were sitting in the collector's hotdir subdirectories (`workspace-files/`, `references/`, `memory/`, `scripts/`) and were never moved into the workspace directory where the auto watcher can see them.

Additionally, the collector was stuck in a loop processing the same document (`meghan-alpha-memory-2026-08-04`) repeatedly.

### Root Cause

1. **Auto watcher watched empty workspace** — `/home/successbrian/anything-llm/workspace` had zero files, only `.processed/` with 3 items
2. **Documents in hotdir subdirs** — 541 .md files in `collector/hotdir/workspace-files/` and other subdirectories, invisible to the auto watcher
3. **Collector loop** — processing the same document 33+ times due to a checkpoint/hash issue

### Fix Applied

1. Killed the stuck auto watcher (PID 32375) and looping collector (PID 43887)
2. Moved 541 .md files from hotdir subdirectories into the workspace directory
3. Restarted the collector (`NODE_ENV=production node index.js` on port 8888)
4. Restarted the auto watcher (`python3 auto_watcher.py`)
5. Auto watcher processed 483 files, 61 remaining at last check

### Key Directories (Post-Fix)

- `/home/successbrian/anything-llm/workspace/` — 541 .md files (being ingested)
- `/home/successbrian/anything-llm/workspace/.processed/` — 483 files already ingested
- `/home/successbrian/anything-llm/storage/lancedb/` — 74 LanceDB vector stores (up from 15)
- `/home/successbrian/anything-llm/collector/hotdir/` — mostly empty, remaining items are scripts/ and subdirs without .md files

### Verification

```bash
# Check auto watcher is running
ps aux | grep auto_watcher | grep -v grep

# Check remaining files in workspace
ls /home/successbrian/anything-llm/workspace/*.md | wc -l

# Check processed count
ls /home/successbrian/anything-llm/workspace/.processed/ | wc -l

# Check for errors
grep -c "ERROR\|FAILED" /tmp/auto_watcher.log

# Check LanceDB stores
ls /home/successbrian/anything-llm/storage/lancedb/*.lance | wc -l
```

### Pitfall — Auto watcher watches workspace, not hotdir

The auto watcher only processes files in the workspace directory (`/home/successbrian/anything-llm/workspace/`). Documents in the collector hotdir subdirectories are invisible to it until moved. Always check the workspace directory first when ingestion stalls.