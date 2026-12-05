## Sep 7 2026 Two-Layer Cron Bug Updates

### DealsDesk DL360 Snipe — eBay 429 Rate Limiting (Layer 2 Failure)

**Symptom**: DL360 snipe cron job runs every 6 hours (per crontab), reports `last_status: ok` with recent `last_run_at`, but produces 0 new eBay finds in 24 hours. All 3 retry attempts exhausted with HTTP 429 (Too Many Requests).

**Layer 1 (Scheduler)**: Cron entry exists and fires successfully. Job dispatches to agent. `last_status: ok`, `last_run_at` recent. Scheduler considers job healthy.

**Layer 2 (Script Logic)**: The eBay Buy Browse API returns 429 for all requests after a threshold of calls within a time window. The script's retry logic (3 retries with fixed backoff) is insufficient. All 3 retries exhaust and the job completes with no output.

**Detection**:
```python
# Check jobs.json for DL360 snipe job
import json, os
with open('/home/successbrian/.hermes/profiles/dealsdesk/cron/jobs.json') as f:
    data = json.load(f)
for j in data.get('jobs', []):
    if 'snipe' in j.get('name', '').lower() or 'dl360' in j.get('name', '').lower():
        script = j.get('script', '')
        workdir = j.get('workdir', '/home/successbrian')
        full_path = os.path.join(workdir, script) if not os.path.isabs(script) else script
        print(f"Job: {j['name']}, script: {script}, exists: {os.path.exists(full_path)}")
        print(f"  last_status: {j.get('last_status')}, last_run: {j.get('last_run_at')}")
```

**Fix Options**:
(A) Add exponential backoff between retries (e.g., 30s → 60s → 120s)
(B) Reduce cron frequency from every 6h to every 12h to avoid rate limit thresholds
(C) Add proxy rotation between eBay API calls to distribute request volume
(D) Implement eBay API quota tracking and early job termination when near limit
(E) Combine (A) + (C) for robust handling

**Pitfall**: Assuming `last_status: ok` means the job produced useful output. The two-layer bug pattern can manifest as: Layer 1 healthy, Layer 2 silent due to external API limits.

**Reference**: This session's analysis confirmed DealsDesk = 0 new eBay finds/24h (Sep 7 2026 ecosystem analysis). DL360 snipe log shows HTTP 429 rate limiting exhausting all 3 retries.

### Vera Enrichment — 0 Outbox Messages Despite Playwright Running (Layer 2 Failure)

**Symptom**: Vera's Playwright Chromium scrapers are active (8 processes visible in `ps aux`), but 0 outbox messages in 24h. The enrichment pipeline appears to be running but producing no leads.

**Layer 1 (Scheduler/Service)**: Playwright processes are running, scraper daemons active. Service health check passes.

**Layer 2 (Pipeline/Dependency)**: The enrichment pipeline has a third, unmonitored dependency layer: DeepSeek API balance. As confirmed in this session, DeepSeek balance went negative (−$0.35 @ 22:40 UTC), which is a hard stop for ALL DeepSeek-funded enrichment. Vera's enrichment pipeline uses DeepSeek LLM for lead validation, so even though scrapers run, no leads are validated and no outbox messages are queued.

**Detection**:
1. Check DeepSeek balance: `cat ~/.hermes/profiles/altair/.env | grep DEEPSEEK_STATUS` or run `scripts/check-deepseek-balance.sh`
2. Verify: Negative balance = hard stop, enrichment halts regardless of service health
3. Cross-reference: MSV spotcheck shows `new_people: 0/hr, 0/day` alongside `emails: 18/hr, 31/day` — the email pipeline (not DeepSeek-dependent) still works, but people/relative pipelines (DeepSeek-dependent) stall.

**Fix**: Top up DeepSeek balance at platform.deepseek.com/account (manual — CloudFront blocks automated checks). Balance-check script `scripts/check-deepseek-balance.sh` was fixed in this session to correctly detect negative balances before enrichment runs.

**Pitfall**: Assuming service health (Process running) = data output. The two-layer bug pattern has a third variant: service health vs dependency health. Services can be running while enrichment is blocked by external API key/auth failures.

**Reference**: This session's MSV spotcheck confirmed DEGRADED status with new_people=0 despite 8 active scrapers. Vera had 0 outbox msgs/24h. DeepSeek balance −$0.35 hard stop confirmed.

---
*Session learnings: Sep 7 2026 Altair ecosystem analysis. Cross-references: two-layer-cron-bug-pattern skill, DeepSeek API Key Standing Order, MSV diagnostic skill.*