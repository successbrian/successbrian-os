# Ecosystem Health Check Protocol

Quick diagnostic sweep for K11-Alpha ecosystem health. Run when Brian asks "how's everything" or "what can we improve."

## 1. System Resources
```
df -h /
free -h | grep Mem
uptime
```
- Disk > 80%: flag cleanup needed
- RAM: 90GB total, training uses ~30-35GB
- Load: training alone adds ~5.5 to load avg (560% CPU)

## 2. Core Services
```
# Gateway process
pgrep -af "hermes.*gateway"

# A2A hub
curl -s --max-time 5 http://100.118.196.66:18087/health

# SearXNG
curl -s --max-time 5 http://100.118.196.66:8888/health

# Postgres
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SELECT count(*) FROM people.people;"
```

## 3. Cron Scheduler
```
# Check if scheduler process is running
pgrep -af "hermes.*scheduler"

# List jobs via cronjob tool (not shell command)
cronjob action='list'

# RED FLAG: all jobs show next_run_at stuck at a past date → scheduler is dead
# RED FLAG: one-shot jobs with passed dates still showing 'scheduled' → need cleanup
```

## 4. Agent Processes
```
# Vera enricher
pgrep -af vera_enricher

# Lyra gateway
pgrep -af "hermes.*lyra"

# Workerbees
pgrep -af workerbee

# Brain training
ps -p <PID> -o pid,pcpu,pmem,etime,state
```

## 5. Training Health
```
# Check for checkpoints (output dir should NOT be empty after hours of training)
ls -la ~/.hermes/profiles/altair/models/altair-brain-v1/checkpoint-*/

# Check if process is blocked on stdout pipe
tail -5 /proc/<PID>/fd/1  # If this times out, stdout is stuck
```

## 6. Database State
```
# people_unified size
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SELECT count(*) FROM people.people;"

# Training examples
psql -h /var/run/postgresql -U successbrian -d llm_trainer -c "SELECT model_id, count(*) FROM altair.gemma4_training GROUP BY model_id ORDER BY 2 DESC;"
```

## Quick Wins Checklist
When nothing is on fire, pick from these:
- Clean up stale one-shot cron jobs
- Restart any agent gateways that died
- Verify scout crons are firing (check lead counts delta)
- Check training progress / free up stdout if blocked
- Review launch intel from latest scrape
- Prune old model checkpoints to free disk
