# SBOS Project Harness Troubleshooting

## Common Issues and Fixes

### 1. Missing money_flow_gates/stream_gates tables
**Symptom**: `psycopg2.errors.UndefinedTable: relation "money_flow_gates" does not exist`
**Root Cause**: The harness expects these tables to exist for gate checking, but they may not be initialized in fresh environments.
**Fix**:
```sql
-- Create money_flow_gates table
CREATE TABLE IF NOT EXISTS public.money_flow_gates (
    gate_key VARCHAR(100) PRIMARY KEY,
    gate_name VARCHAR(255) NOT NULL,
    gate_type VARCHAR(50) NOT NULL,  -- revenue, milestone, compliance
    threshold NUMERIC NOT NULL,
    current_value NUMERIC DEFAULT 0,
    unit VARCHAR(50),
    status VARCHAR(20) DEFAULT 'open',  -- open, passed
    source_query TEXT,
    notes TEXT,
    checked_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create stream_gates table
CREATE TABLE IF NOT EXISTS public.stream_gates (
    id SERIAL PRIMARY KEY,
    stream_name VARCHAR(100) NOT NULL,
    gate_key VARCHAR(100) NOT NULL REFERENCES public.money_flow_gates(gate_key),
    UNIQUE(stream_name, gate_key)
);

-- Insert initial gate definitions (run once)
INSERT INTO public.money_flow_gates (gate_key, gate_name, gate_type, threshold, current_value, unit, status, source_query, notes) VALUES
-- Add your specific gate definitions here based on your streams
ON CONFLICT (gate_key) DO UPDATE SET
    gate_name = EXCLUDED.gate_name,
    gate_type = EXCLUDED.gate_type,
    threshold = EXCLUDED.threshold,
    unit = EXCLUDED.unit,
    source_query = EXCLUDED.source_query,
    notes = EXCLUDED.notes,
    updated_at = NOW();

-- Map streams to gates (run once)
INSERT INTO public.stream_gates (stream_name, gate_key) VALUES
-- Add your stream-gate mappings here
ON CONFLICT (stream_name, gate_key) DO NOTHING;
```

### 2. Gate source query column mismatches
**Symptom**: Gates show 0% progress despite actual progress, or SQL errors in harness logs
**Root Cause**: Source queries reference columns that don't exist in the actual table schema
**Common mismatches and fixes**:

| Table | Expected Column | Actual Column | Fix Example |
|-------|----------------|---------------|-------------|
| people_people | tags, location | email, notes | `WHERE email ILIKE '%helena%' OR notes ILIKE '%helena%'` |
| flip_items | sale_price, purchase_price | profit | `SELECT COALESCE(SUM(profit), 0) FROM flip_items WHERE sold_at > NOW() - INTERVAL '30 days'` |
| money_flow | commission, received_at | amount, date, description | `SELECT COALESCE(SUM(amount), 0) FROM money_flow WHERE date > CURRENT_DATE - INTERVAL '30 days' AND description ILIKE '%affiliate%'` |
| inv_inventory | estimated_value | resale_target | `SELECT COALESCE(SUM(resale_target), 0) FROM inv_inventory WHERE status = 'available'` |
| campaigns | status | is_active, display_name | `SELECT COUNT(*) FROM campaigns WHERE display_name ILIKE '%trafficstreemz%' AND is_active = true` |

**Diagnosis**: Always check actual table schemas:
```sql
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_schema = 'public' AND table_name = '<table_name>'
ORDER BY ordinal_position;
```

### 3. SBOS health check failures
**Symptom**: `SBOS health: FAIL` in harness output
**Components checked**:
1. **Stale critical tasks**: Tasks with priority='critical', status IN ('pending','in_progress'), older than 48 hours
2. **Failed systemd services**: altair-gateway.service, veracrypt.service, pgbouncer.service

**Resolution**:
- For stale critical tasks: Investigate why they're stuck, then complete or cancel them
- For missing services: In containerized/test environments, these services may be intentionally omitted
  - Option 1: Install/start the missing services if they should be present
  - Option 2: Modify the health check in `check_sbos_health()` to skip checking for absent services
  - Option 3: Accept that health will fail and focus on gate progress

### 4. Gate queries returning NULL or incorrect values
**Symptom**: Gates show 0% despite verified business progress
**Diagnosis pattern**: Test each gate's source query manually in psql

**Example - Hardware Flips Gate**:
```sql
-- What the harness runs:
SELECT COALESCE(SUM(profit), 0) 
FROM flip_items 
WHERE sold_at > NOW() - INTERVAL '30 days' 
AND flip_status = 'sold';

-- Common issues to check:
-- 1. Wrong date column: flip_items.sold_at vs listed_at/acquired_at
-- 2. Missing status filter: need flip_status = 'sold' 
-- 3. Data type issues: profit might be stored as string
-- 4. Timezone mismatches in INTERVAL calculations
```

**Example - People-based Gate (Helena Plumbers)**:
```sql
-- What the harness runs:
SELECT COUNT(*) 
FROM people_people 
WHERE email ILIKE '%helena%' OR notes ILIKE '%helena%';

-- Common issues:
-- 1. Case sensitivity: use ILIKE for case-insensitive match
-- 2. Data quality: inconsistent entry of location info
-- 3. Missing data: people may not have location in notes/email
```

### 5. Duplicate AnythingLLM document ID errors
**Symptom**: `sqlite3.IntegrityError: UNIQUE constraint failed: workspace_documents.docId`
**Root Cause**: Timestamp-based doc_id lacks sufficient precision
**Fix in harness**: Already uses `%Y%m%d-%H%M%S` format (includes seconds)
**If modifying**: Ensure any custom doc_id generation includes seconds or UUID

## Harness Development & Extension Guide

### When adding new gates:
1. **Define the gate**: Add to money_flow_gates with meaningful gate_key, name, type, threshold
2. **Write the source query**: Test it manually first in psql
3. **Map to stream**: Add entry to stream_gates for appropriate stream(s)
4. **Test**: Run harness and verify gate progresses as expected
5. **Document**: Add notes explaining what the gate measures

### When modifying existing gates:
1. **Backup**: Note current threshold/current_value
2. **Test query**: Run source query manually to verify it returns expected values
3. **Update**: Use UPDATE with WHERE gate_key = '...' 
4. **Validate**: Run harness and check gate updates correctly

### Debugging harness execution:
```bash
# Run with timeout to catch infinite loops
timeout 120 python3 /home/successbrian/.hermes/scripts/project_harness/harness.py

# Check logs for errors
tail -f /home/successbrian/logs/harness.log  # if logging enabled

# Manual testing of components
python3 -c "
import sys
sys.path.append('/home/successbrian/.hermes/scripts/project_harness')
from harness import check_gate, get_db
# Test individual functions
"
```

## Prevention Checklist
Before running the harness in a new/rebuilt environment:
- [ ] Verify money_flow_gates and stream_gates tables exist
- [ ] Confirm gate source queries match actual table schemas
- [ ] Check for stale critical tasks that might fail health check
- [ ] Validate AnytingLLM connectivity and permissions
- [ ] Review stream detection logic matches your project naming conventions

## Related References
- See `references/project-harness.md` for full harness architecture
- See `references/sbos-task-routing-schema.md` for task table details
- See `references/goal-management.md` for goal/project relationship