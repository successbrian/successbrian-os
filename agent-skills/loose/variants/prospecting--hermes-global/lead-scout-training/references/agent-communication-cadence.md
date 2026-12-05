# Agent Communication Cadence

## Scout → Lead (Every 45 Minutes)

Each city scout (Chicago, Nashville, Atlanta, Dr. Jerry Zoom) reports to the Lead every 45 minutes.

**Mechanism:** Cron job under each scout's Hermes profile, running `scripts/scout-report.py` (no_agent=true). The script queries the scout's pipeline stats from `people_unified` and injects a formatted report into the Lead's screen session via `screen -X stuff`.

**Report contains:**
- Pipeline: people count, pending tasks, sent count, opens count
- Scored leads (≥ 40)
- Last 45 minutes of activity

## Lead ↔ Followup (Every 2 Hours)

Lead and Followup agents sync every 2 hours to plan and strategize.

**Mechanism:** Cron job under `oliabo-lead` profile, running `scripts/lead-followup-sync.py` (no_agent=true). Injects report into BOTH Lead and Followup screen sessions.

**Sync contains:**
- Open counts per event (Chicago Jun 24, Edina Jun 25, Nashville Jun 26, Atlanta Jun 27)
- Reply counts
- Followup tasks pending
- Scout fleet status

## Lead → Brian (Via Meghan)

Lead communicates plans, needs, and blockers to Brian through Meghan (Brian's AI assistant). Lead does NOT communicate directly to Brian.

## Setting Up Reporting

```bash
# Scout reports (one per scout)
hermes cron create \
  --name chicago-report-to-lead \
  --schedule "*/45 * * * *" \
  --profile oliabo-chicago \
  --script scripts/scout-report.py \
  --no-agent

# Lead-Followup sync
hermes cron create \
  --name lead-followup-sync \
  --schedule "0 */2 * * *" \
  --profile oliabo-lead \
  --script scripts/lead-followup-sync.py \
  --no-agent
```

## Screen Session Injection Pattern

The report scripts use this pattern to inject data into running Hermes agents:

```python
import subprocess
r = subprocess.run(['screen', '-ls'], capture_output=True, text=True)
for line in r.stdout.split('\n'):
    if 'oliabo-lead' in line:
        sid = line.strip().split('\t')[0]  # e.g. "35574.oliabo-lead"
        subprocess.run(['screen', '-S', sid, '-X', 'stuff', f"{message}\n"])
```
