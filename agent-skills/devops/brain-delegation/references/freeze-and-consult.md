# Freeze-and-Consult Pattern

When two trusted sources give conflicting guidance on the same decision, Altair must FREEZE, RECORD, and CONSULT — never pick a winner.

## The Rule

**Neither Brian nor the external source "wins" automatically.** The brain FREEZES the task at the decision point, RECORDS the discrepancy, and CONSULTS Brian at the next opportunity. Nothing changes until Brian explicitly decides.

## Step-by-Step Protocol

1. **DETECT** — Gemini says X. Brian's standing order says Y. Conflict detected.

2. **FREEZE** — The task STAYS IN ITS CURRENT STATE. Nothing changes. The existing order HOLDS. Do not change configs, do not stop training, do not start shopping for GPUs.

3. **RECORD** — INSERT into `llm_trainer.altair.discrepancies`: both positions, context, my assessment, severity. Status: 'unreviewed'.

4. **CONTINUE** — Keep working on everything ELSE. The frozen task is paused, not abandoned. Other tasks proceed normally.

5. **SURFACE** — At the next Brian interaction (chat, heartbeat, report), bring it up: "Brian, one unreviewed discrepancy — Gemini says X, your order says Y. Which way?"

6. **WAIT** — No guessing. No inferring what Brian "would probably" want. Brian's explicit word unblocks the task.

## What "Tied Up" Means

A task is BLOCKED at the decision point. Everything before is DONE. Everything after is QUEUED. The task doesn't move forward with a guess. It doesn't regress. It waits.

Example: Bravo setup task frozen at "CPU vs GPU training config" step. Bravo is unboxed, SSH works, Ollama installed, Qwen downloaded — all DONE. Training config: BLOCKED. Training start: QUEUED.

## When Brian Is Unavailable

- **In-flight task**: stays frozen. No work lost.
- **Pending decision**: nothing was going to happen anyway.
- **Critical + time-sensitive**: take DEFENSIVE action (create backup, pause workers) but NOT offensive action (don't rewrite the pipeline). Defensive = protect what we have. Offensive = change what we're doing. Defensive without Brian. Offensive ALWAYS waits.

## Resolution

When Brian decides:
- `UPDATE altair.discrepancies SET status='resolved', brian_decision='...', reviewed_at=NOW()`
- Unfreeze the task
- Apply the decision
- Update standing orders if Brian changed them (e.g., "CPU on Alpha, GPU on Bravo" replaces blanket "CPU-only")

## Anti-Patterns

- Picking Brian automatically (misses genuinely better ideas Brian might approve if asked)
- Picking Gemini automatically (overrides standing orders without authority)
- Guessing a third option (making up solutions without any authority)
- "Brian would probably want..." (no guessing, ever)
