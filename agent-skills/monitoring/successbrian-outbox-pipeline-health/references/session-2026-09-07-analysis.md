# Session reference: Sep 7 :30 past analysis

## Observed state

- `successbrian_outbox.telegram_message_id = -1`: 14,836 stuck rows
  - Oldest: 2026-08-28 03:45:55-05
  - Newest: 2026-09-07 07:37:34-05
  - Top agents: meghan-alpha (14,668), altair (162), real-estate-lead (2)
- Telegram `getUpdates` returning HTTP 409 continuously since 00:35 CDT
- `sendMessage` outbound delivery functional despite 409
- DealsDesk silent: 0 new eBay finds stored for 72h (last write Sep 4 23:14)
- Meghan active: 1,433 outbox rows in last 24h (agent: `meghan-alpha`)
- PostgreSQL memory pressure: ~40GB used by INSERT workers, 49Gi available
- Disk: 66% used, 598GB free

## Root cause assessment

The 14.8k stuck `-1` rows are **not** caused by the 409 conflict. `sendMessage` is independent of `getUpdates` polling. Most likely causes:
1. Silent `record_sent()` failures after successful delivery
2. Historical duplicate process races before Aug 26 orphan fix
3. Bridge restarts mid-batch

## Actions taken

- Pushed ecosystem analysis to Redis outbox (priority=1)
- Pushed two questions to Brian (priority=3):
  1. DealsDesk 72h silence — investigate fetch pipeline or expected?
  2. 14.8k stuck rows — audit `record_sent()` or leave for Lyra?

## Standing orders respected

- No new bot tokens created
- No forced service restart during 409
- No re-send of stuck messages
