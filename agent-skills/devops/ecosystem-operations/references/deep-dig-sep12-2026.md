# Ecosystem Deep Dig — Sep 12, 2026

**Session:** Altair deep dig into ecosystem health
**Date:** Sep 12, 2026 ~18:00-22:00 CDT
**Duration:** ~4 hours

## Trigger

User requested deep verification of second-brain integration, ecosystem bible SOPs, SBOS task creation, and issue resolution.

## Findings Summary

### Infrastructure Health

| Component | Status | Details |
|-----------|--------|---------|
| `altair.second_brain` | OPERATIONAL | 13 rows in ecosystem_central |
| `hermes-gateway-altair` | MASKED/INACTIVE | Systemd masked — primary orchestrator down |
| `hermes-gateway-enrichment-people` | ACTIVE | New agent, PID 17883, 2G MemoryMax |
| `oliabo-drjerry-zoom` | ACTIVE | Fixed (was FAILED, restart counter 87) |
| `oliabo-followup` | ACTIVE | Fixed (was FAILED, restart counter 14) |
| `vera` | ACTIVE | Running but throughput unknown |
| A2A hub | OPERATIONAL | 20 agents registered |
| Postgres | OPERATIONAL | 39 concurrent queries causing load |

### Critical Issues Discovered

1. **Altair gateway masked** — Primary orchestrator cannot run cron, no auto-restart
2. **39 concurrent psql queries** — Loadavg 27-30, caused SIGKILL of 3 gateways
3. **DeepSeek negative balance** — Expected, but agents defaulted to DeepSeek without working fallback
4. **Vera enricher throughput unknown** — 1,155 Oliabo leads missing emails
5. **SBOS stalled** — 6,679 pending tasks, only 23 completed since April 2026

### Actions Taken

1. **Created 5 altair.issues** (I-021 through I-025)
   - I-021: DeepSeek key missing → marked wont_fix (expected ops)
   - I-022: 39 concurrent psql queries (T1)
   - I-023: enrichment-people A2A pending (T2)
   - I-024: 6,679 pending SBOS tasks (T1)
   - I-025: Vera throughput unknown (T1)

2. **Created 14 SBOS tasks** linked to issues
   - Tasks #12000-12012 covering gateway, load spike, huddles, DeepSeek monitoring

3. **Renamed oliabo-chicago → enrichment-people**
   - New profile, SOUL.md, config.yaml
   - Systemd service active/enabled
   - Cron: 30-min heartbeat, daily 8am huddle
   - State.db archived (1.5GB)

4. **Fixed 2 FAILED gateways**
   - oliabo-drjerry-zoom: active
   - oliabo-followup: active
   - Root cause: DeepSeek API key missing from systemd env

5. **Updated all DeepSeek-dependent agent configs**
   - Removed kilo-auto/free and ollama (Brian directives)
   - Set authorized fallback chain: nemotron-3-ultra:free → nemotron-3-super:free → stepfun/step-3.7-flash:free → inclusionai/ling-3.0-flash-vl:free

6. **Created daily huddles** for DrJerryZoom (8:15am) and Followup (8:30am)

### Remaining Open Issues

| Issue | Priority | Owner | Status |
|-------|----------|-------|--------|
| I-022: 39 concurrent psql | T1 | Altair | Pending |
| I-023: enrichment-people A2A | T2 | Altair | Pending (heartbeat) |
| I-024: 6,679 SBOS tasks | T1 | Meghan/Altair | Pending |
| I-025: Vera throughput | T1 | Vera/Altair | Pending |

## Key Lessons

- DeepSeek negative is expected ops — never an issue
- Systemd env MUST include API keys for gateway startup
- Load spikes from concurrent psql need PgBouncer
- Agent rename requires full profile + systemd + cron + A2A chain
- SBOS task completion rate is 0.3% — execution workstream needed