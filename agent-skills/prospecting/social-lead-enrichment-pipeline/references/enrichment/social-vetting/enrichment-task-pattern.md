# Enrichment Tasks in people_unified.people.tasks

## Overview

The `people_unified` database (Edina's unified CRM) has a `people.tasks` table for tracking enrichment work per person. When you add leads to `people.people`, create tasks for each enrichment step that still needs to run.

## Schema

```sql
people.tasks (
  id            SERIAL PRIMARY KEY,
  person_id     INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
  task_type     TEXT NOT NULL,         -- see task types below
  event_date    TEXT,                   -- optional event date
  due_date      TIMESTAMPTZ,           -- optional deadline
  status        TEXT DEFAULT 'pending', -- pending / in_progress / completed / failed
  priority      SMALLINT DEFAULT 5,    -- 1-10, higher = more urgent
  assigned_to   TEXT,                   -- agent or tool name
  notes         TEXT,                   -- description of what to do
  created_at    TIMESTAMPTZ DEFAULT now(),
  completed_at  TIMESTAMPTZ
);
```

## Standard Task Types

| Task Type | Priority | Assigned To | When To Create | Examples |
|-----------|----------|-------------|----------------|----------|
| `msv_lookup` | 8 | altair | Lead has real first+last name and hasn't been MSV'd yet | Run MSV on "Kalli Vera" for phones/emails |
| `holehe_check` | 7 | altair | Lead has a known email address | Check `angiemshirley@gmail.com` across 120+ services |
| `maigret_deep` | 6 | maigret_enricher | Score=10 lead got minimal maigret results | Retry maigret with `--top-sites 100` on handle |
| `searxng_name_search` | 5 | altair | Lead has real name, find LinkedIn/blog/portfolio | Search "Angela Branchaud" on SearXNG |
| `instagram_bio_scrape` | 4 | ig_daemon | All Instagram-sourced leads | Scrape IG bio and external URL (after block lifts) |

## Insert Pattern

Get the person's ID from `people.people`, then insert one task per needed enrichment step:

```python
# Python: for each lead, insert tasks based on data gaps
import subprocess, json

DB = "people_unified"
DB_USER = "postgres"  # or gamma_fleet on the remote

def create_task(person_id, task_type, priority, assigned_to, notes):
    sql = f"""
        INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
        VALUES ({person_id}, '{task_type}', {priority}, '{assigned_to}', '{notes}');
    """
    subprocess.run(["sudo", "-u", "postgres", "psql", "-d", DB, "-c", sql])

# Decision logic:
if has_real_name and score < 20:
    create_task(pid, "msv_lookup", 8, "altair", f"Run MSV on {name}")
if has_email:
    create_task(pid, "holehe_check", 7, "altair", f"Holehe {email}")
if score == 10:
    create_task(pid, "maigret_deep", 6, "maigret_enricher", f"Retry maigret {handle}")
if has_real_name:
    create_task(pid, "searxng_name_search", 5, "altair", f"SearXNG {name}")
create_task(pid, "instagram_bio_scrape", 4, "ig_daemon", f"Scrape IG bio {name}")
```

## SQL Insert (when you know person IDs)

```sql
-- Direct by person_id:
INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
VALUES (42, 'msv_lookup', 8, 'altair', 'Run MSV on Kalli Vera for phones and emails');

-- Bulk from people table:
INSERT INTO people.tasks (person_id, task_type, priority, assigned_to, notes)
SELECT p.id, 'instagram_bio_scrape', 4, 'ig_daemon',
       'Scrape IG bio for ' || p.first_name || ' ' || p.last_name || ' (after block lifts)'
FROM people.people p
WHERE p.source = 'instagram_sipology_followers'
  AND NOT EXISTS (SELECT 1 FROM people.tasks t WHERE t.person_id = p.id AND t.task_type = 'instagram_bio_scrape');
```

## Production Yield (56 Sipology leads, Jun 12 2026)

| Task Type | Created | Assignee |
|-----------|---------|----------|
| `msv_lookup` | 15 | altair — real names not yet MSV'd |
| `maigret_deep` | 38 | maigret_enricher — score=10 leads needing deeper scan |
| `holehe_check` | 7 | altair — emails found via MSV + Twitter bios |
| `searxng_name_search` | 22 | altair — real names for LinkedIn/portfolio search |
| `instagram_bio_scrape` | 56 | ig_daemon — all leads, waits for IG cooldown |
| **Total** | **138** | |

## Querying Tasks

```sql
-- All pending tasks grouped by type:
SELECT task_type, count(*) FROM people.tasks
WHERE status = 'pending'
GROUP BY task_type ORDER BY task_type;

-- Tasks for a specific person:
SELECT task_type, priority, assigned_to, notes
FROM people.tasks
WHERE person_id = 42
ORDER BY priority DESC;

-- Tasks assigned to you:
SELECT p.first_name, p.last_name, t.task_type, t.priority, t.notes
FROM people.tasks t
JOIN people.people p ON t.person_id = p.id
WHERE t.assigned_to = 'altair' AND t.status = 'pending'
ORDER BY t.priority DESC;
```
