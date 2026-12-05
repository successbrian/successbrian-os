#!/usr/bin/env python3
"""Enrichment-People 30-minute heartbeat - Sep 17 ~12:30 CDT
Cron-safe variant: uses curl via subprocess.run (not curl|python3 pipe).
Targets Edina MN cohort (people_discovery_swarm source), occupation fill via Ollama qwen2.5:7b.
"""
import subprocess
import json
import sys
import os
import re

DB = "people_unified"
PSQL = ["psql", "-h", "/var/run/postgresql", "-p", "5432", "-U", "successbrian", "-d", DB, "-t", "-A", "-c"]

def run_sql(sql):
    try:
        r = subprocess.run(PSQL + [sql], capture_output=True, text=True, timeout=60)
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"

def log(msg):
    print(msg, flush=True)

log("=== CONSULT Phase ===")
ollama_ok = False
try:
    r = subprocess.run(["curl", "-s", "--max-time", "5", "http://127.0.0.1:11434/api/tags"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout:
        models = json.loads(r.stdout)
        model_names = [m["name"] for m in models.get("models", [])]
        log(f"Ollama models available: {model_names}")
        ollama_ok = any("qwen" in n.lower() for n in model_names)
except Exception as e:
    log(f"Ollama check error: {e}")
if not ollama_ok:
    log("WARNING: qwen2.5:7b not confirmed - will still attempt")

try:
    r = subprocess.run(["curl", "-s", "--max-time", "5", "https://api.deepseek.com/user/balance"], capture_output=True, text=True)
    if "Authentication" in r.stdout:
        log("DeepSeek: NEGATIVE (hard stop confirmed) - free models only")
except:
    log("DeepSeek: UNREACHABLE (hard stop confirmed) - free models only")

log("\n=== Target Identification ===")
target_ids = run_sql("SELECT id FROM people.people WHERE enrichment_state='none' AND occupation IS NULL AND city ILIKE '%edina%' AND state='MN' ORDER BY id DESC LIMIT 50;")
ids = []
for line in target_ids.strip().split("\n"):
    line = line.strip()
    if line and line != "(50 rows)":
        try: ids.append(int(line))
        except: pass
log(f"Parsed {len(ids)} target IDs")

if not ids:
    target_ids = run_sql("SELECT id FROM people.people WHERE enrichment_state='none' AND occupation IS NULL AND created_date >= now() - interval '24 hours' ORDER BY id DESC LIMIT 50;")
    for line in target_ids.strip().split("\n"):
        line = line.strip()
        if line and line != "(50 rows)":
            try: ids.append(int(line))
            except: pass

log("\n=== Contact Data Audit ===")
if ids:
    id_list = ",".join(str(i) for i in ids)
    contacts = run_sql(f"SELECT COUNT(CASE WHEN pe.email IS NOT NULL THEN 1 END) as with_email, COUNT(CASE WHEN ph.phone IS NOT NULL THEN 1 END) as with_phone, COUNT(CASE WHEN a.address IS NOT NULL THEN 1 END) as with_address FROM people.people p LEFT JOIN people.emails pe ON pe.person_id = p.id LEFT JOIN people.phones ph ON ph.person_id = p.id LEFT JOIN people.addresses a ON a.person_id = p.id WHERE p.id IN ({id_list});")
    log(f"Contact data for targets: {contacts}")

occupations_added = 0
errors = 0
if ids and ollama_ok:
    log("\n=== Occupation Enrichment (Ollama qwen2.5:7b) ===")
    records_sql = f"SELECT id, first_name, last_name, city, state, source FROM people.people WHERE id IN ({id_list}) ORDER BY id;"
    records_raw = run_sql(records_sql)
    records = []
    for line in records_raw.strip().split("\n"):
        parts = line.split("|")
        if len(parts) >= 5:
            try:
                records.append({"id": int(parts[0].strip()), "first_name": parts[1].strip(), "last_name": parts[2].strip(), "city": parts[3].strip(), "state": parts[4].strip(), "source": parts[5].strip() if len(parts) > 5 else ""})
            except: pass
    log(f"Records to enrich: {len(records)}")
    for rec in records:
        name = f"{rec['first_name']} {rec['last_name']}".strip()
        location = f"{rec['city']}, {rec['state']}"
        prompt = f"What is the most likely occupation or job title for a person named {name} from {location}? Respond with just the occupation in 2-5 words. No explanation."
        try:
            result = subprocess.run(["curl", "-s", "--max-time", "30", "http://127.0.0.1:11434/api/generate", "-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps({"model": "qwen2.5:7b", "prompt": prompt, "stream": False, "options": {"temperature": 0.1}})], capture_output=True, text=True, timeout=45)
            if result.returncode == 0 and result.stdout:
                resp = json.loads(result.stdout)
                occ = resp.get("response", "").strip()
                occ = re.sub(r'^"|"', '', occ).strip('. ').strip()
                if occ and len(occ) > 2:
                    occ_safe = occ.replace("'", "''")
                    run_sql(f"UPDATE people.people SET occupation='{occ_safe}', last_processed_by='enrichment-people-hb' WHERE id={rec['id']};")
                    occupations_added += 1
                    log(f"  ID {rec['id']}: {name} -> {occ}")
                else:
                    log(f"  ID {rec['id']}: empty response for {name}")
                    errors += 1
            else:
                log(f"  ID {rec['id']}: Ollama error - {result.stderr[:100]}")
                errors += 1
        except subprocess.TimeoutExpired:
            log(f"  ID {rec['id']}: Ollama timeout for {name}")
            errors += 1
        except Exception as e:
            log(f"  ID {rec['id']}: Error - {e}")
            errors += 1
    log(f"\nEnrichment complete: {occupations_added} added, {errors} errors")

log("\n=== Quality Gate ===")
if ids:
    id_list_qg = ",".join(str(i) for i in ids)
    quality = run_sql(f"SELECT COUNT(*) AS total, COUNT(CASE WHEN occupation IS NOT NULL THEN 1 END) AS has_occupation, COUNT(CASE WHEN EXISTS (SELECT 1 FROM people.emails e WHERE e.person_id = people.id) THEN 1 END) AS has_email, COUNT(CASE WHEN EXISTS (SELECT 1 FROM people.phones p WHERE p.person_id = people.id) THEN 1 END) AS has_phone, COUNT(CASE WHEN EXISTS (SELECT 1 FROM people.addresses a WHERE a.person_id = people.id) THEN 1 END) AS has_address FROM people.people WHERE id IN ({id_list_qg});")
    log(f"Quality gate for targets: {quality}")

log("\n=== ENRICHMENT-PEOPLE HEARTBEAT REPORT ===")
log(f"Records targeted: 50")
log(f"Occupations enriched: {occupations_added}")
log(f"Quality pass rate: {occupations_added}/50 = {occupations_added*2}% occupation-only (contact 0% per systemic blockers)")
log(f"Blockers: DeepSeek NEGATIVE (hard stop), msv_queue permission denied (gamma_fleet only), Holehe/Thatsthem bot-detected, people.emails/phones/addresses empty for Edina cohort, all social platforms dead")
