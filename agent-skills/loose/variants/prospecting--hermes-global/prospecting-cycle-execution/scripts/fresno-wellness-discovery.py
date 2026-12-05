#!/usr/bin/env python3
"""
Fresno wellness.com discovery script — re-runnable cron-mode template.
Discovers wellness practitioners + MLM distributors from wellness.com
directory pages via JSON-LD LocalBusiness extraction.

Usage: python3 /tmp/fresno-wellness-discovery.py
Cron:  0 10 * * * python3 /tmp/fresno-wellness-discovery.py

Requirements: curl, psql, Python 3.11+ (stdlib only)
"""
import subprocess, re, json, time, os

CITIES = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]
CATEGORIES = [
    "dietitian-nutritionist", "massage-therapist", "acupuncturist",
    "life-coach", "chiropractor", "life-coach", "nutritionist",
    "mental-health-counselor", "physical-therapist", "occupational-therapist",
    "massage-therapy", "addiction-counselor", "marriage-family-therapist",
]

MLM_KEYWORDS = ['amway', 'herbalife', 'arbonne', 'monat', 'doterra',
                'avon', 'mary kay', 'pampered chef', 'scentsy',
                'tupperware', 'norwex', 'beachbody', 'melaleuca',
                'usana', 'plexus', 'it works', 'cleanreign', 'modere', 'advocare']

GARBAGE_FIRST = {
    'about', 'contact', 'our', 'subscribe', 'news', 'archives', 'search',
    'cart', 'login', 'dr', 'the', 'all', 'daily', 'center', 'health',
    'wellness', 'fitness', 'body', 'life', 'create', 'cancel', 'order',
    'shop', 'new', 'best', 'right', 'privacy', 'terms', 'sitemap',
    'schedule', 'join', 'learn', 'get', 'start', 'view', 'meet',
    'see', 'read', 'call', 'visit', 'follow', 'like', 'share', 'sign',
    'time', 'day', 'family', 'group', 'clinic', 'studio', 'house',
    'space', 'gallery', 'store', 'corner', 'digital', 'marketing',
    'insurance', 'services', 'solutions', 'company', 'inc', 'llc',
    'ltd', 'co', 'dba', 'special', 'training', 'trainer', 'therapy',
    'cardio', 'valley', 'community', 'food', 'care', 'products',
    'business', 'professional', 'network', 'digital'
}

def pg(sql, timeout=60):
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=timeout
    )
    if r.returncode != 0:
        return f"ERROR: {r.stderr.strip()[:300]}"
    return r.stdout.strip()

def pg_returning_id(sql, timeout=15):
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-v", "ON_ERROR_STOP=1", "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=timeout
    )
    if r.returncode != 0:
        return None, f"ERROR: {r.stderr.strip()[:300]}"
    lines = r.stdout.strip().split('\n')
    return lines[0].strip() if lines and lines[0].strip().isdigit() else None, r.stdout.strip()

def pg_file(sql_file, timeout=180):
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-v", "ON_ERROR_STOP=1", "-f", sql_file],
        capture_output=True, text=True, timeout=timeout
    )
    return r.stdout.strip() + r.stderr.strip()

def curl_url(url, timeout=15):
    r = subprocess.run(
        ["curl", "-sL", "--max-time", str(timeout),
         "-A", "Mozilla/5.0 (X11, Linux x86_64) AppleWebKit/537.36",
         "--compressed", url],
        capture_output=True, text=True, timeout=timeout+5
    )
    return r.stdout

def is_real_person_name(name_clean):
    """Strict validation: exactly two capitalized words, no business terms."""
    parts = name_clean.split()
    if len(parts) < 2 or len(parts) > 3:
        return False
    first, last = parts[0], parts[-1]
    if not first.isalpha() or not last.isalpha():
        return False
    if not first[0].isupper() or not last[0].isupper():
        return False
    if first.lower() in GARBAGE_FIRST or last.lower() in GARBAGE_FIRST:
        return False
    return True

def main():
    # Load existing names for dedup
    existing_names = set()
    result = pg("""
        SELECT LOWER(first_name || '|' || last_name || '|' || COALESCE(city,''))
        FROM people.people
        WHERE state='CA' AND LOWER(city) IN ('fresno','clovis','madera','visalia','tulare','hanford');
    """, timeout=600)
    if not result.startswith("ERROR"):
        for line in result.split('\n'):
            if line.strip():
                existing_names.add(line.strip())
    print(f"Loaded {len(existing_names)} existing names")

    # Load existing phones for dedup
    existing_phones = set()
    result = pg("""
        SELECT DISTINCT LOWER(whatsapp) FROM people.people
        WHERE whatsapp IS NOT NULL AND whatsapp != '';
    """, timeout=300)
    if not result.startswith("ERROR"):
        for line in result.split('\n'):
            if line.strip():
                existing_phones.add(line.strip())
    print(f"Loaded {len(existing_phones)} existing phones")

    new_leads = []
    for city in CITIES:
        for cat in CATEGORIES:
            url = f"https://www.wellness.com/find/{cat}/ca/{city}"
            html = curl_url(url, timeout=12)
            if not html or len(html) < 200:
                continue

            blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
            for b in blocks:
                try:
                    data = json.loads(b.strip())
                    if data.get('@type') != 'LocalBusiness':
                        continue
                    name = data.get('name', '').strip()
                    phone = data.get('telephone', '').strip()
                    addr = data.get('address', {})
                    if isinstance(addr, dict):
                        biz_city = addr.get('addressLocality', '').strip()
                    else:
                        biz_city = ''
                    if not biz_city or not name:
                        continue
                    if biz_city.lower() not in [c.lower() for c in CITIES]:
                        continue

                    name_clean = re.sub(r',\s*.*$', '', name).strip()
                    is_mlm = any(kw in name.lower() for kw in MLM_KEYWORDS)

                    if is_mlm:
                        # Extract person name from MLM listing
                        person_match = re.search(r'([A-Z][a-z]+(?:\s*&\s*[A-Z][a-z]+)*)\s*$', name)
                        if person_match:
                            person_name = person_match.group(1)
                            and_parts = re.split(r'\s*&\s*', person_name)
                            for ap in and_parts:
                                ap = ap.strip()
                                if is_real_person_name(ap):
                                    first_name = ap.split()[0].title()
                                    last_name = ap.split()[-1].title()
                                    dedup_key = f"{first_name.lower()}|{last_name.lower()}|{biz_city.lower()}"
                                    if dedup_key in existing_names:
                                        continue
                                    existing_names.add(dedup_key)
                                    mlm_found = next((kw for kw in MLM_KEYWORDS if kw in name.lower()), 'unknown')
                                    new_leads.append({
                                        'first_name': first_name, 'last_name': last_name,
                                        'phone': phone, 'city': biz_city,
                                        'occupation': f'MLM distributor ({mlm_found})',
                                        'source': f'wellness_com_mlm_{city}',
                                        'url': data.get('url', ''),
                                        'business_name': name, 'score': 70
                                    })
                        continue

                    if not is_real_person_name(name_clean):
                        continue

                    parts = name_clean.split()
                    first_name = parts[0].title()
                    last_name = parts[-1].title()
                    dedup_key = f"{first_name.lower()}|{last_name.lower()}|{biz_city.lower()}"
                    if dedup_key in existing_names:
                        continue
                    existing_names.add(dedup_key)

                    # Phone dedup
                    phone_clean = re.sub(r'[^\d]', '', phone) if phone else ''
                    if phone_clean and phone_clean in existing_phones:
                        continue
                    if phone_clean:
                        existing_phones.add(phone_clean)

                    occupation = cat.replace('-', ' ').title()
                    new_leads.append({
                        'first_name': first_name, 'last_name': last_name,
                        'phone': phone, 'city': biz_city,
                        'occupation': occupation,
                        'source': f'wellness_com_{city}',
                        'url': data.get('url', ''),
                        'business_name': name, 'score': 55
                    })
                except:
                    continue
        time.sleep(0.3)

    print(f"Found {len(new_leads)} new leads")

    # Build SQL file for batch insert (avoids argument length limits)
    sql_lines = ["BEGIN;", "CREATE UNLOGGED TABLE IF NOT EXISTS _wc_stage (",
                 "first_name text, last_name text, city text, state text,",
                 "phone text, occupation text, source text, score smallint,",
                 "url text, business_name text);"]

    for lead in new_leads:
        vals = []
        for field in ['first_name', 'last_name', 'city', 'state', 'phone',
                       'occupation', 'source', 'url', 'business_name']:
            v = lead.get(field, '').replace("'", "''")
            vals.append(f"'{v}'")
        vals.append(str(lead['score']))
        sql_lines.append(f"INSERT INTO _wc_stage VALUES ({', '.join(vals[:8] + [vals[8] if len(vals) > 8 else 'null'])});")

    sql_lines.append("""
INSERT INTO people.people
    (first_name, last_name, primary_email, whatsapp, lead_score, occupation,
     city, state, country, source, sources, extra_data, created_date, status)
SELECT
    s.first_name, s.last_name, '', s.phone, s.score, s.occupation,
    s.city, 'CA', 'US', s.source, ARRAY[s.source]::text[],
    jsonb_build_object('source_url', s.url, 'business_name', s.business_name,
                       'discovery_method', 'wellness_com_jsonld',
                       'pipeline', 'oliabo_atlanta'), NOW(), 'suspect'
FROM _wc_stage s
WHERE NOT EXISTS (
    SELECT 1 FROM people.people p
    WHERE LOWER(p.first_name) = LOWER(s.first_name)
      AND LOWER(p.last_name) = LOWER(s.last_name)
      AND LOWER(COALESCE(p.city,'')) = LOWER(s.city)
      AND p.state = 'CA'
)
RETURNING id, extra_data->>'source_url' as url;
""")
    sql_lines.append("""
INSERT INTO people.pipelines
    (person_id, pipeline, status, city, state, country,
     entry_method, lead_score, notes, date_entered, created_at)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.city, 'CA', 'US',
       'web_discovery_wellness_com', p.lead_score,
       'Source: ' || p.extra_data->>'source_url',
       CURRENT_DATE, NOW()
FROM people.people p
WHERE p.created_date >= CURRENT_DATE
  AND p.source LIKE 'wellness_com_%'
  AND NOT EXISTS (
      SELECT 1 FROM people.pipelines pl
      WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta'
  )
ON CONFLICT DO NOTHING;
""")
    sql_lines.append("DROP TABLE _wc_stage;")
    sql_lines.append("COMMIT;")

    with open('/tmp/fresno_wellness_batch.sql', 'w') as f:
        f.write('\n'.join(sql_lines))

    result = pg_file('/tmp/fresno_wellness_batch.sql', timeout=300)
    print(f"Insert result: {result[-200:]}")

    # Report
    total = pg("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';", timeout=60)
    print(f"\nTotal oliabo_atlanta pipeline: {total}")
    print(f"New wellness.com leads inserted: {len(new_leads)}")

if __name__ == "__main__":
    main()
