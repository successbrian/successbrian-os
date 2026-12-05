#!/usr/bin/env python3
"""
Import Legacy.com AJC Atlanta obituary sitemap into people_unified pipeline.

Usage: python3 /path/to/legacy-ajc-sitemap-import.py

Fetches sitemap XML, parses names from URL path slugs, dedups against existing
records, and inserts into people.people + people.pipelines.

Sitemap format: <loc> + <lastmod> only — NO <news:title> tags.
Names extracted from URL: /name/{slug}-obituary?id=
"""
import re, subprocess, urllib.request, json, time, sys

SITEMAP_URL = "https://www.legacy.com/obituaries/atlanta/obituary-sitemap.xml"
SOURCE = "legacy_atlanta_ajc"
PIPELINE = "oliabo_atlanta"
BATCH_SIZE = 200

def fetch_sitemap():
    req = urllib.request.Request(SITEMAP_URL, headers={
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")

def parse_entries(xml):
    entries = []
    url_pattern = re.compile(
        r'<url>\s*<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>\s*</url>',
        re.DOTALL)
    for match in url_pattern.finditer(xml):
        url = match.group(1)
        lastmod = match.group(2)
        name_match = re.search(r'/name/([^/]+)-obituary', url)
        if not name_match:
            continue
        slug = name_match.group(1)
        parts = slug.split('-')
        name_parts = []
        for part in parts:
            pl = part.lower()
            low_suffixes = {'jr','sr','ii','iii','iv','v','van','de','la','del','di'}
            titles = {'father','sister','brother','dr','rev'}
            if pl in low_suffixes:
                name_parts.append(pl)
            elif pl in titles:
                name_parts.append(part.capitalize())
            else:
                name_parts.append(part.capitalize() if len(part) > 1 else part.upper())
        full_name = ' '.join(name_parts)
        city_match = re.search(r'/obituaries/([^/]+)/name/', url)
        city = city_match.group(1).title() if city_match else "Atlanta"
        entries.append({
            "url": url, "full_name": full_name,
            "city": city, "state": "GA", "lastmod": lastmod,
        })
    return entries

def pg(sql, db="people_unified"):
    cmd = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
           "-d", db, "-t", "-A", "-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        print(f"  PG ERROR: {r.stderr.strip()[:200]}")
        return ""
    return r.stdout.strip()

SKIP_TITLES = {"father", "sister", "brother", "dr", "mr", "mrs", "ms",
               "rev", "pastor", "saint"}

def split_obit_name(full_name):
    """Split a URL-derived obituary name into (first, last) handling titles."""
    parts = full_name.split(' ', 1)
    first = parts[0].title()
    last = parts[1].title() if len(parts) > 1 else ""
    if first.lower() in SKIP_TITLES and last:
        given = last.split(' ', 1)
        if len(given) > 1:
            return given[0], given[1].title(), first
        return last, "", first
    return first, last, ""

def main():
    print("=== Atlanta AJC Obituary Sitemap Import ===\n")
    xml = fetch_sitemap()
    print(f"XML size: {len(xml):,} bytes")
    entries = parse_entries(xml)
    print(f"Parsed {len(entries):,} obituary entries")
    if len(entries) < 1000:
        print(f"ERROR: Only {len(entries)} entries. Aborting.")
        sys.exit(1)
    # Dedup by source_url
    existing_urls = set()
    r = pg(
        f"SELECT extra_data->>'source_url' FROM people.people "
        f"WHERE source = '{SOURCE}' AND state = 'GA' AND extra_data IS NOT NULL;")
    if r:
        for line in r.strip().split('\n'):
            line = line.strip('"').strip()
            if line:
                existing_urls.add(line)
    print(f"Existing records from this source: {len(existing_urls)}")
    # Dedup by pipeline name
    existing_names = set()
    r = pg(
        f"SELECT LOWER(p.first_name || ' ' || p.last_name) FROM people.people p "
        f"JOIN people.pipelines pl ON pl.person_id = p.id "
        f"WHERE pl.pipeline = '{PIPELINE}' AND p.state = 'GA';")
    if r:
        existing_names = set(r.strip().split('\n'))
    print(f"Existing pipeline people (GA): {len(existing_names):,}")
    # Filter
    new_entries = [
        e for e in entries
        if e["url"] not in existing_urls
        and e["full_name"].lower() not in existing_names
    ]
    print(f"New entries to insert: {len(new_entries):,}")
    if not new_entries:
        print("No new entries.")
        return
    # Insert in batches
    inserted = 0
    skipped = 0
    for i in range(0, len(new_entries), BATCH_SIZE):
        batch = new_entries[i:i+BATCH_SIZE]
        values = []
        for e in batch:
            first, last, title = split_obit_name(e["full_name"])
            if first.lower() in SKIP_TITLES and not last:
                skipped += 1
                continue
            safe_fn = first.replace("'", "''")
            safe_ln = last.replace("'", "''")
            safe_city = e["city"].replace("'", "''")
            extra = {"source_url": e["url"], "lastmod": e["lastmod"],
                     "newspaper": "AJC Atlanta"}
            if title:
                extra["title"] = title
            safe_extra = json.dumps(extra).replace("'", "''")
            values.append(
                f"('{safe_fn}','{safe_ln}','{safe_city}','GA',"
                f"'{SOURCE}',50,ARRAY['geo:atlanta_50mi'],'{safe_extra}')")
        if not values:
            continue
        sql = (
            "INSERT INTO people.people "
            "(first_name, last_name, city, state, source, lead_score, tags, extra_data) "
            f"VALUES {','.join(values)} ON CONFLICT DO NOTHING;")
        result = pg(sql)
        if "ERROR" in result:
            print(f"  BATCH {i//BATCH_SIZE}: ERROR — {result[:150]}")
        else:
            inserted += len(values)
        if (i // BATCH_SIZE) % 3 == 0:
            print(f"  Batch {i//BATCH_SIZE}: {len(values)} val, total: {inserted}")
        time.sleep(0.1)
    print(f"\nInserted {inserted} people, skipped {skipped}")
    # Add pipeline entries
    if inserted > 0:
        pg(
            f"INSERT INTO people.pipelines "
            f"(person_id, pipeline, status, date_entered, entry_method, city, state) "
            f"SELECT p.id, '{PIPELINE}', 'suspect', CURRENT_DATE, '{SOURCE}', "
            f"p.city, p.state FROM people.people p "
            f"WHERE p.source = '{SOURCE}' AND p.state = 'GA' "
            f"AND NOT EXISTS (SELECT 1 FROM people.pipelines pl "
            f"WHERE pl.person_id = p.id AND pl.pipeline = '{PIPELINE}');")
        print("Pipeline entries added.")
    # Final counts
    src_cnt = pg(f"SELECT COUNT(*) FROM people.people WHERE source='{SOURCE}' AND state='GA';")
    pipe_cnt = pg(f"SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl "
                  f"ON pl.person_id = p.id WHERE pl.pipeline='{PIPELINE}';")
    print(f"\nFinal: {SOURCE}={src_cnt}, {PIPELINE}={pipe_cnt}")

if __name__ == "__main__":
    main()
