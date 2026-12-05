# people_unified Database Access

## Architecture

The `people_unified` database (1.77M people, 1.47M emails, 2.97M phones) is a CRM owned by `successbrian`. It lives on the same Postgres instance as `leads_db` and `ecosystem_central` but has **distinct access rules**.

## Access Pattern

| Method | Works? | Details |
|--------|--------|---------|
| TCP via `100.118.53.47` as `gamma_fleet` | ❌ | pg_hba.conf blocks gamma_fleet from `people_unified` |
| TCP via any remote user | ❌ | pg_hba.conf denies all TCP to `people_unified` from remote hosts |
| **Unix socket as `successbrian`** | **✅** | Peer auth — no password needed |

## How to Connect

**Python (psycopg2):**
```python
conn = psycopg2.connect(
    database="people_unified",
    user="successbrian",
    connect_timeout=10
)
# No host, no password. Unix socket + peer auth.
```

**CLI (psql):**
```bash
psql -U successbrian -d people_unified
```

## Schema

All data lives under the `people` schema, not `public`:

| Schema | Table | Contents |
|--------|-------|----------|
| `people` | `people` | 1.77M people (first_name, last_name, occupation, city, state, country, primary_email, tags, extra_data, interests...) |
| `people` | `emails` | Normalized emails FK'd to people by person_id |
| `people` | `phones` | Normalized phones FK'd to people |
| `people` | `addresses` | Normalized addresses |
| `people` | `pipelines` | Pipeline status per person (suspect/prospect/customer/downline/closed) |
| `people` | `social_profiles` | Social media links |
| `people` | `mlm_affiliations` | MLM company history |
| `people` | `tasks` | Tasks tied to people |
| `people` | `conversations` | Communication history |
| `people` | `bios` | Extended biographies |

## Important Queries

**Count pipeline-free leads by occupation:**
```sql
SELECT COUNT(*) FROM people.people p
LEFT JOIN people.pipelines pl ON pl.person_id = p.id
    AND pl.status NOT IN ('closed_won', 'closed_lost', 'dormant')
WHERE pl.id IS NULL
AND p.occupation ILIKE '%teacher%';
```

**Get pipeline-free prospects with contacts:**
```sql
SELECT p.id, p.first_name, p.last_name, p.occupation, p.city, p.state,
       e.email, ph.phone
FROM people.people p
LEFT JOIN people.pipelines pl ON pl.person_id = p.id
    AND pl.status NOT IN ('closed_won', 'closed_lost', 'dormant')
LEFT JOIN people.emails e ON e.person_id = p.id
LEFT JOIN people.phones ph ON ph.person_id = p.id
WHERE pl.id IS NULL
AND (p.occupation ILIKE '%teacher%' OR ...)
AND (e.email IS NOT NULL OR ph.phone IS NOT NULL)
LIMIT 400;
```

## Pipeline Statuses

Active: `suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`, `never_approached`
Closed: `closed_won`, `closed_lost`, `dormant`

Only 4 pipelines exist currently: `oliabo_chicago`, `oliabo_edina`, `oliabo_zoom`. No MemoryPlace or Got Backup pipelines yet.

## Occupation Field Caveat

The `occupation` column stores **employer names** (e.g., "Mayo Clinic", "Target Corporation", "State of Minnesota"), not job titles. Searching for "wedding photographer" or "pastor" by occupation will find very few results because employer names rarely contain those keywords. The 1,489 event-related prospects found were mostly from employer names that match keywords like "school", "sport", or "church".

For true role-based searches (wedding photographer, event planner, dance studio owner), use **web research** (Google Maps, Eventbrite, WeddingWire, Instagram, Facebook directories) rather than the occupation column.
