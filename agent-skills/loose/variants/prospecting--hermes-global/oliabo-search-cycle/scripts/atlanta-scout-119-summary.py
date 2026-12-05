#!/usr/bin/env python3
"""Quick pipeline-health summary for Atlanta. Run at start of each scout cycle."""
import subprocess, json

def pg(sql):
    cmd = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
           "-d", "people_unified", "-t", "-A", "-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    return r.stdout.strip() if r.returncode == 0 else r.stderr[:200]

rows = {
    "pipeline_total": pg("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';"),
    "with_email": pg("SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl JOIN people.emails e ON e.person_id = pl.person_id WHERE pl.pipeline = 'oliabo_atlanta';"),
    "mlm_count": pg("SELECT COUNT(*) FROM people.mlm_affiliations ma JOIN people.pipelines pl ON pl.person_id = ma.person_id WHERE pl.pipeline = 'oliabo_atlanta';"),
    "sent_unique": pg("SELECT COUNT(DISTINCT et.person_id) FROM people.email_tracking et JOIN people.pipelines pl ON pl.person_id = et.person_id WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = 'sent';"),
    "opened_unique": pg("SELECT COUNT(DISTINCT et.person_id) FROM people.email_tracking et JOIN people.pipelines pl ON pl.person_id = et.person_id WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = 'open';"),
    "last_24h": pg("SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id = p.id WHERE pl.pipeline = 'oliabo_atlanta' AND p.created_date >= CURRENT_DATE - INTERVAL '24 hours';"),
}
print(json.dumps(rows, indent=2))
