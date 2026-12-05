# Temp Table + COPY Session Scope Pitfall

**Problem:** `CREATE TEMP TABLE ... ON COMMIT DROP` + `\copy` must execute in the **same psql session**. Temp tables are session-scoped — they don't persist across subprocess calls.

## The Failure (Aug 29, 2026)

```python
# Step 1: Create temp table (subprocess 1)
subprocess.run(["psql", "-c", "CREATE TEMP TABLE _new_leads (...) ON COMMIT DROP;"])

# Step 2: COPY data (subprocess 2 - DIFFERENT SESSION!)
subprocess.run(["psql", "-c", "\\copy _new_leads FROM STDIN;"], input=data)
# ERROR: relation "_new_leads" does not exist
```

Each `subprocess.run(["psql", ...])` creates a new connection/session. The temp table created in step 1 dies when that session ends.

## Root Cause

PostgreSQL temp tables are bound to the session that created them. `ON COMMIT DROP` means they're dropped at transaction end, but even without that, they don't survive session termination.

## Working Solutions

### Solution 1: Single psql Process with Script File + Stdin (Recommended)

```python
script = """
BEGIN;
CREATE TEMP TABLE _new_leads (
    first_name text, last_name text, city text, state text,
    occupation text, email text, phone text, lead_score smallint
) ON COMMIT DROP;

\copy _new_leads FROM STDIN;

INSERT INTO people.people (...)
SELECT n.* FROM _new_leads n
WHERE NOT EXISTS (SELECT 1 FROM people.people p WHERE ...)
RETURNING id, first_name, last_name, city;

COMMIT;
"""

with tempfile.NamedTemporaryFile(mode='w', suffix='.sql', delete=False) as f:
    f.write(script)
    script_path = f.name

# Single psql process: script via -f, COPY data via stdin
proc = subprocess.Popen(
    ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
     "-v", "ON_ERROR_STOP=1", "-f", script_path],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
stdout, stderr = proc.communicate(input=copy_data, timeout=300)
```

### Solution 2: Single psql Command with Heredoc

```bash
psql -h /var/run/postgresql -U successbrian -d people_unified <<'EOF'
BEGIN;
CREATE TEMP TABLE _new_leads (...) ON COMMIT DROP;
\copy _new_leads FROM STDIN;
INSERT INTO target (...) SELECT ... FROM _new_leads ...;
COMMIT;
EOF
```

But requires feeding COPY data separately — trickier in Python.

### Solution 3: Write COPY Data to Temp File, Use Single psql

```python
# Write COPY data to file
with open('/tmp/copy_data.tsv', 'w') as f:
    f.write(copy_data)

# Single psql call reads both script and data
script = f"""
BEGIN;
CREATE TEMP TABLE _new_leads (...) ON COMMIT DROP;
\copy _new_leads FROM '/tmp/copy_data.tsv';
INSERT INTO ...;
COMMIT;
"""
subprocess.run(["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
                "-v", "ON_ERROR_STOP=1", "-c", script])
```

## COPY Data Format (Tab-Separated)

```python
copy_lines = []
for lead in leads:
    safe_first = lead['first'].replace('"', '""').replace('\t', ' ').replace('\n', ' ')
    safe_last = lead['last'].replace('"', '""').replace('\t', ' ').replace('\n', ' ')
    safe_city = lead['city'].replace('"', '""')
    safe_occ = lead.get('occupation', '').replace('"', '""')
    safe_email = lead.get('email', '').replace('"', '""')
    safe_phone = lead.get('phone', '').replace('"', '""')
    copy_lines.append(f"{safe_first}\t{safe_last}\t{safe_city}\tCA\t{safe_occ}\t{safe_email}\t{safe_phone}\t{lead.get('lead_score',55)}")

copy_data = "\n".join(copy_lines)
```

**Critical:** Escape tabs (`\t`) and newlines (`\n`) in values — replace with spaces. Escape double quotes by doubling.

## Verification

| Test | Result |
|------|--------|
| Multi-subprocess temp table | ❌ FAILS: relation does not exist |
| Single psql with -f + stdin | ✅ WORKS |
| Single psql with heredoc | ✅ WORKS (but harder in Python) |
| psql with \copy from file | ✅ WORKS |

## Aug 29, 2026 Incident

Web discovery found 95 clean candidates (Meetup 46, Blue Moon Yoga 53, FYT 3). Batch insert attempted via multi-subprocess temp table pattern. Result: 0 inserted, "relation '_web_candidates' does not exist". Fixed by switching to single-session pattern.