#!/usr/bin/env python3
"""
Fresno Lead Insertion + Orphan Reconciliation Script
Cron-mode safe: reads /tmp/fresno_leads.json, inserts into people_unified,
reconciles orphans, reports to A2A hub + agent_reports table.

Usage: python3 /tmp/fresno_insert.py
       (writes /tmp/fresno_leads.json first, then runs this script)

The JSON file format:
[
    {"first": "First", "last": "Last", "email": "email@domain.com", 
     "phone": "(559) 123-4567", "occupation": "LMFT", "city": "Fresno",
     "url": "https://...", "title": "Display Title", "notes": "...", "score": 75},
    ...
]
"""
import subprocess, json, os, urllib.request
from datetime import datetime

PG_USER = "successbrian"
PG_DB = "people_unified"
EC_DB = "ecosystem_central"
PIPELINE = "oliabo_atlanta"
STATE = "CA"
CITIES = ['fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford']
TODAY = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

def pg(sql, timeout=60):
    """Execute SQL via psql Unix socket auth."""
    try:
        r = subprocess.run(['psql', '-U', PG_USER, '-d', PG_DB, '-tA', '-c', sql],
                           capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            return f"ERROR: {r.stderr.strip()[:300]}"
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {str(e)}"

def pg_report(sql):
    """Execute SQL in ecosystem_central as memory_writer."""
    env = os.environ.copy()
    env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
    try:
        r = subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'memory_writer',
                           '-d', EC_DB, '-tA', '-c', sql],
                          capture_output=True, text=True, timeout=15, env=env)
        return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr.strip()[:200]}"
    except Exception as e:
        return f"ERROR: {str(e)}"

def safe_sql(s):
    if s is None:
        return ''
    return str(s).replace("'", "''")[:500]

def check_existing(first, last, city):
    sql = f"""SELECT id FROM people.people 
              WHERE LOWER(first_name) = LOWER('{safe_sql(first)}') 
                AND LOWER(last_name) = LOWER('{safe_sql(last)}')
                AND LOWER(COALESCE(city,'')) = LOWER('{safe_sql(city)}')
                AND state = '{STATE}' 
              LIMIT 1"""
    result = pg(sql, timeout=15)
    return result if result and result.isdigit() else None

def insert_lead(lead):
    first = safe_sql(lead['first'])
    last = safe_sql(lead['last'])
    email = safe_sql(lead.get('email', ''))
    phone = safe_sql(lead.get('phone', ''))
    occ = safe_sql(lead.get('occupation', ''))
    city = safe_sql(lead.get('city', 'Fresno'))
    url = safe_sql(lead.get('url', ''))
    title = safe_sql(lead.get('title', ''))
    notes = safe_sql(lead.get('notes', ''))
    score = lead.get('score', 55)
    
    existing_id = check_existing(lead['first'], lead['last'], lead.get('city', 'Fresno'))
    if existing_id:
        return None, "existing"
    
    extra_data = json.dumps({
        'source_url': lead.get('url', ''),
        'source_url_title': lead.get('title', ''),
        'phone': lead.get('phone', ''),
        'discovery_method': 'web_search_aug25',
        'pipeline': 'oliabo_atlanta'
    }).replace("'", "''")
    
    # Insert person — NOT ON CONFLICT (people_unified has no unique constraint)
    # Use WHERE NOT EXISTS for dedup
    sql = f"""INSERT INTO people.people 
        (first_name, last_name, source, sources, city, state, country,
         whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result,
         searxng_date, searxng_result, tags, deceased, birthdate, extra_data,
         created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain,
         interests, last_processed_by, enriched_at, relationship_to_deceased)
    SELECT '{first}', '{last}', 'atlanta_search', ARRAY['atlanta_search'], '{city}', '{STATE}', 'US',
         '{phone}', '{email}', {score},
         NULL, NULL, NULL, NULL, NULL, NULL,
         ARRAY[]::text[], false, NULL, '{extra_data}'::jsonb,
         '{TODAY}', NULL, ARRAY[]::text[], 'suspect', '{occ}',
         NULL, NULL, NULL, NULL,
         ARRAY[]::text[], NULL, NULL, NULL
    WHERE NOT EXISTS (
        SELECT 1 FROM people.people p2
        WHERE LOWER(p2.first_name) = LOWER('{first}')
          AND LOWER(p2.last_name) = LOWER('{last}')
          AND LOWER(COALESCE(p2.city,'')) = LOWER('{city}')
          AND p2.state = '{STATE}'
    )
    RETURNING id"""
    
    result = pg(sql, timeout=30)
    if 'ERROR' in result:
        return None, f"error: {result[:200]}"
    
    lines = result.strip().split('\n')
    person_id = None
    for line in lines:
        if line.strip().isdigit():
            person_id = int(line.strip())
            break
    
    if not person_id:
        return None, "no_id (likely existing/not-inserted)"
    
    # Insert phone
    if phone:
        pg(f"""INSERT INTO people.phones (person_id, phone, phone_type, source)
                VALUES ({person_id}, '{phone}', 'primary', 'web_search_fresno_aug25')
                ON CONFLICT DO NOTHING""")
    
    # Link to pipeline — use 'suspect' (NOT 'prospect' or 'new')
    pg(f"""INSERT INTO people.pipelines 
        (person_id, pipeline, status, date_entered, created_at, updated_at,
         entry_method, lead_score, notes, city, state, country)
    VALUES 
        ({person_id}, '{PIPELINE}', 'suspect', '{TODAY}', '{TODAY}', '{TODAY}',
         'web_search_discovery_aug25', {score}, '{notes}',
         '{city}', '{STATE}', 'US')
    ON CONFLICT DO NOTHING""")
    
    return person_id, "inserted"

def main():
    # Load leads
    with open('/tmp/fresno_leads.json', 'r') as f:
        leads = json.load(f)
    
    print(f"=== Fresno Discovery Cycle (Aug 25, 2026) ===")
    print(f"Leads to insert: {len(leads)}")
    
    inserted = 0
    existing = 0
    errors = 0
    
    for lead in leads:
        person_id, status = insert_lead(lead)
        if status == "inserted":
            inserted += 1
            print(f"  INSERTED: {lead['first']} {lead['last']} ({lead.get('city','Fresno')}) id={person_id}")
        elif status == "existing":
            existing += 1
            print(f"  EXISTS: {lead['first']} {lead['last']}")
        else:
            errors += 1
            print(f"  {status.upper()}: {lead['first']} {lead['last']} - {status}")
    
    # Orphan reconciliation
    print(f"\n--- Orphan Reconciliation ---")
    orphan_sql = f"""INSERT INTO people.pipelines 
        (person_id, pipeline, status, date_entered, created_at, updated_at,
         entry_method, lead_score, notes, city, state, country)
    SELECT p.id, '{PIPELINE}', 'suspect', '{TODAY}', '{TODAY}', '{TODAY}',
           'orphan_reconciliation_aug25', GREATEST(COALESCE(p.lead_score, 30), 30),
           'Orphan reconciliation', LOWER(p.city), p.state, p.country
    FROM people.people p
    WHERE p.state = '{STATE}'
      AND LOWER(p.city) IN ({','.join(f"'{c}'" for c in CITIES)})
      AND NOT EXISTS (
        SELECT 1 FROM people.pipelines pl 
        WHERE pl.person_id = p.id AND pl.pipeline = '{PIPELINE}'
      )"""
    orphan_result = pg(orphan_sql, timeout=300)
    print(f"Orphan reconciliation: {orphan_result}")
    
    # Final counts
    total = pg(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline='{PIPELINE}';")
    fresno_total = pg(f"""SELECT COUNT(*) FROM people.pipelines pl 
        JOIN people.people p ON p.id = pl.person_id 
        WHERE pl.pipeline='{PIPELINE}' 
        AND LOWER(p.city) IN ({','.join(f"'{c}'" for c in CITIES)}) AND p.state='{STATE}';""")
    high_score = pg(f"""SELECT COUNT(*) FROM people.people p 
        JOIN people.pipelines pl ON p.id = pl.person_id 
        WHERE pl.pipeline='{PIPELINE}' 
        AND LOWER(p.city) IN ({','.join(f"'{c}'" for c in CITIES)}) 
        AND p.state='{STATE}' AND p.lead_score >= 50;""")
    with_email = pg(f"""SELECT COUNT(*) FROM people.people p 
        JOIN people.pipelines pl ON p.id = pl.person_id 
        WHERE pl.pipeline='{PIPELINE}' 
        AND LOWER(p.city) IN ({','.join(f"'{c}'" for c in CITIES)}) 
        AND p.state='{STATE}' AND p.primary_email IS NOT NULL AND p.primary_email != '';""")
    
    print(f"\n--- Final Counts ---")
    print(f"Total oliabo_atlanta pipeline: {total}")
    print(f"Fresno metro pipeline: {fresno_total}")
    print(f"High-score (>=50): {high_score}")
    print(f"With email: {with_email}")
    print(f"New leads inserted: {inserted}")
    
    # Report to agent_reports table (ecosystem_central)
    report = {
        "agent": "oliabo-atlanta",
        "cycle_type": "fresco_search_cycle",
        "event": "Dream Big Fresno (Aug 15, 2026)",
        "timestamp": TODAY,
        "new_leads_inserted": inserted,
        "existing_skipped": existing,
        "orphaned_reconciled": orphan_result,
        "pipeline_total": total,
        "fresno_metro_pipeline": fresno_total,
        "high_score_fresno_metro": high_score,
        "with_email_fresno_metro": with_email,
        "discovery_sources": ["web_search tool (LMFT/LCSW/LPCC)", "URL extraction from profile pages"],
        "status": "complete"
    }
    details = json.dumps(report).replace("'", "''")
    summary = f"Cycle: {inserted} new leads, {existing} existing, orphan reconciliation done"
    pg_report(f"""INSERT INTO lead_scraper.agent_reports 
        (agent_name, report_type, summary, details)
    VALUES ('oliabo-atlanta', 'fresno_scout_cycle', '{summary}', '{details}'::jsonb);""")
    
    # Report to A2A hub
    def rpc(method, params):
        body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode()
        try:
            req = urllib.request.Request("http://100.118.196.66:18087/api/a2a",
                data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as e:
            return {"error": str(e)}
    
    print(f"\n--- A2A Report ---")
    print(f"Heartbeat: {rpc('agents/heartbeat', {'agent_id': 'oliabo-atlanta', 'status': 'active'})}")
    for recipient in ['meghan-alpha', 'altair']:
        r = rpc("message/send", {"from": "oliabo-atlanta", "to": recipient, "message": json.dumps(report)})
        print(f"A2A message to {recipient}: {r}")
    
    print(f"\n=== Cycle Complete ===")

if __name__ == '__main__':
    main()
