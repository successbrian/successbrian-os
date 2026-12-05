# Enrichment Service Monitor: Concise vs Verbose Reporting

## Verbose Report (What NOT to send)
```
=== ENRICHMENT SERVICE MONITOR CHECK ===
Timestamp: 2026-09-04 03:25:45

vera_enricher.service:
  Status: INACTIVE | Processes: 2 | Pending vera tasks: 0
  Assessment: Service inactive by design (no pending vera tasks)
  >>> HEALTHY (by design)

enrichment-monolith.service:
  Status: ACTIVE | Processes: 2
  >>> HEALTHY

msv-worker@1.service:
  Status: ACTIVE | Processes: 1
  >>> HEALTHY

... [30+ more service listings] ...

msv-firefox@4.service:
  Status: ACTIVE | Processes: 1
  >>> HEALTHY

=== SUMMARY ===
Services checked: 37
Services needing attention: 0
Services restarted: 0

=== TASK QUEUE OVERVIEW ===
Top 10 pending task types:
  enrich: 1,813,110
  verified_msv_enrich: 1,533,955
  msv_lookup: 1,147,727
  tt_enrich: 860,231
  connection_enrich: 451,874
  holehe_enrich: 423,144
  msv_enrich: 112,377
  maigret_enrich: 47,582
  org_enrich: 2,016
  send_invite: 1,778

Check completed.
```
**Problems**: 
- 40+ lines of output when no action needed
- Reports healthy status for every service instead of only deltas
- Includes unnecessary detail (process counts, timestamps) for healthy services
- Violates "one topic per message" and "silence = healthy" principles

## Concise Report (What TO send)
Option 1 (when all healthy - prefer silent):
```
[SILENT]
```

Option 2 (when minimal context needed):
```
Enrichment service monitor: all services healthy. vera_enricher inactive by design (0 pending vera tasks).
```

Option 3 (when action needed):
```
Enrichment service monitor: vera_enricher restarted (was inactive with 12 pending vera tasks). All other services healthy.
```

**Key Principles Applied**:
- One topic per message: enrichment service monitor status
- Reference tag implied by context: [ref:enrichment-monitor]
- Silence = healthy: [SILENT] preferred for routine checks
- Only report deltas/changes: focus on what needed attention, not what was healthy
- Direct language: clear statement of status without excessive detail