# Scheduling Orchestration — session detail (Aug 19, 2026)

## The 5 scheduling layers on K11-ALPHA (uncoordinated)

| Layer | Where | Scale |
|-------|-------|-------|
| hermes-cron | `~/.hermes/profiles/altair/cron/jobs.json` (dict key `jobs`) | ~222 jobs |
| systemd-timer | `systemctl list-timers --all` | 26 timers |
| system-cron | `/etc/cron.d/*` (incl. a CrewAI "paperclip" goal system) | ~10 files |
| root-cron | `sudo crontab -l` | ~8 lines |
| (CrewAI paperclip) | `/etc/cron.d/paperclip` — orchestrator/daily-assigner/learning-optimizer + health check | separate agent stack |

`schedule_orchestrator.py ingest` normalizes all of them into one registry;
`audit` produces the weekly load histogram.

## Centralized registry (public.schedule_registry, ecosystem_central)

```sql
CREATE TABLE public.schedule_registry (
  id serial PRIMARY KEY,
  name text NOT NULL, mechanism text NOT NULL,
  schedule_expr text, compute text DEFAULT 'medium',
  deadline_sensitive boolean DEFAULT false, report_deadline text,
  enabled boolean DEFAULT true, no_agent boolean DEFAULT false,
  last_seen timestamptz DEFAULT now(),
  UNIQUE (name, mechanism)
);
```

## Minimal cron parser (no croniter — PEP 668 blocks pip on this box)

```python
def parse_field(f, lo, hi, names=None):
    if f == "*": return set(range(lo, hi + 1))
    out = set()
    for part in f.split(","):
        if part.startswith("*/"):
            out.update(range(lo, hi + 1, int(part[2:])))
        elif "-" in part:
            a, b = part.split("-"); out.update(range(int(a), int(b) + 1))
        elif names and part.lower() in names:
            out.add(names[part.lower()])
        else:
            try: out.add(int(part))
            except ValueError: pass
    return out

DOW_NAMES = {"sun":0,"mon":1,"tue":2,"wed":3,"thu":4,"fri":5,"sat":6,"7":0}

def expand_cron(expr):
    p = expr.split()
    if len(p) != 5: return None
    minute, hour, dom, month, dow = p
    return {"mins": parse_field(minute,0,59), "hours": parse_field(hour,0,23),
            "dows": {(d%7) for d in parse_field(dow,0,7,DOW_NAMES)},
            "weekly": (dom == "*" and month == "*")}   # dom!=* => monthly
```

### The `*/N` guard bug
`int(parts[0][0])` throws `ValueError` on `*/30` (first char is `*`), silently dropping
every `*/N` line. Correct guard: `first[0].isdigit() or first[0] == "*"`.

## Jam-detection thresholds (as tuned)

- JAM = an hour with `>= 8` total jobs OR `>= 3` heavy/agent jobs.
- compute classification: heavy = enrich/scrape/scout/vacuum/pipeline/embed/train/price-intel/swarm/orchestrator/overnight/zoom/msv; light = heartbeat/health/watchdog/ttl/cleanup/logrotate/backup; else medium.
- Report window check: Sunday 00:00-02:00 (leading into the 2:30am report) flagged if `>= 5` jobs/hour.

## Overnight-shift free-window handling

Idemia `17:30→02:00` has `end_time <= start_time`. For free-window math, split it:
```python
if e <= s:
    blocks.append((s, "24:00")); blocks.append(("00:00", e))
else:
    blocks.append((s, e))
```
Then walk sorted blocks; a gap `[cursor, next_start)` is a free window.

## calendar_capture.py subcommands

`event` / `override` / `busy` / `free` — see SKILL.md. Personal appointments go to
`calendar.events` (a table added Aug 19 — the original schema only had work shifts in
blocks/overrides, so personal "busy" time had no home until this was added).
