# AnythingLLM Ingestion Pipeline Fix — 2026-08-03

## Root Cause

The auto watcher watches the workspace directory (`/home/successbrian/anything-llm/workspace/`), but 541 .md documents were sitting in the collector's hotdir subdirectories (`/home/successbrian/anything-llm/collector/hotdir/workspace-files/`) and were never moved into the workspace. The auto watcher saw an empty directory and processed zero files.

Additionally, the collector entered a loop processing the same document (`meghan-alpha-memory-2026-08-04`) 33 times — likely a hash/checkpoint issue.

## Fix Steps

1. Move documents from hotdir subdirectories into workspace root:
   ```bash
   find /home/successbrian/anything-llm/collector/hotdir/workspace-files/ -name "*.md" -exec mv {} /home/successbrian/anything-llm/workspace/ \;
   ```
2. Kill looping collector and stuck auto watcher:
   ```bash
   pkill -f "node.*index.js"   # collector (PID 43887)
   pkill -f "auto_watcher.py"  # watcher (PID 32375)
   ```
3. Restart both:
   ```bash
   cd /home/successbrian/anything-llm/collector && NODE_ENV=production node index.js
   cd /home/successbrian/anything-llm && python3 auto_watcher.py
   ```
4. Verify: 483 files processed, 61 remaining, 0 errors in log, 74 LanceDB vector stores.

## Key Insight

The auto watcher only processes files in the workspace directory. Documents in the collector hotdir subdirectories are invisible to it until moved. Always check the workspace directory first when ingestion stalls.

## Collector Loop Root Cause

The collector processed `meghan-alpha-memory-2026-08-04` 33 times. Likely a hash/checkpoint issue where the collector's internal state wasn't advancing. Killing and restarting the collector resolved it.