# SBOS Task Routing Fix — Sep 20, 2026

## Durable lesson

A task can be created successfully yet never execute when the canonical record and the live queue have different contracts. Do not treat a successful INSERT as proof of routing.

## Verified contract from the incident

- `public.sbostasks` is the canonical record: `status='pending'`, integer priority, and `worker_type` validated by the delegation-worker foreign key.
- `successbrian_os.tasks` is the execution queue: `status='backlog'`, text priority (`critical`, `high`, `medium`, `low`, `normal`), and `assigned_to`.
- The two tables have independent ID sequences. Never reuse a canonical task ID in the live queue; doing so can update an unrelated live row.
- The active dispatcher reads `successbrian_os.tasks WHERE status='backlog'`. A writer using `pending` creates an invisible task.
- Failure fallback must return to the queue's accepted requeue status (`backlog`), not the canonical status (`pending`).

## Fix procedure

1. Enumerate every writer and reader of both tables. Search for `INSERT INTO`, `UPDATE`, `SELECT`, `WHERE status`, and unqualified `tasks`.
2. Read the live schema and constraints before writing SQL. Verify columns, status values, priority types, worker fields, and sequence ownership.
3. Make the writer and every consumer agree on the live-queue contract. Patch all stale consumers in the same change set.
4. Allocate live IDs from the live sequence or `MAX(id)+1` only after checking sequence state; do not copy canonical IDs.
5. Insert the canonical row and live row in one transaction when both are required. If either write fails, roll back both.
6. Compile every changed Python file.
7. Run an end-to-end probe: create one task, verify the canonical row is `pending`, verify the live row is `backlog`, verify the worker field is valid, and confirm the dispatcher query matches the live status.
8. Check actual pickup in the database or service log. A compile pass or an INSERT count is not execution proof.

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
