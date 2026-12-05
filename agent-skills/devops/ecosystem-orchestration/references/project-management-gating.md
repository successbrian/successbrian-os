# Project Management Gating — Database-Driven Gate System

**Updated Aug 30, 2026.** All ecosystem money-making projects are governed by gates in PostgreSQL. Gates are **hard blockers** — no project advances past a closed gate.

## Schema

```sql
-- Gate definitions (10 gates active as of Aug 30, 2026)
money_flow_gates (
  gate_key        TEXT PRIMARY KEY,
  gate_name      TEXT,
  gate_type      TEXT CHECK (gate_type IN ('revenue','milestone','compliance','budget')),
  threshold      NUMERIC(12,2),
  current_value NUMERIC(12,2),
  unit          TEXT,
  source_query  TEXT,
  owning_system TEXT,
  owning_agent  TEXT,
  status        TEXT CHECK (status IN ('open','passed','blocked')) DEFAULT 'open',
  notes         TEXT,
  checked_at    TIMESTAMPTZ
)

stream_gates (
  stream_name TEXT,
  gate_key   TEXT REFERENCES money_flow_gates(gate_key),
  UNIQUE(stream_name, gate_key)
)
```

## Active Gates (Aug 30, 2026)

| Gate Key | Name | Threshold | Type | Blocks |
|----------|------|-----------|------|--------|
| `oliabo_5k_mo` | Oliabo $5k/month | $5,000/mo | revenue | Mountain North, Le-Vel, Crypto, Traffic, Trading |
| `le-vel_compliance` | Le-Vel Corporate Compliance | boolean | compliance | Le-Vel promotion |
| `oliabo_5k_mo_3month` | Oliabo 3-Month Sustained | $5k/mo avg | revenue | Le-Vel (secondary) |
| `hw_ecosystem_3k_mo` | Hardware Ecosystem $3k/month | $3,000/mo | revenue | New inventory lines |
| `ai_appliance_2k_mo` | AI Appliance $2k/month | $2,000/mo | revenue | New product categories |
| `dealsdesk_pipeline_active` | DealsDesk Pipeline Active | 1 deal | milestone | New hardware sourcing |
| `affiliate_2k_mo` | Affiliate $2k/month | $2,000/mo | revenue | CryptoStreemz, TrafficStreemz, MunchEye |
| `sbos_infra_healthy` | SBOS Infrastructure Healthy | boolean | milestone | **ALL projects** (global gate) |
| `gotbackup_90day` | GotBackup 90-Day Active Members | 100 | count | GotBackup expansion spend |
| `re_pipeline_50` | Real Estate 50 Leads | 50 | count | Paid RE campaigns |

## Stream-to-Gate Mapping

| Stream | Gates |
|--------|-------|
| `mountain_north_rural_dispatch` | `oliabo_5k_mo` + `sbos_infra_healthy` |
| `le-vel_promotion` | `oliabo_5k_mo` + `le-vel_compliance` + `sbos_infra_healthy` |
| `cryptostreemz` | `oliabo_5k_mo` + `affiliate_2k_mo` + `sbos_infra_healthy` |
| `trafficstreemz` | `oliabo_5k_mo` + `affiliate_2k_mo` + `sbos_infra_healthy` |
| `real_estate_investing` | `re_pipeline_50` + `sbos_infra_healthy` |
| `gotbackup_mlm` | `gotbackup_90day` + `sbos_infra_healthy` |
| `muncheye_intelligence` | `affiliate_2k_mo` + `sbos_infra_healthy` |
| `trading_desk` | `oliabo_5k_mo` + `sbos_infra_healthy` |
| `hardware_ecosystem` | `dealsdesk_pipeline_active` + `hw_ecosystem_3k_mo` |

## Gate Checking (Python)

```python
def check_gate(gate_key: str) -> dict:
    """Run source_query to refresh current_value, update status, return result."""
    row = db.query("""
        SELECT gate_name, gate_type, threshold, current_value, unit,
               source_query, status, notes
        FROM money_flow_gates WHERE gate_key = %s
    """, gate_key)

    if row.source_query and row.status != 'passed':
        current = db.query(row.source_query)[0][0]
        new_status = 'passed' if float(current or 0) >= float(row.threshold) else 'open'
        db.execute("UPDATE money_flow_gates SET current_value=%s, status=%s, "
                   "checked_at=NOW(), updated_at=NOW() WHERE gate_key=%s",
                   (current, new_status, gate_key))

    return {
        "gate_key": gate_key, "gate_name": row.gate_name,
        "threshold": float(row.threshold),
        "current_value": float(row.current_value) if isinstance(row.current_value, (int, float)) else row.current_value,
        "status": row.status, "passed": row.status == 'passed'
    }

def check_stream_gates(stream_name: str) -> dict:
    """All gates for a stream. all_passed=False means blocked."""
    gate_keys = [r[0] for r in db.query(
        "SELECT gate_key FROM stream_gates WHERE stream_name=%s", stream_name)]
    results = [check_gate(gk) for gk in gate_keys]
    blocked = [r for r in results if not r["passed"]]
    return {
        "stream": stream_name, "all_passed": len(blocked) == 0,
        "blocked_count": len(blocked),
        "blocked_gates": [r["gate_key"] for r in blocked],
        "gates": results
    }
```

## Gate as Hard Blocker Pattern

When a project is gate-blocked:
1. Create a **LOW-priority** monitoring task (not escalate to in_progress)
2. Document which gates are blocking + their current pct progress
3. Skip normal escalation — the **gate**, not the project, needs work
4. Dedup gate-blocked tasks at **168h** (7 days) vs 72h for normal escalations

```python
# In project_harness/harness.py — gate check before escalation
if project["blocked_gates"]:
    task_priority = "low"       # LOW — not the project's fault
    task_action = "gate_blocked"
    reason = f"Blocked by: {', '.join(blocked_names)}"
else:
    task_priority = escalation["urgency"]
    task_action = "escalate"
```

**Rule:** A gate-blocked project gets LOW priority because the bottleneck is the gate, not the project's work.

## SBOS Health Gate

`sbos_infra_healthy` checks:
- Stale critical tasks (48h+ in pending/in_progress)
- Systemd failed units: `altair-gateway.service`, `veracrypt.service`, `pgbouncer.service`

```python
def check_sbos_health() -> bool:
    stale = db.query("""
        SELECT COUNT(*) FROM tasks
        WHERE priority='critical'
          AND status IN ('pending','in_progress')
          AND created_at < NOW() - INTERVAL '48 hours'
    """)[0][0]
    r = subprocess.run(
        ["systemctl","is-failed","--quiet",
         "altair-gateway.service","veracrypt.service","pgbouncer.service"],
        capture_output=True)
    return stale == 0 and r.returncode == 0
```

**Global gate:** If SBOS is unhealthy, ALL new project advancement is blocked.

## Project-to-Stream Mapping

Automatic from project/goal title keywords:

```python
def get_stream_for_project(project_title: str, goal_title: str) -> str:
    text = (project_title + " " + goal_title).lower()
    if any(k in text for k in ["mountain north","plumber","rural freeze","steadyperson","rural service"]):
        return "mountain_north_rural_dispatch"
    if any(k in text for k in ["le-vel","glp-1","my fresh meals","health promotion","wellness"]):
        return "le-vel_promotion"
    if any(k in text for k in ["crypto","cryptostreemz"]): return "cryptostreemz"
    if any(k in text for k in ["traffic","trafficstreemz"]): return "trafficstreemz"
    if any(k in text for k in ["real estate","real_estate"]): return "real_estate_investing"
    if any(k in text for k in ["gotbackup"]): return "gotbackup_mlm"
    if any(k in text for k in ["muncheye"]): return "muncheye_intelligence"
    if any(k in text for k in ["trading","forex","options"]): return "trading_desk"
    if any(k in text for k in ["hardware","dealsdesk","flip","ebay","marketplace"]): return "hardware_ecosystem"
    if any(k in text for k in ["affiliate","launch","jvz"]): return "affiliate_partnerships"
    if any(k in text for k in ["ai appliance","content","audience"]): return "ai_appliance_stack"
    return "general"  # infra/SBOS projects bypass gates
```

## Running Systems

- **Project Harness:** `/home/successbrian/scripts/project_harness/harness.py` — 4x/day (8am, 12pm, 4pm, 9pm CT), processes all planning projects, checks gates, creates tasks, pushes to AnythingLLM workspace 14
- **Mountain North Research Engine:** `/home/successbrian/scripts/mountain_north/research_engine.py` — 4x/day (6:15, 10:15, 2:15pm, 10:15pm CT), manages MT/ID/WY build-out, monitors gates, generates research tasks

## Old PM Agent Pattern (Jul 26 — Superseded)

The previous gating system used a "PM Agent Daily Loop" (goals → tasks → assignment → execution → QA). It was **agent-driven** with manual prerequisite checks.

The current system is **database-driven**: gates live in PostgreSQL, are refreshed by automated scripts, and are checked automatically by the Project Harness. Brian's judgment is still required for subjective gates (e.g., `le-vel_compliance`), but revenue/milestone gates refresh automatically via `source_query`.

Key difference: The old system relied on a PM agent to surface gate status. The new system surfaces gate status automatically and **blocks advancement** rather than just reporting it.