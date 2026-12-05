#!/usr/bin/env python3
"""
Oliabo Nashville Search Cycle — Fresno Metro Adaptation
Cron-mode safe: curl via subprocess, no urllib, no execute_code.
Discovers healthcare providers via NPI Registry API for Fresno metro.
Inserts into people_unified.people with source='nashville_search', pipeline='oliabo_nashville'.
"""
import subprocess, json, time, os, sys

# === CONFIGURATION ===
CITIES = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]
EXTENDED_CITIES = [
    "orange cove", "lemoore", "coalinga", "sanger", "corcoran",
    "chowchilla", "porterville", "exeter", "dinuba", "woodlake",
    "kerman", "reynolds", "three rivers", "lindsay", "parlier",
    "fowler", "kingsburg", "selma", "farmersville", "cutler"
]
TARGET_CITIES_LOWER = set(c.lower() for c in CITIES + EXTENDED_CITIES)
TAXONOMIES = [
    "chiropractor", "nutritionist", "dietitian", "massage therapist",
    "acupuncturist", "physical therapist", "occupational therapist",
    "nurse practitioner", "registered nurse", "dentist", "pharmacist",
    "psychologist", "social worker", "midwife", "optometrist", "physician"
]
NPI_API = "https://npiregistry.cms.hhs.gov/api/"
SOURCE_TAG = "nashville_search"
PIPELINE_TAG = "oliabo_nashville"
DB = "people_unified"
DB_ROLE = "successbrian"
ECOSYSTEM_DB = "ecosystem_central"
ECOSYSTEM_ROLE = "memory_writer"
PGPASS = "Mem0ry_Wr1t3!2026"
BATCH_SIZE = 500

def curl_json(url):
    cmd = [
        "curl", "-sL", "--compressed",
        "-A", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        url
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except Exception:
        return None

def pg_unix(sql, db=DB, role=DB_ROLE):
    try:
        r = subprocess.run(
            ["psql", "-U", role, "-d", db, "-t", "-A", "-c", sql],
            capture_output=True, text=True, timeout=30
        )
        return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr.strip()}"
    except Exception as e:
        return f"ERROR: {e}"

def pg_tcp_insert(sql):
    env = os.environ.copy()
    env["PGPASSWORD"] = PGPASS
    try:
        r = subprocess.run(
            ["psql", "-h", "127.0.0.1", "-U", ECOSYSTEM_ROLE, "-d", ECOSYSTEM_DB, "-c", sql],
            capture_output=True, text=True, timeout=30, env=env
        )
        return r.returncode == 0
    except Exception:
        return False

def get_loc_phone(provider):
    for addr in provider.get("addresses", []):
        if addr.get("address_purpose") == "LOCATION":
            return addr.get("telephone_number", "")
    return ""

def title_case_name(name):
    if not name:
        return ""
    return " ".join(p.capitalize() for p in name.strip().split())

# === STEP 1: Load existing names for dedup ===
print("Loading existing pipeline names for dedup...")
existing_sql = f"""
SELECT LOWER(p.first_name), LOWER(p.last_name), LOWER(COALESCE(p.city, ''))
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = '{PIPELINE_TAG}'
  AND LOWER(p.source) = '{SOURCE_TAG}';
"""
existing_raw = pg_unix(existing_sql)
existing = set()
if existing_raw and not existing_raw.startswith("ERROR"):
    for line in existing_raw.split("\n"):
        parts = line.split("|")
        if len(parts) >= 3:
            existing.add((parts[0], parts[1], parts[2]))

print(f"  Existing {SOURCE_TAG} in {PIPELINE_TAG}: {len(existing)}")

# Also load all existing people with this source to avoid dupes across pipelines
existing_people_sql = f"""
SELECT LOWER(first_name), LOWER(last_name), LOWER(COALESCE(city, ''))
FROM people.people
WHERE source = '{SOURCE_TAG}';
"""
existing_people_raw = pg_unix(existing_people_sql)
existing_people = set()
if existing_people_raw and not existing_people_raw.startswith("ERROR"):
    for line in existing_people_raw.split("\n"):
        parts = line.split("|")
        if len(parts) >= 3:
            existing_people.add((parts[0], parts[1], parts[2]))

print(f"  Existing {SOURCE_TAG} in all pipelines: {len(existing_people)}")

# === STEP 2: NPI Discovery ===
seen = set()
new_leads = []
total_checked = 0

for city in CITIES:
    for tax in TAXONOMIES:
        skip = 0
        while True:
            params = (
                f"version=2.1&state=CA&city={city}"
                f"&taxonomy_description={tax.replace(' ', '+')}"
                f"&limit=200&enumeration_type=NPI-1&skip={skip}"
            )
            url = f"{NPI_API}?{params}"
            data = curl_json(url)
            if not data:
                break
            results = data.get("results", [])
            if not results:
                break
            for prov in results:
                basic = prov.get("basic", {}) or {}
                first_raw = basic.get("first_name", "")
                last_raw = basic.get("last_name", "")
                if not first_raw or not last_raw:
                    continue
                first = title_case_name(first_raw)
                last = title_case_name(last_raw)
                key = (first.lower(), last.lower())
                if key in seen:
                    continue
                seen.add(key)
                total_checked += 1

                # Geo-filter by LOCATION address
                loc_city = ""
                phone = get_loc_phone(prov)
                for addr in prov.get("addresses", []):
                    if addr.get("address_purpose") == "LOCATION":
                        loc_city = addr.get("city", "").lower()
                        break
                if not loc_city:
                    continue
                if loc_city not in TARGET_CITIES_LOWER:
                    continue

                # Dedup against existing people across all pipelines
                people_key = (first.lower(), last.lower(), loc_city)
                if people_key in existing_people:
                    continue

                # Get taxonomy from taxonomies[0].desc
                taxonomies = prov.get("taxonomies", [])
                occupation = taxonomies[0].get("desc", tax) if taxonomies else tax

                new_leads.append({
                    "first_name": first,
                    "last_name": last,
                    "city": loc_city.title(),
                    "state": "CA",
                    "phone": phone,
                    "occupation": occupation,
                    "source": SOURCE_TAG,
                })
            skip += len(results)
            if len(results) < 200:
                break
            time.sleep(0.3)
        time.sleep(0.3)

print(f"NPI discovery complete: {total_checked} checked, {len(new_leads)} new leads")

# === STEP 3: Batch insert into people_unified in chunks ===
if not new_leads:
    print("No new leads to insert.")
    # Still report
    report_detail = json.dumps({
        "new_leads": 0,
        "total_checked": total_checked,
        "cities": CITIES,
        "taxonomies": TAXONOMIES,
        "source": SOURCE_TAG,
        "pipeline": PIPELINE_TAG,
        "note": "NPI Registry discovery for Fresno metro via nashville_search cycle adaptation"
    })
    safe_detail = report_detail.replace("'", "''")
    safe_summary = f"Nashville search cycle (Fresno metro): 0 new NPI leads inserted".replace("'", "''")
    report_sql = f"""
    INSERT INTO lead_scraper.agent_reports
        (agent_name, report_type, summary, details, created_at)
    VALUES (
        'oliabo-nashville',
        'fresno_npi_discovery',
        '{safe_summary}',
        '{safe_detail}'::jsonb,
        NOW()
    );
    """
    pg_tcp_insert(report_sql)
    print("Report written to agent_reports")
    sys.exit(0)

total_inserted = 0
for i in range(0, len(new_leads), BATCH_SIZE):
    batch = new_leads[i:i+BATCH_SIZE]
    values = []
    for lead in batch:
        fn = lead["first_name"].replace("'", "''")
        ln = lead["last_name"].replace("'", "''")
        city = lead["city"].replace("'", "''")
        occ = lead["occupation"].replace("'", "''")
        values.append(f"('{fn}', '{ln}', '{SOURCE_TAG}', '{city}', 'CA', 50, '{occ}', 'suspect', NOW())")

    values_sql = ", ".join(values)
    people_sql = f"""
    INSERT INTO people.people
        (first_name, last_name, source, city, state, lead_score, occupation, status, created_date)
    VALUES {values_sql}
    ON CONFLICT DO NOTHING;
    """
    r = pg_unix(people_sql)
    if r and not r.startswith("ERROR"):
        for line in r.split("\n"):
            if "INSERT 0" in line:
                try:
                    total_inserted += int(line.split("INSERT 0")[1].strip())
                except ValueError:
                    pass
                break
    else:
        print(f"Batch {i} error: {r}")
    time.sleep(0.1)

print(f"Inserted {total_inserted} people records")

# === STEP 4: Link newly inserted records to pipeline ===
if total_inserted > 0:
    pipe_sql = f"""
    INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state)
    SELECT id, '{PIPELINE_TAG}', 'suspect', 50, city, state
    FROM people.people
    WHERE source = '{SOURCE_TAG}'
      AND lead_score = 50
      AND status = 'suspect'
      AND created_date >= NOW() - INTERVAL '5 minutes'
      AND id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = '{PIPELINE_TAG}')
    ON CONFLICT DO NOTHING;
    """
    pipe_result = pg_unix(pipe_sql)
    if pipe_result and not pipe_result.startswith("ERROR"):
        for line in pipe_result.split("\n"):
            if "INSERT 0" in line:
                try:
                    linked = int(line.split("INSERT 0")[1].strip())
                    print(f"Linked {linked} records to pipeline {PIPELINE_TAG}")
                except ValueError:
                    pass
                break
    else:
        print(f"Pipeline link issue: {pipe_result}")

# === STEP 5: Insert phones (chunked) ===
if new_leads:
    phone_rows = []
    for lead in new_leads:
        if lead["phone"]:
            fn = lead["first_name"].replace("'", "''")
            ln = lead["last_name"].replace("'", "''")
            city = lead["city"].replace("'", "''")
            phone = lead["phone"].replace("'", "''")
            phone_rows.append(
                f"('{fn}', '{ln}', '{city}', '{phone}', 'work')"
            )

    if phone_rows:
        for i in range(0, len(phone_rows), BATCH_SIZE):
            chunk = phone_rows[i:i+BATCH_SIZE]
            phone_sql = f"""
            INSERT INTO people.phones (person_id, phone, phone_type)
            SELECT p.id, t.phone, t.phone_type
            FROM (VALUES {", ".join(chunk)}) AS t(first_name, last_name, city, phone, phone_type)
            JOIN people.people p
              ON lower(p.first_name) = lower(t.first_name)
              AND lower(p.last_name) = lower(t.last_name)
              AND lower(p.city) = lower(t.city)
              AND p.source = '{SOURCE_TAG}'
            ON CONFLICT DO NOTHING;
            """
            phone_result = pg_unix(phone_sql)
            if phone_result and not phone_result.startswith("ERROR"):
                for line in phone_result.split("\n"):
                    if "INSERT 0" in line:
                        try:
                            print(f"Inserted {line.split('INSERT 0')[1].strip()} phone records")
                        except ValueError:
                            pass
                        break
            else:
                print(f"Phone insert issue: {phone_result}")

# === STEP 6: Report to agent_reports ===
new_count = total_inserted
report_detail = json.dumps({
    "new_leads": new_count,
    "total_checked": total_checked,
    "cities": CITIES,
    "taxonomies": TAXONOMIES,
    "source": SOURCE_TAG,
    "pipeline": PIPELINE_TAG,
    "note": "NPI Registry discovery for Fresno metro via nashville_search cycle adaptation"
})
safe_detail = report_detail.replace("'", "''")
safe_summary = f"Nashville search cycle (Fresno metro): {new_count} new NPI leads inserted".replace("'", "''")

report_sql = f"""
INSERT INTO lead_scraper.agent_reports
    (agent_name, report_type, summary, details, created_at)
VALUES (
    'oliabo-nashville',
    'fresno_npi_discovery',
    '{safe_summary}',
    '{safe_detail}'::jsonb,
    NOW()
);
"""
if pg_tcp_insert(report_sql):
    print("Report written to agent_reports")
else:
    print("Failed to write agent_reports")

# === STEP 7: A2A report attempt (may fail in cron mode — fallback to agent_reports) ===
try:
    from urllib.request import Request, urlopen
    hub_payload = json.dumps({
        "jsonrpc": "2.0",
        "method": "message/send",
        "params": {
            "sender": "oliabo-nashville",
            "to": "altair",
            "message": f"Fresno metro NPI discovery: {new_count} new leads inserted into {PIPELINE_TAG}"
        },
        "id": 1
    }).encode()
    req = Request(
        "http://100.118.196.66:18087/jsonrpc",
        data=hub_payload,
        headers={"Content-Type": "application/json"}
    )
    with urlopen(req, timeout=10) as resp:
        print(f"A2A report sent: {resp.status}")
except Exception as e:
    print(f"A2A report skipped (expected in cron mode): {e}")

print(f"=== CYCLE COMPLETE: {new_count} new Fresno metro leads in {PIPELINE_TAG} ===")
