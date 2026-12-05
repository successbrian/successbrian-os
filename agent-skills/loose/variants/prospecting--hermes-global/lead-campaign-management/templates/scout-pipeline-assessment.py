#!/usr/bin/env python3
"""
Pipeline DB Assessment — for use alongside a2a-cron-poll.py under cron mode.

Run AFTER the A2A hub operations script. Queries people_unified for pipeline
lead counts, quality distribution, email coverage, event calendar, and
available leads in the scout's territory.

Usage:
    python3 scout-pipeline-assessment.py

Requires: psql client, network access to PostgreSQL on 127.0.0.1
"""
import subprocess, os


def pg(sql):
    env = os.environ.copy()
    env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
    cmd = ['psql', '-h', '127.0.0.1', '-U', 'memory_writer',
           '-d', 'people_unified', '-t', '-A', '-c', sql]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, env=env)
        return r.stdout.strip() if r.returncode == 0 else f"ERR: {r.stderr.strip()[:300]}"
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    except Exception as e:
        return f"EXC: {e}"


# ── Config ──────────────────────────────────────────────────────────────────
PIPELINE = 'oliabo_<city>'       # e.g. 'oliabo_atlanta'
STATE    = 'XX'                   # e.g. 'GA'
CITIES   = ['<City>', '<Suburb1>', '<Suburb2>']  # e.g. ['Atlanta', 'Roswell', 'Marietta']
# ─────────────────────────────────────────────────────────────────────────────

city_filter = " OR ".join(f"p.city ILIKE '%{c}%'" for c in CITIES)

# 1. Pipeline lead count by status
pl_status = pg(f"""\
    SELECT pipeline, status, COUNT(*) FROM people.pipelines
    WHERE pipeline = '{PIPELINE}' GROUP BY pipeline, status;
""")
print(f"[Pipeline] {PIPELINE}:\n{pl_status}")

# 2. Score distribution (pipeline quality)
# ⚠️ TIMEOUT RISK: This CASE-based GROUP BY joins people.pipelines (420K+)
# with people.people and may timeout on large pipelines. Fallback: run
# individual per-tier COUNT queries (see references/fast-pipeline-queries.md
# in the lead-campaign-management skill).
scores = pg(f"""\
    SELECT
      CASE
        WHEN p.lead_score >= 90 THEN '90-99 (Elite)'
        WHEN p.lead_score >= 70 THEN '70-89 (Strong)'
        WHEN p.lead_score >= 50 THEN '50-69 (Good)'
        WHEN p.lead_score >= 40 THEN '40-49 (Baseline)'
        ELSE '<40 (Weak)'
      END as tier,
      COUNT(*) as cnt
    FROM people.people p
    JOIN people.pipelines pl ON pl.person_id = p.id
    WHERE pl.pipeline = '{PIPELINE}'
    GROUP BY 1 ORDER BY 1;
""")
print(f"[Quality] Pipeline score tiers:\n{scores}")
if scores in ("TIMEOUT", "", "ERR"):
    print("[Quality] ⚠️ Timed out — run individual tier queries instead")

# 3. Email coverage (% of pipeline with email)
# ⚠️ TIMEOUT RISK: Same join issue at 400K+. Fallback: individual
# COUNT(DISTINCT) queries for total and with_email separately.
email_cov = pg(f"""\
    SELECT
      COUNT(DISTINCT p.id) as total_pipeline,
      COUNT(DISTINCT e.person_id) as with_email,
      ROUND(100.0 * COUNT(DISTINCT e.person_id) / NULLIF(COUNT(DISTINCT p.id), 0), 1) as email_pct
    FROM people.pipelines pl
    JOIN people.people p ON p.id = pl.person_id
    LEFT JOIN people.emails e ON e.person_id = p.id
    WHERE pl.pipeline = '{PIPELINE}';
""")
print(f"[Coverage] Email coverage:\n{email_cov}")

# 4. Ready to send (scored ≥40, no sent record)
ready = pg(f"""\
    SELECT COUNT(*) as ready_to_send
    FROM people.people p
    JOIN people.pipelines pl ON pl.person_id = p.id
    LEFT JOIN people.email_tracking et ON et.person_id = p.id AND et.event_type = 'sent'
    WHERE pl.pipeline = '{PIPELINE}'
      AND p.lead_score >= 40
      AND et.id IS NULL;
""")
print(f"[Ready] Ready to send (scored ≥40, no sent record): {ready}")

# 5. Available leads in territory (with email, unvetted holehe)
avail = pg(f"""\
    SELECT COUNT(*) FROM people.people p
    JOIN people.emails e ON e.person_id = p.id
    WHERE p.state = '{STATE}'
      AND ({city_filter})
      AND e.holehe_status IS NULL;
""")
print(f"[Available] {STATE} metro leads (unvetted, with email): {avail}")

# 6. Total leads in territory (with email, any status)
total = pg(f"""\
    SELECT COUNT(*) FROM people.people p
    JOIN people.emails e ON e.person_id = p.id
    WHERE p.state = '{STATE}'
      AND ({city_filter});
""")
print(f"[Total] {STATE} metro leads (with email, any status): {total}")

# 7. Past events for this pipeline
events = pg(f"""\
    SELECT event_name, event_date, speaker
    FROM people.events WHERE pipeline = '{PIPELINE}'
    ORDER BY event_date DESC LIMIT 5;
""")
print(f"[Events] {PIPELINE}:\n{events}")

# 8. Upcoming events (all pipelines)
upcoming = pg("""\
    SELECT event_name, event_date, pipeline, speaker
    FROM people.events
    WHERE event_date >= CURRENT_DATE AND is_active = TRUE
    ORDER BY event_date LIMIT 10;
""")
print(f"[Upcoming] All pipelines:\n{upcoming}")

# 9. Email tracking for this pipeline
tracking = pg(f"""\
    SELECT et.event_type, COUNT(*) as cnt
    FROM people.email_tracking et
    JOIN people.pipelines pl ON pl.person_id = et.person_id
    WHERE pl.pipeline = '{PIPELINE}'
    GROUP BY et.event_type
    ORDER BY cnt DESC;
""")
print(f"[Tracking] {PIPELINE}:\n{tracking}")

# 10. All pipeline lead counts (top)
all_pl = pg("""\
    SELECT pipeline, COUNT(*) as cnt
    FROM people.pipelines GROUP BY pipeline
    ORDER BY cnt DESC LIMIT 10;
""")
print(f"[All Pipelines]:\n{all_pl}")

print("\n[Done] Pipeline assessment complete.")
