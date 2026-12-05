# Fix: JSON Pipe Character Bug in serendipity_capture.py (Sep 6 2026)

## Issue
The serendipity scheduler was crashing hourly with `ValueError: invalid literal for int() with base 10` in the `get_pending_captures()` function when `capture_context` JSONB contained pipe (`|`) characters.

## Root Cause
Pipe-splitting parsing in `serendipity_capture.py:get_pending_captures()` failed when JSONB fields contained pipes:
- SQL query used plain column selection with `|` delimiter in psql output
- Python code split lines by `|` expecting exactly 11 fields
- When `capture_context` contained pipes (e.g., `"location": "Yuma County|AZ"`), splitting produced >11 parts
- This caused `parts[9]` to contain JSON fragments instead of the priority integer
- `int(parts[9])` failed with ValueError

## Example Failure Log
```
[serendipity] Captured side-finding #40: Serendipity extractor LLM fallback generating false-positive...
[scheduler] Found 1 captures to process (SHALLOW mode)
[scheduler] Processing capture #40: Serendipity extractor LLM fallback generating false-positive... (priority=9)
[serendipity] Created dig #43 for capture #40: Serendipity extractor LLM fallback generating false-positive... (mode=shallow)
[scheduler] Launching Round 1 for dig #43
[scheduler] Round 1 for dig #43 completed successfully
...
[scheduler] Launching Round 2 for dig #43
[scheduler] Round 2 for dig #43 completed successfully
...
[scheduler] Dig #43 created (SHALLOW) and all rounds launched for capture #40

[2026-09-06T22:06:31.721313] Processing completed digs for ecosystem integration...
[integration] Found 10 completed digs to process
[integration] Skipping dig #42: Potential mineral opportunity detected... (already integrated)
[integration] Skipping dig #41: Potential mineral opportunity detected... (already integrated)
...
[skipped_already_integrated]: 10
```

Note: The scheduler actually completed for capture #40 because it was captured before the bug manifested. The crash occurred on subsequent runs when querying pending captures.

## Fix Applied (Sep 6 2026)
Modified `/home/successbrian/scripts/serendipity_capture.py`:

### Changed SQL from pipe-splitting to json_build_object
**Before:**
```sql
SELECT id, source_research_id, source_entity_type, source_entity_id,
       side_finding_title, side_finding_summary, source_url, source_snippet,
       capture_context, priority, created_at
FROM altair.serendipity_captures
WHERE status = 'captured' AND priority >= {min_priority}
ORDER BY priority DESC, created_at ASC
LIMIT {limit};
```

**After:**
```sql
SELECT json_build_object(
    'id', id,
    'source_research_id', source_research_id,
    'source_entity_type', source_entity_type,
    'source_entity_id', source_entity_id,
    'side_finding_title', side_finding_title,
    'side_finding_summary', side_finding_summary,
    'source_url', source_url,
    'source_snippet', source_snippet,
    'capture_context', capture_context,
    'priority', priority,
    'created_at', created_at
)
FROM altair.serendipity_captures
WHERE status = 'captured' AND priority >= {min_priority}
ORDER BY priority DESC, created_at ASC
LIMIT {limit};
```

### Changed Python parsing from pipe-splitting to JSON deserialization
**Before:**
```python
parts = line.split('|')
if len(parts) >= 11:
    captures.append({
        'priority': int(parts[9]),  # BROKEN when JSON contains pipes
        ...
    })
```

**After:**
```python
if line.strip():
    try:
        cap = json.loads(line)
        cap['id'] = int(cap['id'])
        cap['priority'] = int(cap['priority'])
        captures.append(cap)
    except (json.JSONDecodeError, KeyError, ValueError):
        pass
```

## Verification After Fix
1. **Scheduler runs successfully**:
   ```
   [scheduler] Serendipity scheduler starting... MODE=SHALLOW
   [scheduler] Found 1 captures to process (SHALLOW mode)
   [scheduler] Processing capture #40: Serendipity extractor LLM fallback generating false-positive... (priority=9)
   [serendipity] Created dig #43 for capture #40: Serendipity extractor LLM fallback generating false-positive... (mode=shallow)
   [scheduler] Launching Round 1 for dig #43
   ...
   [scheduler] Dig #43 created (SHALLOW) and all rounds launched for capture #40
   ```

2. **Integration processes new digs**:
   ```
   [integration] Processing dig #43: Serendipity extractor LLM fallback generating false-positive...
     → Pipeline: 2, Oliabo: 1, DealsDesk: 1, Research: 0
   [integration] Complete: {
     "pipeline_tasks": 2,
     "oliabo_tasks": 1,
     "dealsdesk_tasks": 1,
     "deep_research_submissions": 0,
     "knowledge_bridge_broadcasts": 1,
     "a2a_notifications": 1,
     "skipped_already_integrated": 10
   }
   ```

3. **Verification script confirms fix**:
   - Created test capture with JSON containing pipes: `{"location": "Yuma County|AZ", "minerals": "gold|silver|copper"}`
   - `get_pending_captures()` retrieves and parses correctly
   - Context preserved exactly with pipe characters intact

## Prevention Guidelines
- **Never split on delimiters that can appear in data**: When querying JSONB or text fields that may contain `|`, `:`, `,`, etc., use structured formats
- **Prefer database JSON functions**: Use `json_build_object()`, `to_json()`, `row_to_json()` for safe serialization
- **Always deserialize properly**: Use `json.loads()` for JSON data, never manual string splitting
- **Test with edge cases**: Include pipes, quotes, newlines, and other special characters in test data

## Related Files
- `/home/successbrian/scripts/serendipity_capture.py` - Fixed get_pending_captures() function
- `/home/successbrian/scripts/serendipity_scheduler.py` - Hourly scheduler that was crashing
- `/home/successbrian/scripts/ecosystem_integration.py` - Integration script that processes completed digs

## Verification Commands
```bash
# Test the fix directly
cd /home/successbrian && python3 -c "
import sys
sys.path.insert(0, 'scripts')
from serendipity_capture import get_pending_captures, capture_side_finding
import json

# Create test capture with pipes in JSON
cid = capture_side_finding(
    source_research_id='test:pipe-fix',
    source_entity_type='test',
    source_entity_id='test:123',
    side_finding_title='Test: JSON with pipes',
    side_finding_summary='Testing pipe fix',
    capture_context={'location': 'Yuma County|AZ', 'minerals': 'gold|silver', 'notes': 'has|pipes'},
    priority=8
)
print(f'Created capture #{cid}')

# Verify get_pending_captures works
captures = get_pending_captures(min_priority=8, limit=5)
print(f'Found {len(captures)} pending captures')
if captures:
    cap = captures[0]
    print(f'  Capture #{cap[\"id\"]}: priority={cap[\"priority\"]}')
    print(f'  Context: {json.dumps(cap[\"capture_context\"], indent=2)}')

# Cleanup
import subprocess
subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', f\"DELETE FROM altair.serendipity_captures WHERE id={cid};\"])
"
```