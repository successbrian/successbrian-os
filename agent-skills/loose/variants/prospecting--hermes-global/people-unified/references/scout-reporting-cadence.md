# Scout Reporting Cadence

## Communication Flow
```
                  Brian
                    |
               (via Meghan)
                    |
              Oliabo Lead ←─ every 2h ──→ Followup
            ↗   ↖   ↙   ↘   ↗               |
      ┌─────┼─────┼─────┼──────────┐        |
      ▼     ▼     ▼     ▼          ▼        |
  Chicago Nashville Atlanta DrJerry   [reports]
     ─── every 45 minutes to Lead ──────────┘
```

## Scout → Lead (Every 45 Minutes)
Each scout runs a cron job that queries its pipeline stats and injects the report into Lead's screen session.

### Cron Setup
```bash
# Per scout profile
Name:      {city}-report-to-lead
Schedule:  */45 * * * *
Profile:   oliabo-{city}
Script:    scout-report.py
```

### Report Contents
```
─── REPORT: oliabo-chicago ─── 2026-06-12 17:45 ───
  Pipeline:    oliabo_chicago
  People:      500
  Tasks:       248 pending
  Sent:        0
  Opens:       0
  Scored >=40: 85
────────────────────────────────────
```

### Implementation
The `scout-report.py` script:
1. Queries `people.tasks` + `people.pipelines` + `people.email_tracking` for the scout's pipeline
2. Writes report to `/tmp/scout-reports/{agent}.txt`
3. Finds the Lead's screen session and injects the report

## Lead → Followup (Every 2 Hours)
Two-way sync between fleet commander and engagement agent.

### Cron Setup
```bash
Name:      lead-followup-sync
Schedule:  0 */2 * * *
Profile:   oliabo-lead
Script:    lead-followup-sync.py
```

### Report Contents
```
─── LEAD ↔ FOLLOWUP SYNC ─── 2026-06-12 18:00 ───

OPENS:
  Chicago:  0   Edina: 0   Nashville: 0   Atlanta: 0

SCOUTS:
  Chicago:  248 pending
  Nashville: 250 pending
  Atlanta:   250 pending
  DrJerry:   0 pending
────────────────────────────────
```

## Lead → Brian (via Meghan)
Lead communicates strategy and requests through Meghan. Not automated — Lead drafts his message and Brian receives it through Meghan's interface.

## Files
- `scout-report.py` — in each scout's `scripts/` directory
- `lead-followup-sync.py` — in Lead's `scripts/` directory
- Reports land in `/tmp/scout-reports/`

## Key Insight
The cron system runs PROVEN reliably. Screen-injected commands are INTERMITTENT. Always prefer cron (no_agent scripts) for automated work that must execute every cycle.
