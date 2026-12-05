# Closed-Loop Auto-Repair Pattern

## Purpose
Workers must close the loop: **detect → fix → verify → complete**. A log entry or “manual execution” ticket is not a repair.

## Required Workflow

1. **Detect**: Scan logs/alerts for a stable, reproducible failure pattern.
2. **Diagnose before editing**: Verify the live schema, locate the executable source, and confirm the failing expression and data types. A SQL error alone does not prove which table or cast is correct.
3. **Fix the source**: Apply the canonical fix in the actual worker/config/query, not only in a ticket or monitoring rule.
4. **Verify**: Re-run the failing operation or an equivalent deterministic probe. Require a successful result and absence of the original error.
5. **Close and learn**: Mark the originating task completed with concrete evidence, then write the verified lesson to second_brain.

## Confidence and Escalation

- At confidence ≥ 0.90, attempt the known fix autonomously.
- If the executable source cannot be found, or diagnosis remains ambiguous, do not guess a destructive or business-changing patch. Escalate with exact evidence: table/column types, failing SQL, source location, and attempted probes.
- Do not escalate a ≥90%-confidence fix before attempting it.

## Common Failure Pattern

A recurring error may be a mismatch between an integer identifier and a UUID column. For example, `WHERE deal_id = 800127` fails when `deal_id` is UUID. Before changing it to `800127::uuid`, verify that the integer is actually the identifier for that table. It may instead belong to another table such as `deals.id` or `flip_ledger.deal_id`; the correct repair may be a type-correct join or a different column, not a blind cast.

For Python scraper errors such as `'<type>' object has no attribute 'get'`, inspect the actual response shape and normalize it at the boundary (for example, parse JSON once and reject non-object responses) instead of repeatedly calling `.get()` on strings or lists.

## Verification Checklist

- Syntax check passes.
- The exact failing query or endpoint is exercised.
- The original exception is absent.
- The expected business result is present.
- The task record records the command/query, result, and outcome.
- A second-brain entry records the verified cause and fix, not merely the error text.

## Anti-Pattern

Do not create another monitoring task for the same recurring exception while the source remains unchanged. The purpose of an executor is to repair the source and prove it works.
