# people.people Table — Primary Prospecting Source (Cycle #315+)

Discovered and activated in Cycle #315. The `people.people` table in `people_unified` database is now the PRIMARY Got Backup prospecting source — **1.74M people with status='new'**.

## Connection

```bash
psql -d people_unified -c "SELECT ..."
# Peer auth as successbrian. No -U or -h flags needed.
```

## Schema

| Table | Key Columns |
|-------|------------|
| `people.people` | id, first_name, last_name, status, tags (text[]), created_date, city, state |
| `people.emails` | person_id, email |

**CRITICAL:** The date column is `created_date`, NOT `created_at`.

## Proven Query Patterns

### 1. Find prospects by tags (Cycle #315 — PROVEN)

```sql
SELECT p.first_name, p.last_name, p.tags, p.created_date
FROM people.people p
WHERE p.status = 'new'
  AND p.tags && ARRAY['real_estate', 'entrepreneur', 'coach', 'franchise-owner', 
                       'business-owner', 'nurse', 'teacher', 'pastor', 
                       'fitness', 'wellness', 'chiropractor', 'massage', 'yoga']
ORDER BY p.created_date DESC
LIMIT 50;
```

**Performance note:** 1.74M rows. Always use LIMIT + tag filtering + ORDER BY created_date DESC. Full table scans hang.

### 2. Get emails for discovered prospects

```sql
SELECT p.first_name, p.last_name, COALESCE(e.email, 'NO_EMAIL') AS email, 
       p.city, p.state, p.tags, p.created_date
FROM people.people p
LEFT JOIN people.emails e ON e.person_id = p.id
WHERE p.status = 'new'
  AND (p.first_name, p.last_name) IN (
    ('Mark','Siegel'), ('Ron','Baetiong'), ...
  )
ORDER BY p.created_date DESC;
```

**PITFALL:** Use tuple IN with exact first_name/last_name pairs. ILIKE searches time out on 1.74M rows.

### 3. Discover available tags (find new verticals)

```sql
SELECT DISTINCT unnest(tags) AS tag, COUNT(*) AS cnt
FROM people.people
WHERE status = 'new'
GROUP BY tag
ORDER BY cnt DESC
LIMIT 30;
```

**WARNING:** This query takes 30-60 seconds even with no LIMIT on the unnest. Add LIMIT to the inner query if performance is critical.

## Tag Distribution (Cycle #315 snapshot)

The oliabo/Edina pipeline tags follow this pattern:
- `oliabo,edina_prospect` — present on ALL pipeline leads
- `real_estate` — real estate investors and agents
- `entrepreneur` — solo founders and business owners
- `coach` — business, life, and executive coaches
- `business-owner` — traditional small business owners
- `franchise-owner` — franchise operators
- `course-creator` — digital course creators
- `health`, `glp1` — health/wellness coaches

## Email Quality Assessment

Rank email quality for Got Backup viability:

| Priority | Pattern | Example | Got Backup Fit |
|----------|---------|---------|----------------|
| **HIGHEST** | Gmail or personal email | `rbbajema@gmail.com` | Real person, direct |
| **HIGH** | first-name@domain | `mike@company.com` | Small operation, accessible |
| **MEDIUM** | full-name@domain | `mary.edwards@corp.com` | Professional, corporate |
| **LOW** | hello@/contact@ domain | `hello@brand.com` | Branded, less personal |
| **SKIP** | info@/sales@/support@ | `info@company.com` | Generic, likely not decision-maker |

## Dedup Against Leads File

Before deploying, check each prospect against the leads file:

```bash
grep -c "First Last" /home/successbrian/gotbackup-agent-output/leads-found.md
```

If count > 0, the prospect is already deployed. Skip them.

## Cycle #315 Results

- Queried: 50 prospects from people.people via tag filter
- Fresh (not deployed): 27
- Emailed (verified): 25 (2 had NO_EMAIL)
- Deployed: 10 (#3005-#3014) — 7 real estate, 3 coach/entrepreneur
- Remaining pool: 17 fresh prospects ready for Cycle #316
