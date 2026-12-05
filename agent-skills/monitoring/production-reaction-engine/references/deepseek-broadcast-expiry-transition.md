# DeepSeek Broadcast Expiry — First Transition Case (Sep 16 2026)

## What happened
- DeepSeek DEPROVISIONED HARD STOP broadcast (outbox id=64807) issued Sep 15 18:47 CDT
- Broadcast ages past 6h at ~Sep 16 00:47 CDT (confirmed at 10:00 CDT: 15h 13m old)
- After expiry, all DeepSeek-dependent metrics (vera_enricher, email_engagement, oliabo_leads.leads_with_email_hour) show COOLDOWN EXPIRED via per-metric should_escalate_to_brian() check (excluding DeepSeek broadcast)
- DeepSeek condition UNCHANGED: still DEPROVISIONED, 0 throughput, 0 emails, no API key in altair or real-estate-lead .env
- Result: [SILENT] — no re-escalation of unchanged state

## Why this matters
Before Sep 16, the DeepSeek broadcast was always within its 6h dedup window during every cron session (Sep 8–15). This is the first confirmed transition where the broadcast expired while DeepSeek remained DEPROVISIONED. Future sessions must NOT blanket-suppress based on expired broadcast alone — they must per-metric assess: (1) cooldown expired? (2) DeepSeek condition changed? (3) any new fix attempted? (4) any metric recovered?

## Decision path (confirmed Sep 16)
1. Per-metric cooldown EXPIRED → proceed
2. DeepSeek condition UNCHANGED → no new info → [SILENT]
3. Escalation warranted ONLY when: (a) DeepSeek recovered then broke again, (b) fix attempted and failed, (c) metric recovered → broken

## Contrast: expired broadcast + CHANGED condition = action
If DeepSeek had been restored (even temporarily) then relapsed, that WOULD warrant per-metric escalation — the condition changed since the last notification.