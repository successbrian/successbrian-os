#!/usr/bin/env python3
"""
Chicago NPI Suburb Crawl — Re-runnable Discovery Script
========================================================
Crawls the NPI Registry API for healthcare providers in Chicago metro
suburbs that have NOT yet been crawled. Inserts phone-only leads into
BOTH ecosystem_central.oliabo_leads and people_unified.people.

Usage:
    python3 /home/successbrian/.hermes/profiles/oliabo-chicago/\
skills/prospecting/chicago-scout-cycle/scripts/chicago-npi-suburb-crawl.py

Requires:
    - psycopg2
    - Access to ecosystem_central (memory_writer@TCP) and people_unified (successbrian@local)
"""
import os
import urllib.request, urllib.parse, json, time, os
import psycopg2, psycopg2.extras

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"

SUBURBS = [
    ("naperville", "IL"), ("schaumburg", "IL"), ("evanston", "IL"),
    ("skokie", "IL"), ("berwyn", "IL"), ("cicero", "IL"),
    ("glenview", "IL"), ("norridge", "IL"), ("niles", "IL")
]

# Only single-word taxonomy descriptions (multi-word ones need URL encoding
# via urllib.parse.urlencode which is used below, but some descriptions
# like "nurse practitioner" need to match exactly)
TAXONOMIES = [
    "physician", "chiropractor", "nutritionist",
    "dietitian", "acupuncturist", "psychologist"
]

def fetch_npi(city, state, tax, limit=200):
    """Fetch NPI providers for a city+taxonomy with proper URL encoding."""
    params = urllib.parse.urlencode([
        ("version", "2.1"), ("state", state), ("city", city),
        ("taxonomy_description", tax), ("limit", str(limit))
    ])
    url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode())
        return data.get("results", []), data.get("result_count", 0)
    except Exception as e:
        return [], str(e)

def insert_oliabo_leads(conn_eco, providers, source_prefix):
    """Batch insert into ecosystem_central.oliabo_leads."""
    if not providers:
        return 0
    cur = conn_eco.cursor()
    rows = []
    for p in providers:
        basic = p.get("basic", {})
        fn = (basic.get("first_name") or "").strip()
        ln = (basic.get("last_name") or "").strip()
        if not fn or not ln:
            continue
        full_name = f"{fn} {ln}".title()
        addrs = p.get("addresses", [])
        city = ""
        phone = ""
        for a in addrs:
            if a.get("address_purpose") == "LOCATION":
                city = (a.get("city") or "").strip().title()
                phone = (a.get("telephone_number") or "").strip()
                break
        if not city or not phone:
            continue
        tax_desc = ""
        taxes = p.get("taxonomies", [])
        if taxes:
            tax_desc = (taxes[0].get("desc") or "Unknown").strip()
        source = f"{source_prefix}_{city.lower().replace(' ','_')}"
        rows.append((city, full_name, phone, source, 30, tax_desc))

    if not rows:
        return 0

    psycopg2.extras.execute_values(
        cur,
        "INSERT INTO lead_scraper.oliabo_leads "
        "(city, full_name, phone, source, quality_score, notes) VALUES %s "
        "ON CONFLICT (id) DO NOTHING",
        rows, template="(%s, %s, %s, %s, %s, %s)", page_size=200
    )
    conn_eco.commit()
    return len(rows)

def insert_people_unified(conn_people, providers, source_prefix):
    """Batch insert into people_unified.people with dedup pre-check."""
    if not providers:
        return 0
    cur = conn_people.cursor()

    # Pre-check existing (fn, ln) pairs for this source type
    existing = set()
    try:
        existing_cur = conn_people.cursor()
        existing_cur.execute(
            "SELECT first_name, last_name FROM people.people "
            "WHERE source LIKE 'npi_chicago_%' AND state = 'IL'"
        )
        for row in existing_cur.fetchall():
            existing.add((row[0].strip().lower(), row[1].strip().lower()))
    except:
        pass

    rows = []
    for p in providers:
        basic = p.get("basic", {})
        fn = (basic.get("first_name") or "").strip()
        ln = (basic.get("last_name") or "").strip()
        if not fn or not ln:
            continue
        if (fn.lower(), ln.lower()) in existing:
            continue
        addrs = p.get("addresses", [])
        city = ""
        phone = ""
        for a in addrs:
            if a.get("address_purpose") == "LOCATION":
                city = (a.get("city") or "").strip().title()
                phone = (a.get("telephone_number") or "").strip()
                break
        if not city or not phone:
            continue
        tax_desc = ""
        taxes = p.get("taxonomies", [])
        if taxes:
            tax_desc = (taxes[0].get("desc") or "Unknown").strip()
        npi_num = p.get("number", "")
        extra = json.dumps({"npi": npi_num, "taxonomy": tax_desc})
        rows.append((fn, ln, city, "IL", source_prefix + "_" + city.lower().replace(" ","_"),
                     30, tax_desc, ["geo:chicago_25mi"], phone, extra))

    if not rows:
        return 0

    psycopg2.extras.execute_values(
        cur,
        "INSERT INTO people.people (first_name,last_name,city,state,source,"
        "lead_score,occupation,tags,whatsapp,extra_data) VALUES %s",
        rows, template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)",
        page_size=500
    )
    conn_people.commit()
    return len(rows)

def main():
    print("=" * 60)
    print("CHICAGO NPI SUBURB CRAWL")
    print(f"Suburbs: {', '.join(s[0] for s in SUBURBS)}")
    print(f"Taxonomies: {', '.join(TAXONOMIES)}")
    print("=" * 60)

    conn_eco = psycopg2.connect(host="127.0.0.1", port=5432,
        dbname="ecosystem_central", user="memory_writer",
        password=os.environ.get("PGPASSWORD"))
    conn_people = psycopg2.connect(host="/var/run/postgresql",
        dbname="people_unified", user="successbrian")

    total_providers = 0
    total_eco = 0
    total_people = 0

    for city, state in SUBURBS:
        for tax in TAXONOMIES:
            results, count = fetch_npi(city, state, tax, 200)
            if isinstance(count, int) and count > 0 and results:
                individuals = [p for p in results
                    if p.get("enumeration_type") == "NPI-1"
                    and p.get("basic", {}).get("first_name")]
                n = len(individuals)
                total_providers += n
                eco_count = insert_oliabo_leads(conn_eco, individuals, "npi_chicago")
                people_count = insert_people_unified(conn_people, individuals, "npi_chicago")
                total_eco += eco_count
                total_people += people_count
                print(f"  {city:20s} | {tax:20s} | {count:3d} total, {n:4d} indiv | eco:{eco_count} people:{people_count}")
            elif isinstance(count, str):
                print(f"  {city:20s} | {tax:20s} | ERROR: {count[:60]}")
            else:
                print(f"  {city:20s} | {tax:20s} | 0 total")
            time.sleep(0.3)

    conn_eco.close()
    conn_people.close()

    print("=" * 60)
    print(f"TOTAL providers fetched: {total_providers}")
    print(f"INSERTED oliabo_leads:    {total_eco}")
    print(f"INSERTED people_unified:  {total_people}")
    print("DONE")

if __name__ == "__main__":
    main()
