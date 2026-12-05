# DeepSeek Balance Hard Stop — Third Layer of Failure Detection

**Trigger:** Any DeepSeek-funded enrichment job (vera_enricher, msv_lookup, email_engagement) produces zero output despite service appearing healthy.

**Detection Procedure:**

1. **Run balance check:**
   ```bash
   bash /home/successbrian/.hermes/profiles/altair/scripts/check-deepseek-balance.sh
   ```
   - If `DEEPSEEK_STATUS=DEPROVISIONED` or balance ≤ 0: **HARD STOP** — do NOT run enrichment.
   - If balance > 0: proceed, but monitor for drain.

2. **Check `is_available` flag** in provider config — if false, do NOT run enrichment.

3. **Verify script config** — ensure `scripts/check-deepseek-balance.sh` is using correct config path (was fixed Sep 5 2026; was previously reading wrong config).

**Recovery Procedure:**

1. Top up balance at `platform.deepseek.com/account` (manual intervention required; CloudFront blocks automated API checks).
2. Re-run balance check to confirm > 0.
3. Resume enrichment pipeline.

**Pitfalls Avoided:**

- Assuming negative balance is just a forecast/warning — it is a **HARD STOP**; enrichment will halt immediately.
- Not checking `is_available` flag before running enrichment.
- Using stale balance-check script (was reading wrong config; fixed Sep 5 2026).
- Attempting to resume enrichment without topping up balance — will halt again immediately.
- Ignoring that CloudFront blocks automated balance checks — **manual top-up at platform.deepseek.com/account is the only recovery path.**

**Session Validation (Sep 8 2026):**

- DeepSeek balance −$0.35 confirmed as hard stop — `vera_enricher` throughput 0.0/100.0 tasks/hr despite process running.
- Balance-check script fixed — now correctly detects negative balance **before** enrichment runs.
- `is_available=false` halts enrichment — not a forecast; confirmed hard stop for ALL DeepSeek-funded enrichment.
- Manual top-up at `platform.deepseek.com/account` is the only recovery path; automated checks blocked by CloudFront.

**Relation to Two-Layer Cron Bug Pattern:**

This constitutes a **third layer** of failure detection alongside the two-layer cron bug pattern:

- **Layer 1:** Scheduler health — job dispatches successfully, recent `last_run_at`, status `ok`
- **Layer 2:** Script logic / table query correctness — agent executes correctly, writes to correct tables
- **Layer 3:** Dependency health — API balance/availability; services may be `healthy/running` while throughput is 0 due to upstream dependency failure

**Key Insight from Sep 2026 Session:**

> "Service healthy" ≠ "data produced". Always verify dependency health (API balance) alongside cron/scheduler health. The two-layer cron bug pattern detection procedure should be expanded to include Layer 3: run `check-deepseek-balance.sh` and verify `is_available=true` before assuming enrichment can proceed.

**Reference:** This finding is documented in the Sep 8 2026 pipeline health check session and confirmed across multiple ecosystem services (vera_enricher, msv_lookup, email_engagement all halted at negative balance).