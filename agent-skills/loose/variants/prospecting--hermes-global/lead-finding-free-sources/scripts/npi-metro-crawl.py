#!/usr/bin/env python3
"""
NPI Metro Crawl — reusable template for any US metro area.
Crawls NPI Registry API for suburbs × wellness taxonomies,
inserts into people_unified.people, and links to pipeline.

Usage:
  Edit SUBURBS, STATE, METRO, TAXONOMIES near the bottom, then run:
    python3 npi-metro-crawl.py

Proven:
  Chicago IL — 60 suburbs × 12 taxonomies → 7,468 providers in ~5 min (Jul 13, 2026)
  Atlanta GA — 38 suburbs × 10 taxonomies → 10,456 providers (Jul 12, 2026)
"""

import json, urllib.request, urllib.parse, time, sys

TAXONOMIES_DEFAULT = [
    "nutritionist", "dietitian", "chiropractor", "acupuncturist",
    "massage therapist", "physical therapist", "nurse practitioner",
    "social worker", "psychologist", "occupational therapist",
    "physician assistant", "athletic trainer"
]


def fetch_npi(state, city, taxonomy, limit=50, skip=0):
    """Fetch NPI providers for a city/taxonomy combo. Returns dict."""
    params = [
        ("version", "2.1"), ("state", state),
        ("city", city.lower()), ("taxonomy_description", taxonomy),
        ("limit", str(limit)), ("enumeration_type", "NPI-1"),
        ("skip", str(skip))
    ]
    url = "https://npiregistry.cms.hhs.gov/api/?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"error": str(e), "results": [], "result_count": 0}


def crawl_metro(conn, suburbs, state, metro, taxonomies, source=None, score=55, delay=0.3):
    """
    Crawl NPI for all suburb × taxonomy combos, insert into people.people.
    
    Args:
        conn: psycopg2 connection to people_unified
        suburbs: list of city name strings
        state: 2-letter state code (e.g. 'IL', 'GA')
        metro: metro area name for geo tag (e.g. 'chicago')
        taxonomies: list of taxonomy description strings
        source: source name (default: f'npi_{metro}')
        score: baseline lead_score (default: 55)
        delay: seconds between API calls (default: 0.3)
    
    Returns:
        (total_inserted, total_skipped) tuple
    """
    from psycopg2.extras import execute_values
    
    if source is None:
        source = f"npi_{metro}"
    
    total_new = 0
    skipped = 0
    errors = 0
    
    for city in suburbs:
        city = city.strip()
        if not city:
            continue
        for tax in taxonomies:
            tax = tax.strip()
            if not tax:
                continue
            try:
                data = fetch_npi(state, city, tax, 50)
                results = data.get("results", [])
                if not results:
                    skipped += 1
                    continue
                
                # Filter to NPI-1 (individuals only)
                individuals = [r for r in results if r.get("enumeration_type") == "NPI-1"]
                if not individuals:
                    skipped += 1
                    continue
                
                # Check for more than 50 results (pagination)
                if data.get("result_count", 0) >= 50:
                    data2 = fetch_npi(state, city, tax, 50, 50)
                    individuals += [r for r in data2.get("results", [])
                                    if r.get("enumeration_type") == "NPI-1"]
                
                rows = []
                for p in individuals:
                    basic = p.get("basic", {})
                    fn = basic.get("first_name", "").title()
                    ln = basic.get("last_name", "").title()
                    if not fn or not ln or len(fn) < 2 or len(ln) < 2:
                        continue  # Skip organizations
                    addrs = p.get("addresses", [])
                    loc_addr = next((a for a in addrs if a.get("address_purpose") == "LOCATION"),
                                    addrs[0] if addrs else {})
                    prac_city = loc_addr.get("city", city).title()
                    phone = loc_addr.get("telephone_number", "")
                    tax_desc = p.get("taxonomies", [{}])[0].get("desc", tax)
                    npi = p.get("number", "")
                    tags = [f"geo:{metro}_50mi"]
                    extra = json.dumps({"npi": npi, "taxonomy": tax_desc})
                    rows.append((fn, ln, prac_city, state, source, score,
                                 tax_desc, tags, phone, extra))
                
                if rows:
                    execute_values(
                        conn.cursor(),
                        "INSERT INTO people.people "
                        "(first_name,last_name,city,state,source,lead_score,"
                        "occupation,tags,whatsapp,extra_data) VALUES %s "
                        "ON CONFLICT DO NOTHING",
                        rows,
                        template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)",
                        page_size=500
                    )
                    conn.commit()
                    n = len(rows)
                    total_new += n
                    sys.stderr.write(f"  {city:25s} | {tax:22s} | {len(individuals):3d} found | {n:3d} inserted\n")
                else:
                    sys.stderr.write(f"  {city:25s} | {tax:22s} | {len(individuals):3d} found | 0 inserted (filtered)\n")
                
                time.sleep(delay)
            except Exception as e:
                sys.stderr.write(f"  {city:25s} | {tax:22s} | ERROR: {e}\n")
                errors += 1
                time.sleep(1.0)
    
    return total_new, errors, skipped


def link_pipeline(conn, source, pipeline, metro):
    """
    Link all untagged people from a given source to the pipeline.
    
    Args:
        conn: psycopg2 connection to people_unified
        source: source name in people.people (e.g. 'npi_chicago')
        pipeline: pipeline name (e.g. 'oliabo_chicago')
        metro: metro name for geo tag
    
    Returns:
        Number of people linked
    """
    from psycopg2.extras import execute_values
    
    cur = conn.cursor()
    
    # Find untagged people
    cur.execute("""
        SELECT p.id, p.city FROM people.people p
        WHERE p.source = %s AND p.state = %s
        AND NOT EXISTS (
            SELECT 1 FROM people.pipelines pl
            WHERE pl.person_id = p.id AND pl.pipeline = %s
        )
    """, (source, metro_source_state(metro), pipeline))
    
    untagged = cur.fetchall()
    if not untagged:
        return 0
    
    rows = [(pid, pipeline, 'suspect', city or metro.title(), metro_source_state(metro), 'US')
            for pid, city in untagged]
    
    execute_values(
        cur,
        "INSERT INTO people.pipelines (person_id, pipeline, status, city, state, country) "
        "VALUES %s ON CONFLICT DO NOTHING",
        rows,
        template="(%s, %s, %s, %s, %s, %s)",
        page_size=500
    )
    conn.commit()
    
    # Add geo tag
    cur.execute("""
        UPDATE people.people p
        SET tags = array_append(tags, %s)
        WHERE p.source = %s AND p.state = %s
        AND NOT (%s = ANY(p.tags))
    """, (f"geo:{metro}_50mi", source, metro_source_state(metro), f"geo:{metro}_50mi"))
    conn.commit()
    
    return len(untagged)


def metro_source_state(metro):
    """Return state code for a well-known metro. Extend as needed."""
    lookup = {"chicago": "IL", "atlanta": "GA", "nashville": "TN",
              "edina": "MN", "minneapolis": "MN"}
    return lookup.get(metro, "??")


# ============================================================
# EXAMPLE: Chicago Metro Crawl
# ============================================================
if __name__ == "__main__":
    import psycopg2
    
    # ---- CONFIGURE HERE ----
    STATE = "IL"
    METRO = "chicago"
    SUBURBS = [
        "hanover park", "streamwood", "bartlett", "carpentersville",
        "algonquin", "lake zurich", "mundelein", "antioch",
        "grayslake", "gurnee", "lindenhurst", "round lake",
        "calumet city", "dolton", "harvey", "lansing",
        "south holland", "chicago heights", "park forest", "matteson",
        "richton park", "flossmoor", "homewood", "olympia fields",
        "westchester", "broadview", "maywood", "bellwood",
        "melrose park", "schiller park", "franklin park", "river grove",
        "lincolnwood", "morton grove", "niles", "prospect heights",
        "mount prospect", "rolling meadows", "arlington heights",
        "addison", "bensenville", "elmwood park", "berkeley",
        "hillside", "oakbrook terrace", "western springs",
        "willow springs", "hometown", "worth", "chicago ridge",
        "palos hills", "palos park", "palos heights", "orland hills",
        "new lenox", "frankfort", "manhattan"
    ]
    TAXONOMIES = TAXONOMIES_DEFAULT
    SOURCE = f"npi_{METRO}"
    PIPELINE = f"oliabo_{METRO}"
    # ---- END CONFIG ----
    
    print(f"Testing NPI API...")
    test = fetch_npi(STATE, "chicago", "nutritionist", 2)
    if "error" in test or not test.get("results"):
        print(f"NPI API FAILED: {test.get('error', 'no results')}")
        sys.exit(1)
    print(f"NPI API OK. Starting crawl of {len(SUBURBS)} suburbs × {len(TAXONOMIES)} taxonomies...")
    
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian",
                            dbname="people_unified")
    
    total, errors, skipped = crawl_metro(conn, SUBURBS, STATE, METRO,
                                          TAXONOMIES, source=SOURCE)
    print(f"\n=== CRAWL DONE ===")
    print(f"Inserted: {total}")
    print(f"Errors:   {errors}")
    print(f"Skipped:  {skipped}")
    
    if total > 0:
        print(f"\nLinking {total} new leads to pipeline {PIPELINE}...")
        linked = link_pipeline(conn, SOURCE, PIPELINE, METRO)
        print(f"Linked:   {linked}")
    
    conn.close()
    print("\nDone.")
