#!/bin/bash
# Automated email sender for Oliabo Edina outreach (campaign 3) and TrafficStreemz (campaign 1)
# Runs via Hermes cron --no-agent mode
# DEPLOYED: Sep 2 2026 via production-reaction-engine fix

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