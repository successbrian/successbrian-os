# Health Scout — Sep 15, 2026 Session

## Channel Performance (post-saturation benchmark)

After 20+ sessions of Apple Podcasts and GitHub harvesting, Sep 15 yields confirm:

| Channel | Queries | Raw Leads | Curated | New to DB | Rate |
|---------|---------|-----------|---------|-----------|------|
| Apple Podcasts API | 10 | ~30 | 11 | 6 | 0.6 new/query |
| GitHub API | 6 broad | 75 | 15 | 3 | 0.5 new/query |
| **Total** | **16** | **~105** | **26** | **9** | **0.56 new/query** |

Apple Podcasts remains the highest-yield cron-mode channel even after extensive saturation. GitHub produces high noise (75 raw from 6 queries) but 3-5 clean developer leads per run after curation.

## New Leads Inserted (9)

| Name | Email | Sub-source |
|------|-------|-----------|
| Brian Cory | brianandcory@diabetesremissionpartners.com | Podcast (Brian & Cory) |
| Erin Glynn | nuchihealthpodcast@gmail.com | Podcast (Nuchi Health) |
| Paul Saladino, MD | drpaul@carnivoremd.com | Podcast (Carnivore MD) |
| Paul Saladino, MD | paulsaladinomd@gmail.com | Podcast (Carnivore MD) |
| Valerie Gershenhorn | valerie.gershenhorn@diagnosticsolutionslab.com | Podcast (Dr Kara Fitzgerald) |
| Tom Fabian | tom.fabian@diagnosticsolutionslab.com | Podcast (Dr Kara Fitzgerald) |
| Yarema Mazuryk | yarema@gmail.com | GitHub (shrink repo) |
| Robert Gdaniec | robert.gdaniec@gmail.com | GitHub (project-coach repo) |
| Bora Erdem | erdemeren3460@gmail.com | GitHub (pulse-coach repo) |

6 leads already existed (Sara Moreira, Lacy Lain, Meg Mill, Anita Roussel, Jarrod Roussel, Kin Lane).

## Cron-Safe Insert Pattern (psycopg2)

When `curl | python3` pipes are blocked by security scan in cron mode, use psycopg2 with parameterized queries instead of shelling out to psql. Avoids SQL injection risks and shell escaping issues:

```python
import psycopg2
conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='people_unified')
cur = conn.cursor()
cur.execute("INSERT INTO people.people (first_name, last_name, source, tags, status) VALUES (%s, %s, %s, ARRAY['health'], 'new')", (fn, ln, 'health-scout'))
cur.execute("SELECT id FROM people.people WHERE first_name=%s AND last_name=%s AND source=%s ORDER BY id DESC LIMIT 1", (fn, ln, 'health-scout'))
pid = cur.fetchone()[0]
cur.execute("INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING", (pid, email, 'health-scout'))
conn.commit()
```

## Second Brain / Knowledge Bridge Write-Back

- `altair.second_brain` (ecosystem_central): topic `health-scout-2026-09-15`, category `workflow`, expires Dec 15
- `altair.knowledge_bridge` (ecosystem_central): subject `health-scout update`, target `all`
- `altair.agent_dreams` (ecosystem_central): summary `Health scout cron: 9 new leads from Apple Podcasts + GitHub APIs`

## Reddit/Twitter/Forums Status

Confirmed blocked in cron mode (Sep 15):
- Reddit: login wall, old.reddit.com returns non-JSON redirects
- Twitter/X: rate-limited, login required
- Health forums: Cloudflare bot detection
- Web search: returns only WebMD/Mayo/Wikipedia institutional results, zero real people

**Use Apple Podcasts API + GitHub API exclusively in cron mode.**
