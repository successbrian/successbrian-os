# Enrichment Queue Depth Checklist — Oct 26 2026

## Queue Tables for Heartbeat Queue Depth Check

When running the enrichment-people heartbeat, check these queues for depth:

### ✅ qwen_task_queue
- **Location**: `ecosystem_central.successbrian_os.qwen_task_queue`
- **Status field**: `status = 'pending'`
- **Query**: `SELECT COUNT(*) FROM successbrian_os.qwen_task_queue WHERE status='pending';`
- **Current depth (Oct 26 01:32 CDT)**: 12 pending
- **Note**: Connect with `-d ecosystem_central -U successbrian` — NOT database `successbrian_os`

### ✅ raw_dump_enrichment_queue
- **Location**: `ecosystem_central.public.raw_dump_enrichment_queue`
- **Status field**: `status = 'pending'`
- **Query**: `SELECT COUNT(*) FROM public.raw_dump_enrichment_queue WHERE status='pending';`
- **Current depth (Oct 26 01:32 CDT)**: 64 pending

### ❌ msv_queue — DOES NOT EXIST
- The heartbeat checklist references `public.msv_queue` for queue depth
- **This table does not exist** on the current system
- When checking queue depth: skip msv_queue, note "msv_queue absent" in blockers

## Updated Heartbeat Queue Depth Check
Replace the old single-check pattern with this three-part check:

```sql
-- Check 1: qwen_task_queue
SELECT COUNT(*) FROM ecosystem_central.successbrian_os.qwen_task_queue WHERE status='pending';

-- Check 2: raw_dump_enrichment_queue
SELECT COUNT(*) FROM ecosystem_central.public.raw_dump_enrichment_queue WHERE status='pending';

-- Check 3: Note msv_queue does not exist
-- Do NOT query msv_queue
```

## Blockers Field Format
In enrichment_throughput_history.blockers, include queue status:
"msv_queue absent; qwen_task_queue 12 pending; raw_dump_enrichment_queue 64 pending"

## Sources
- Cron enrichment heartbeat run, Oct 26 2026, 01:32 CDT
- Live psql queries on ecosystem_central database