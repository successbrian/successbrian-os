# SBOS Task Routing Fix — Sep 20, 2026

## Durable lesson

A task can be created successfully yet never execute when the canonical record and the live queue have different contracts. Do not treat a successful INSERT as proof of routing.

## Verified contract from the incident

- `public.sbostasks` is the canonical record: `status='pending'`, integer priority, and `worker_type` validated by the delegation-worker foreign key.
- `successbrian_os.tasks` is the execution queue: `status='backlog'`, text priority (`critical`, `high`, `medium`, `low`, `normal`), and `assigned_to`.
- The two tables have independent ID sequences. Never reuse a canonical task ID in the live queue; doing so can update an unrelated live row.
- The active dispatcher reads `successbrian_os.tasks WHERE status='backlog'`. A writer using `pending` creates an invisible task.
- Failure fallback must return to the queue's accepted requeue status (`backlog`), not the canonical status (`pending`).

## Root cause (Sep 20 2026)

`altair_intake.py` wrote `status='pending'` to `successbrian_os.tasks` (live queue), but all consumers (`task_dispatcher.py`, `sbos_autonomous_executor.py`, `sbos_worker.py`) queried `WHERE status='backlog'`. 

Result: 28,071 tasks sat in the live queue with status `backlog` while newly written tasks arrived as `pending` and were invisible to all three consumers.

## Fix applied (verified end-to-end)

### Files modified:
1. `/home/agents/workspace/scripts/altair_intake.py` — `write_task()` now dual-writes:
   - Canonical: `public.sbostasks` with `status='pending'`
   - Live: `successbrian_os.tasks` with `status='backlog'`, independent ID from live sequence

2. `/home/agents/workspace/task_dispatcher.py` — `grab_task()` reads `WHERE status='backlog'`, failure fallback sets `status='backlog'`

3. `/home/successbrian/scripts/sbos_autonomous_executor.py` — `grab_task()` reads `WHERE status='backlog'`

4. `/home/successbrian/scripts/sbos_worker.py` — `poll_and_execute()` reads `WHERE status='backlog'`, `claim_task()` uses `AND status='backlog'`

### Verification results (all 10 checks passed):
- ✅ Both scripts compile cleanly
- ✅ `public.sbostasks` 24 columns validated
- ✅ `successbrian_os.tasks` 17 columns validated  
- ✅ Live queue has `backlog` status
- ✅ ID spaces decoupled (canonical max=15626 < live max=61508)
- ✅ Task 15622 in canonical with status `pending`
- ✅ Task 15622 in live with status `backlog`
- ✅ Worker type `altair` valid in `delegation_worker_types`
- ✅ Dispatcher reads `backlog` (not `pending`)
- ✅ Intake writes `backlog` to live queue
- ✅ Failure fallback resets to `backlog`

### Live proof:
Task 589 ("Build competitor affiliate discovery + tracking") was `backlog`, claimed `in_progress` by `altair` — confirmed execution pipeline works.

## Anti-patterns

- Do not write only to `public.sbostasks` when the execution layer reads `successbrian_os.tasks`.
- Do not write only to `successbrian_os.tasks` and assume the canonical registry is updated.
- Do not reuse IDs across independent tables.
- Do not patch one dispatcher while another worker still polls the old status.
- Do not call a task fixed until a real queued row is claimed or the exact live pickup path is verified.

## Reusable verification checklist

- [ ] Canonical and live schemas inspected
- [ ] All readers/writers enumerated
- [ ] Status contract documented and aligned
- [ ] Priority type mapped correctly
- [ ] Worker field validated against `delegation_worker_types`
- [ ] Independent ID spaces verified
- [ ] Changed Python files compile
- [ ] Probe task exists in both tables with expected statuses
- [ ] Dispatcher/worker query matches the probe status
- [ ] Actual pickup or completion transition observed