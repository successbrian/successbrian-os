# SEO Bridge DB Connectivity

## The Core Problem

`ecosystem_central` and `altair` have DIFFERENT auth mechanisms despite both being on the same PostgreSQL cluster.

| Database | Auth Method | Python Access |
|----------|------------|---------------|
| `ecosystem_central` | Unix socket peer auth as `postgres` OS user | `sudo -u postgres psql` subprocess ONLY |
| `altair` | TCP password auth (successbrian) | psycopg2 works directly |

## The Pattern

### ecosystem_central — subprocess psql
```python
import subprocess

def run_psql(sql):
    result = subprocess.run(
        ["sudo", "-u", "postgres", "psql", "-d", "ecosystem_central", "-t", "-A", "-F|", "-c", sql],
        capture_output=True, text=True)
    if not result.stdout.strip():
        return []
    return result.stdout.strip().split("\n")
```

### altair — psycopg2 direct
```python
import psycopg2
from psycopg2.extras import RealDictCursor

conn = psycopg2.connect(
    host="/var/run/postgresql", user="successbrian", dbname="altair",
    cursor_factory=RealDictCursor
)
```

## The Classic Mistake

`keyword_inventory` lives in **ecosystem_central**, NOT altair. Querying `altair.keyword_inventory` returns "relation does not exist".

Always verify which DB has a table:
```bash
sudo -u postgres psql -d ecosystem_central -c "\dt keyword_inventory*"
psql -h /var/run/postgresql -U successbrian -d altair -c "\dt keyword_inventory*"
```

## SEO Pipeline Scripts Using This Pattern

- `/home/successbrian/.hermes/scripts/seo_pipeline.py` — keyword → piece bridge (ecosystem_central)
- `/home/successbrian/.hermes/scripts/keyword_discovery.py` — HN keyword discovery (inserts into ecosystem_central)

## Verified
Sep 19 2026 — 25/25 ad-hoc verification checks pass with this pattern.