# Gamma Worker SBOS Integration

This document describes the adaptation of gamma_worker.py from a Redis-based task worker to an SBOS-integrated real worker that pulls tasks from successbrian_os.high_volume_work_queue.

## Overview

The gamma worker was originally designed to poll Redis for gamma:ready tasks and execute stubbed work. As part of the SBOS centralization initiative, it was adapted to:

1. Pull tasks from successbrian_os.high_volume_work_queue instead of Redis
2. Execute actual shell commands (with future extensibility to other task types)
3. Update task status and results in the SBOS table
4. Run as a systemd service with automatic restarts

## Implementation Details

### Database Schema

```sql
CREATE TABLE IF NOT EXISTS successbrian_os.high_volume_work_queue (
    id BIGSERIAL PRIMARY KEY,
    task_type TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    assigned_to TEXT,
    assigned_by TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    result TEXT
);
```

### Worker Logic

The worker uses PostgreSQL's `FOR UPDATE SKIP LOCKED` to atomically claim tasks:

```sql
UPDATE successbrian_os.high_volume_work_queue
SET status = 'in_progress',
    assigned_to = %s,
    started_at = NOW(),
    updated_at = NOW()
WHERE id IN (
    SELECT id FROM successbrian_os.high_volume_work_queue
    WHERE status = 'pending'
    ORDER BY id
    FOR UPDATE SKIP LOCKED
    LIMIT %s
)
RETURNING id, description, task_type
```

### Task Execution

Currently treats description as a shell command to execute:
- Captures stdout/stderr
- Enforces timeout (CLAIM_TIMEOUT, default 600 seconds)
- Updates task with result or error
- Sets status to 'done' or 'failed'

### Systemd Service

Unit file: `/etc/systemd/system/gamma-worker.service`

Key environment variables:
- `DB_DSN=host=127.0.0.1 port=5432 dbname=ecosystem_central user=successbrian`
- `POLL_INTERVAL=5` (seconds to wait when no tasks)
- `BATCH_SIZE=10` (tasks to claim per poll)
- `WORKER_ID=gamma-worker-K11-ALPHA`

## Deployment

1. Table created in ecosystem_central database
2. gamma_worker.py updated in /root/vibecoder/vpsscripts/
3. Systemd service updated and reloaded
4. Service started and verified executing tasks

## Verification

Tasks inserted into the queue are executed and results stored:

```sql
-- Insert test task
INSERT INTO successbrian_os.high_volume_work_queue (task_type, description)
VALUES ('shell', 'date >> /tmp/gamma_worker_test.log')
RETURNING id;

-- Check execution
SELECT id, status, assigned_to, started_at, completed_at, result
FROM successbrian_os.high_volume_work_queue
WHERE id = <returned_id>;
```

## Future Extensions

1. **Task Type Dispatching**: Extend worker to handle different task_types:
   - 'shell': Execute as shell command (current)
   - 'sql': Execute via psql against ecosystem_central
   - 'http': Execute curl request
   - 'process': Run predefined processing scripts
   - 'monitor': Execute health check scripts

2. **Result Validation**: Add verification step for critical tasks
3. **Fallback Logic**: Allow workers to use local models when paid APIs fail
4. **Metrics Collection**: Track execution times, success rates, etc.

## Benefits Over Redis Implementation

1. **Centralization**: Uses SBOS as the single source of truth for task distribution
2. **Atomic Claiming**: Prevents duplicate task execution
3. **Persistence**: Task state survives worker restarts
4. **Observability**: Full history of task execution in SBOS
5. **Accessibility**: Accessible from any node with database access (Tailscale)
6. **Extensibility**: Easy to add new task types and execution paths

## Related Files

- `/root/vibecoder/vpsscripts/gamma_worker.py` - Main worker implementation
- `/etc/systemd/system/gamma-worker.service` - Systemd unit file
- `successbrian_os.high_volume_work_queue` - Task table in ecosystem_central DB