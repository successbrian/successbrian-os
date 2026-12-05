# DealsDesk Cron Delivery Audit

## The Core Problem

DealsDesk cron jobs **run successfully** but results never reach Brian. The jobs complete, find deals, grade them — then the output vanishes into a delivery dead-end.

## Diagnostic Pattern

When Brian says "I'm not getting eBay offers / snipe alerts":

### Step 1: Verify the jobs are running

Check `cron/jobs.json` for each job's `last_run_at`, `last_status`, and `last_error`. All jobs showing `"last_status": "ok"` means the script/agent ran. Check `last_delivery_error` for the smoking gun.

### Step 2: Identify the delivery kill switch

Look at `deliver` + `origin` fields per job:

```
"deliver": "origin"
"origin": null
```

This combination = **output goes nowhere**. The scheduler sends the response to "origin" (the channel where the cron job was created), but if `origin` is null (job was created via API or internal process, not from a user chat), the scheduler logs:
```
WARNING cron.scheduler: Job 'XXXXXXXXXXXX': no delivery target resolved for deliver=origin
```

### Step 3: Check what delivery targets actually work

Inspect `channel_directory.json` at the profile root:
```json
{
  "platforms": {
    "telegram": ["1116052367"]
  }
}
```

This tells you the gateway CAN deliver to Telegram. The gap is that cron jobs reference `deliver: origin` instead of explicitly targeting Telegram.

### Step 4: Check for rate-limiting compounding

Free-tier models (poolside/laguna-m.1:free on OpenRouter/kilo) get 429 rate-limited. The agent.log will show:
```
Streaming failed before delivery: Error code: 429
```

This means even if delivery was configured, the output never streamed. The job completed but the model was mid-stream when the rate limit hit, so no final message was sent.

## The Fix

**Option A — Patch each cron job's deliver field** (per-job fix):
For each job in `cron/jobs.json`, change:
```
"deliver": "origin",
"origin": null
```
to:
```
"deliver": "telegram:1116052367",
```

**Option B — Pause + recreate jobs from a session that has an origin** (cleaner):
Delete the orphaned jobs, recreate them from within a Telegram chat session with Brian so `origin` gets set to the Telegram chat ID automatically.

**Option C — Switch to script-only jobs** with explicit delivery:
Convert these to `no_agent: true` + `script: ...` pattern with a Python script that uses requests/webhook to deliver directly to Telegram. Most reliable, no delivery-config dependency.

## Current Inventory (as of Jul 16, 2026)

| Job Name | Status | Delivery | Issues |
|----------|--------|----------|--------|
| dealsdesk-cycle | ok | BROKEN (origin=null) | Rate limited Jul 15-16 |
| dealsdesk-daily | ok | BROKEN (origin=null) | — |
| dealsdesk-weekly | ok | BROKEN (origin=null) | — |
| ddr4-harvest-scan | ok | BROKEN (origin=null) | — |
| broad-arbitrage-scan | ok | BROKEN (origin=null) | — |
| mini-pc-recipient-scan | ok | BROKEN (origin=null) | — |
| category-auction-sweep | ok | BROKEN (origin=null) | — |
| ai-inference-deal-hunter | ok | Local only | — |
| pallet-scraper | ok | Local only | — |
| daily-listing-verification | error | BROKEN (origin=null) | Script not found |
| actionable-12h-check | ok | BROKEN (origin=null) | — |
| hidden-supplier-discovery | ok | Local only | — |
| reddit-sourcing-intel | ok | Local only | — |
| returns-pallet-monitor | ok | Local only | — |
| bosgame-daily-hunt | ok | Local only | — |
| ddr5-pricing-verify | ok | Local only | — |
| morning-report-630am | ok | BROKEN (origin=null) | — |
| dealsdesk-huddle-930am | ok | BROKEN (origin=null) | — |
| dealsdesk-huddle-530pm | ok | BROKEN (origin=null) | — |

Jobs marked "Local only" use `deliver: "local"` — output goes to the gateway console, not to Brian.

## Why This Happened

DealsDesk cron jobs were likely created programmatically or via API, not from an interactive chat session where Brian was present. When a cron job's `origin` is set during creation from an interactive session, it gets the correct chat ID. Jobs created via:
- The `cronjob` tool's API (programmatic) → origin stays null
- Shell scripts or internal processes → origin stays null
- Interactive Telegram chat → origin is set correctly

## Prevention

When creating new cron jobs that should deliver to Brian:
1. Run the creation from within a Telegram chat with Brian
2. Or explicitly set `deliver: "telegram:1116052367"` in the jobs.json
3. After creation, verify `last_delivery_error` is not set on the next run
