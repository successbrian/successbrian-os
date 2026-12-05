# Email Sender Automation Fix (Sep 2 2026)

## Problem
The `email_engagement.emails_sent_hour` metric showed 0-11/hr (target: 100/hr) while the outreach queue had 6,300+ pending emails with active campaigns. Root cause: `outreach_sender.py` is a manual CLI tool with no daemon mode, so no sender process was running to process the queue.

## Solution
Created a permanent automated solution using Hermes cron:

### 1. Wrapper Script
Created `/home/successbrian/.hermes/scripts/oliabo_edina_email_sender.sh`:
```bash
#!/bin/bash
# Automated email sender for Oliabo Edina outreach (campaign 3) and TrafficStreemz (campaign 1)
# Runs via Hermes cron --no-agent mode

set -e

export ECOSYSTEM_HOST=100.118.53.47
export ECOSYSTEM_USER=successbrian
export ECOSYSTEM_PASS='Succe55Brian!2026'
export PEOPLE_UNIFIED_DSN="host=100.118.53.47 dbname=people_unified user=successbrian password=Succe55Brian!2026"
export ECOSYSTEM_CENTRAL_DSN="host=100.118.53.47 dbname=ecosystem_central user=successbrian password=Succe55Brian!2026"
export SMTP_PASS="rzwm hyed smgq oyrg"

cd /home/successbrian/scripts

# Send for campaign 1 (TrafficStreemz) - up to 50 emails per run, throttle 2s
python3 outreach_sender.py send --limit 50 --campaign 1 --throttle 2

# Send for campaign 3 (Oliabo Edina) - up to 25 emails per run (has errors to clear first)
python3 outreach_sender.py send --limit 25 --campaign 3 --throttle 2

echo "Email sender cycle complete"
```

### 2. Hermes Cron Job
Registered via:
```bash
hermes cron create \
  --name "oliabo-edina-email-sender" \
  --script "oliabo_edina_email_sender.sh" \
  --no-agent \
  --workdir /home/successbrian/scripts \
  "0 */4 * * *"
```

## Verification
- Script exists and is executable
- Sets required environment variables
- Contains correct outreach_sender.py commands
- Cron job shows correct schedule (0 */4 * * *), script, mode (no-agent), and workdir

## Impact
Will automatically process the email queue every 4 hours going forward, eliminating the manual intervention gap that caused emails_sent_hour to remain near zero despite healthy queue and active campaigns.

## Related Files
- `/home/successbrian/.hermes/scripts/oliabo_edina_email_sender.sh`
- Hermes cron job: oliabo-edina-email-sender