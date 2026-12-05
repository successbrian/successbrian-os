---
name: dedup-tracking
description: Track duplicate messages with root cause + resolution proof.
tags: [dedup, outbox, chatter, root-cause, monitoring]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Duplicate Message Tracking (dedup-tracking)

## The Rule

Never just DROP a duplicate. When asked "why is X duplicating?", the answer is
always **find the root cause AND track it in a database** — not just suppress it.
A dedup that doesn't record *why* is symptom-suppression; recording the cause and
confirming the fix stopped the growth is what makes it a real fix.

## What to track

Table `public.dedup_log` in `ecosystem_central` (create if absent):

```sql
CREATE TABLE IF NOT EXISTS public.dedup_log (
    id              BIGSERIAL PRIMARY KEY,
    content_hash    TEXT NOT NULL,
    agent           TEXT NOT NULL,
    first_seen      TIMESTAMPTZ DEFAULT NOW(),
    last_seen       TIMESTAMPTZ DEFAULT NOW(),
    copy_count      INTEGER DEFAULT 1,
    root_cause      TEXT,
    resolution      TEXT,
    resolved        BOOLEAN DEFAULT false,
    resolved_at     TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_dedup_hash  ON public.dedup_log(content_hash);
CREATE INDEX IF NOT EXISTS idx_dedup_agent ON public.dedup_log(agent, resolved);
```

## Method

1. **Find the duplicates** — group the outbox by content hash, count copies:
   ```sql
   SELECT agent, md5(message_text) AS h, COUNT(*) AS copies,
          MIN(created_at) AS first, MAX(created_at) AS last
   FROM successbrian_outbox
   WHERE created_at > NOW() - INTERVAL '24 hours'
   GROUP BY agent, md5(message_text) HAVING COUNT(*) > 1
   ORDER BY copies DESC;
   ```
   Two distinct shapes mean two distinct bugs: tight span (seconds/minutes) = a
   double-write in one cycle; wide span (hours) = a re-insertion/re-escalation loop.

2. **Find the root cause** — read the FULL message text and trace the emitter. A
   message that looks script-generated but has "target 0.0" vs "target 0.0416" is a
   clue there are TWO emission paths (a script AND an LLM cron re-paraphrasing it).

3. **Backfill `dedup_log`** with root-cause classification (CASE on agent + message
   pattern), then confirm the fix by watching `open_groups` stop growing.

4. **Mark resolved** with a `resolution` string naming the actual fix.

## Root causes to expect (this ecosystem)

- **Heartbeat double-write** — agent writes 2-3x per cycle. Fix at the bridge
  (idle filter + Redis content-hash seen-set).
- **LLM cron re-paraphrase loop** — a cron job with `deliver: all` runs an agent
  that re-summarizes the same unresolved alert every cycle, bypassing any in-memory
  cooldown in the underlying script. Fix: tell the cron to respond `[SILENT]` when
  nothing changed, and add a DB-backed escalation timestamp.
- **record_sent INSERT-not-UPDATE** — delivery service INSERTs a second outbox row
  instead of UPDATEing the queued row (one `-1` + one positive per message).
- **Broken threshold** — a metric whose target mathematically always fires (e.g.
  `0.0416/hr` = a monthly goal ÷ 720h). Remove the hourly metric; keep daily/monthly.

## Pitfalls

- Don't assume the script with the matching string is the emitter — check for a
  cron job that wraps or re-phrases it. The `deliver: all` LLM cron is a common
  second path that bypasses script-level dedup.
- Verify the fix, don't declare it. `copy_count` must stop growing across two
  samples AND `resolved=true` must be set. Syntax-checks and logic-simulation are
  NOT proof the live pipeline stopped duplicating.

## Related

- `report-by-exception` — silence = healthy; report only deltas.
- `sbos-telegram-gateway` — dedup → classify → route interception layer.
- `production-alert-remediation` — fix-first routing for production alerts.
