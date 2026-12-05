# Iterative Cron Chaining (context_from)

For tasks that need iterative refinement over a full day — brainstorming that improves across multiple passes, each building on the last.

## Pattern

Create a chain of one-shot cron jobs where each job reads the previous job's output via `context_from`:

```python
# Step 1: Create the base job (7am start)
job_1 = cronjob(
    action="create",
    name="project-7am-initial",
    schedule="2026-06-13T07:00:00",  # one-shot at specific time
    prompt="First pass: go broad. Brainstorm 20 angles, research keywords...",
    profile="my-profile"
)

# Step 2: Re-hash jobs that build on the previous
job_2 = cronjob(
    action="create",
    context_from=[job_1_id],  # reads job_1's most recent completed output
    name="project-9am-rehash",
    schedule="2026-06-13T09:00:00",
    prompt="RE-HASH PASS. Read previous output. Challenge everything...",
)

# Step 3, 4, 5... each links to the previous
job_3 = cronjob(context_from=[job_2_id], ...)
job_4 = cronjob(context_from=[job_3_id], ...)
```

## How context_from Works

- Each job gets the **most recent completed output** of the referenced job injected into its prompt as context
- Jobs are independent — if job_3 fails, job_4 still runs (but reads stale output from job_2)
- Each job runs in a fresh session — no shared memory between them
- Output is saved to files for review (sessions can't persist state between runs)

## When to Use

- **Blog/article research** — brainstorm → narrow → second-guess → finalize
- **Competitive analysis** — gather data → validate → refine
- **Content creation** — outline → draft → rewrite → polish
- **Strategy planning** — initial plan → pressure-test → improve

## Pitfalls

- **Chain fragility** — if one job times out or produces weak output, downstream jobs have less to build on. Mitigate by:
  - Fewer, beefier jobs with bigger gaps (e.g. 7am→1pm→7pm, not hourly)
  - Each job explicitly told to save its best work to a file
  - Include recovery instructions: "If prior output was weak, redo the work yourself"
- **Parallel conflicts** — don't run the chain alongside a 15-min heartbeat for the same agent. The jobs compete for attention. Pause the heartbeat during the chain.
- **context_from references latest completed run** — if a job ran before and you're re-using the same job ID for a new schedule, it reads the OLD run's output. Use fresh job IDs for new chains.
- **Time zone** — server is America/Chicago. Schedule in CT.
