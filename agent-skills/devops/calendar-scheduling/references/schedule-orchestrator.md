# Schedule Orchestrator — Centralized Job Registry + Jam Audit

Created Aug 19, 2026. Four uncoordinated scheduling layers → single registry + weekly load histogram + jam detection + calendar-aware + 2:30am Sunday report rule.

## Script
`/home/agents/workspace/scripts/schedule_orchestrator.py`

## Subcommands
```bash
python3 schedule_orchestrator.py ingest   # scan all layers into public.schedule_registry
python3 schedule_orchestrator.py audit    # weekly load + jams + Sunday window + shift conflict
```

## Scheduling Layers Ingested (253 jobs)
| Layer | Mechanism | Source |
|-------|-----------|--------|
| Hermes | hermes-cron | `~/.hermes/profiles/altair/cron/jobs.json` |
| systemd | systemd-timer | `systemctl list-timers --all` |
| /etc/cron.d | system-cron | paperclip, sbos-script-runners, dealsdesk-pricing, etc. |
| root crontab | root-cron | `sudo crontab -l` |

## Classification
- **heavy** — enrich, scrape, scout, vacuum, pipeline, embed, train, price-intel, swarm, orchestrator, overnight, zoom, msv
- **light** — heartbeat, health, watchdog, ttl, cleanup, logrotate, backup
- **medium** — default

## Jam Thresholds
- ≥8 total jobs/hour OR ≥3 heavy/agent jobs/hour = JAM
- Sunday 1-2am pre-report window: ≥5 jobs = ⚠️ JAM before 2:30am report

## Worst Jams (Aug 19 corrected)
| Time | Jobs | Heavy/Agent |
|------|------|-------------|
| Sat 04:00 | 93 | 26 |
| Mon-Fri 04:00 | 38-50 | 11-14 |
| Mon-Fri 08:00 | 36-37 | 15 |

## Constraints (Aug 19)
- Idemia shifts (Wed/Thu 17:30–02:00, Fri 19:00–07:30, Sun 02:00–14:30) = **NO HEAVY** (Brian active with agents)
- Crew 2 shifts (Mon/Tue/Thu/Fri 07:30–16:00, Sat 07:00–15:30) = **PREFERRED HEAVY** (Brian away)
- Never schedule at round hours (00/04/08/12/16/20) — already jammed

## Next: Spreader
`schedule_registry` + `calendar_capture.py free` during Crew 2 shifts → concrete "move job X → free slot" plan