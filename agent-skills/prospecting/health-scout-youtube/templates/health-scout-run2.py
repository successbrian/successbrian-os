#!/usr/bin/env python3
"""Health scout - Apple Podcasts + GitHub search (Aug 29 2026, verified working).

Copy to templates/ and run directly. Uses clean EMAIL_RE definition that avoids
the double-escape bug in health-scout-fresh-run.py.

Usage:
    python3 health-scout-run2.py

Leads inserted with source='health-scout', tags={health,glp1,metabolic,blood_sugar,inflammation}.
"""
import requests, re, json, time, psycopg2
from datetime import datetime, timezone

DB_DSN = "host=/var/run/postgresql dbname=people_unified user=successbrian connect_timeout=10"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (HealthScout/1.0)"}
TIMEOUT = 15

# Validation — USE THIS DEFINITION (avoids double-escape bug in health-scout-fresh-run.py)
NAME_RE = re.compile(r"^[A-Z][a-zA-Z'.-]+$")
EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}$')
BAD_EMAILS = {'.png','.jpg','.jpeg','.gif','.svg','.pdf','@image','@2x','@4x','%20','%'}
BLOCK_LOCAL = {'noreply','sentry','wixpress','stagheaddesigns','asset-','googleapis','cloudflare',
               'example','wordpress','mailgun','git','bot','user','image','file','asset','logo',
               'right','left','arrow','home','menu','search','yourname','placeholder',
               'info','admin','support','contact','care','help','team','press','careers','sales',
               'marketing','editor','podcast','feedback','hello','booking','book','radio',
               'service','webmaster','media','customercare','questions','office','assistance',
               'customerservice','show','reply'}
FALSE_NAMES = {'Pacific Time','Central Time','Eastern Time','Mountain Time','American Samoa',
               'El Salvador','Right Arrow','Left Arrow','Asset-1','Asset-3','Contact Us',
               'Hyman Show','Mercola Contact','Bluewater Medical','Mastering Diabetes',
               'The Curbsiders','PBD Podcast','ATP Science','Nature City','Designs for Health',
               'NASM Podcast Network','F3 Nation','Podcasting Network','REAL Weight Loss',
               "Women's UK","Dr. Namrita","Join Dr"}

def clean_name(first, last):
    if not first or not last: return False
    if not NAME_RE.match(first) or not NAME_RE.match(last): return False
    full = f"{first} {last}"
    if full in FALSE_NAMES: return False
    bad = ('Asset','Right','Left','Contact','Mastering','Bluewater','Hyman','REAL',"Women's")
    if any(full.startswith(p) for p in bad): return False
    for kw in ('Podcast','Show','Network','Media','Studios','Records','Publishing','Group',
               'Collective','Enterprises','Solutions','Agency','Coaching','LLC','University',
               'College','Clinic','Center','Centre','Institute','Health','Wellness'):
        for part in (first, last):
            if kw.lower() in part.lower() and len(part) < 25 and part.lower().startswith(kw.lower()):
                return False
    return True

def clean_email(e):
    if not e: return False
    el = e.lower()
    if any(b in el for b in BAD_EMAILS): return False
    if not EMAIL_RE.match(e): return False
    local = e.split('@')[0].lower()
    if local in BLOCK_LOCAL: return False
    return True

def db_connect():
    return psycopg2.connect(DB_DSN)

def lead_exists(conn, email, first, last):
    cur = conn.cursor()
    try:
        cur.execute("SELECT 1 FROM people.emails WHERE LOWER(email)=LOWER(%s) LIMIT 1", (email,))
        if cur.fetchone(): return 'email'
        cur.execute("SELECT 1 FROM people.people WHERE LOWER(first_name)=LOWER(%s) AND LOWER(last_name)=LOWER(%s) AND status!='invalid_bad_scrape' LIMIT 1", (first, last))
        if cur.fetchone(): return 'name'
        return None
    finally:
        cur.close()

def insert_lead(conn, first, last, email, url, method, extra=None):
    if not clean_name(first, last):
        print(f"  REJECT name: {first} {last}"); return None
    if not clean_email(email):
        print(f"  REJECT email: {email}"); return None
    dup = lead_exists(conn, email, first, last)
    if dup:
        print(f"  SKIP dup-{dup}: {first} {last} <{email}>"); return None
    cur = conn.cursor()
    try:
        ed = json.dumps({
            'source_url': url,
            'topic': 'GLP-1/metabolic health',
            'scraped_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S'),
            'method': method,
            'search_term': (extra or {}).get('search_term')
        }).replace("'", "''")
        fn, ln, em = first.replace("'","''"), last.replace("'","''"), email.replace("'","''")
        cur.execute(f"INSERT INTO people.people (first_name,last_name,source,tags,status,primary_email,extra_data) VALUES ('{fn}','{ln}','health-scout',ARRAY['health','glp1','metabolic','blood_sugar','inflammation'],'new','{em}','{ed}'::jsonb) RETURNING id")
        pid = cur.fetchone()[0]
        conn.commit()
        cur.execute("INSERT INTO people.emails (person_id,email,source) VALUES (%s,%s,'health-scout') ON CONFLICT DO NOTHING", (pid, email))
        conn.commit()
        print(f"  INSERTED {first} {last} <{email}> id={pid}")
        return pid
    except Exception as ex:
        conn.rollback(); print(f"  DB ERR {ex}"); return None
    finally:
        cur.close()

def strip_credentials(name):
    """Remove credentials like MS, RD, DO, MPH from names."""
    name = re.sub(r'\b(RD|CSD|MS|MPH|RD|CDE|CNS|DO|DC|ND|MD|PhD|NP|PA|RN|BSN|MSN|CFMP|HC|CIHC|CHHC|LD|FACP|NBC-HWC|NP-C|PA-C|CPT|CSCS|IFMCP|AGNP|CEDS|CSCS)\b\.?\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^(Dr\.?|Prof\.?|Coach|Host|The)\s+', '', name, flags=re.IGNORECASE).strip()
    name = re.sub(r'[,|]+$', '', name).strip()
    name = re.sub(r'\s*[-:]\s*.*$', '', name).strip()
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def infer_name_from_email(email):
    """Infer first/last from email local part — use when artistName parsing fails."""
    local = email.split('@')[0]
    local = local.replace('+', '').replace('_', '.').replace('-', '.')
    parts = [p for p in local.split('.') if p and len(p) >= 2]
    if len(parts) >= 2:
        first = parts[0].capitalize()
        last_word = parts[-1].capitalize()
        if NAME_RE.match(first) and NAME_RE.match(last_word):
            return first, last_word
    return None, None

def name_from_login(login):
    parts = login.replace('_',' ').replace('-',' ').split()
    if len(parts) >= 2:
        first = parts[0].capitalize()
        last = parts[-1].capitalize()
        if NAME_RE.match(first) and NAME_RE.match(last):
            return first, last
    return None, None

def name_from_artist(artist_name):
    """Parse artist name into first/last, stripping credentials."""
    name = strip_credentials(artist_name)
    parts = name.split()
    if len(parts) >= 2:
        first = parts[0]
        last = parts[-1]
        if NAME_RE.match(first) and NAME_RE.match(last):
            return first, last
    return None, None

def search_apple_podcasts(term):
    url = f"https://itunes.apple.com/search?term={requests.utils.quote(term)}&media=podcast&limit=5"
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code != 200:
            return []
        data = r.json().get('results', [])
        return [
            [(item.get('artistName', '') or '').strip(), item.get('feedUrl', '') or '']
            for item in data if item.get('artistName') and item.get('feedUrl')
        ]
    except:
        return []

def fetch_rss_emails(feed_url):
    """Extract all clean emails from an RSS feed."""
    try:
        r = requests.get(feed_url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code != 200: return []
        return list(set(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}', r.text)))
    except: return []

def search_github(query):
    url = f"https://api.github.com/search/commits?q={requests.utils.quote(query)}+in:message+health&per_page=5&sort=author-date&order=desc"
    try:
        r = requests.get(url, headers={**HEADERS,"Accept":"application/vnd.github.cloak-preview+json"}, timeout=TIMEOUT)
        if r.status_code != 200: return []
        results = []
        for item in r.json().get('items', [])[:3]:
            author = item.get('author', {})
            login = author.get('login','')
            email = item.get('commit',{}).get('author',{}).get('email','')
            if login and '@' in (email or '') and 'noreply.github.com' not in (email or '').lower():
                results.append((login, email, query))
        return results
    except: return []

def main():
    print(f"=== Health Scout Run — {datetime.now(timezone.utc).isoformat()} ===\n")
    conn = db_connect()
    total = 0

    # Apple Podcasts — 10 fresh terms (different from Aug 28 run)
    terms = [
        "GLP-1 mental health podcast",
        "Ozempic anxiety depression podcast",
        "GLP-1 gut microbiome podcast",
        "semaglutide gut health podcast",
        "GLP-1 Black women weight loss podcast",
        "GLP-1 seniors elderly podcast",
        "tirzepatide side effects podcast",
        "GLP-1 insurance coverage podcast",
        "semaglutide anti-aging podcast",
        "clinical nutritionist GLP-1 podcast",
    ]
    for term in terms:
        print(f"Searching Apple Podcasts: {term}")
        results = search_apple_podcasts(term)
        for artist_name, feed_url in results:
            first, last = name_from_artist(artist_name)
            print(f"  Artist: {artist_name!r} -> name=({first}, {last})")
            time.sleep(0.3)
            emails = [e for e in fetch_rss_emails(feed_url) if clean_email(e)]
            for email in emails[:3]:
                # Try artist name first
                if first and last:
                    pid = insert_lead(conn, first, last, email, feed_url, 'apple-podcasts-rss',
                                      {'search_term': term})
                    if pid: total += 1
                    time.sleep(0.2)
                # Also try email-infer when artist parsing fails
                inf_first, inf_last = infer_name_from_email(email)
                if inf_first and inf_last and (not first or not last or
                       (inf_first.lower() != first.lower() or inf_last.lower() != last.lower())):
                    pid = insert_lead(conn, inf_first, inf_last, email, feed_url,
                                      'apple-podcasts-rss-email-infer', {'search_term': term})
                    if pid: total += 1
                    time.sleep(0.2)
        time.sleep(0.5)

    # GitHub — 6 queries
    queries = ["liraglutide", "dulaglutide", "wegovy", "zepbound",
               "tirzepatide diabetes", "semaglutide anti-aging"]
    for q in queries:
        print(f"Searching GitHub: {q}")
        results = search_github(q)
        for login, email, _ in results[:2]:
            first, last = name_from_login(login)
            if not first or not last:
                first, last = infer_name_from_email(email)
            if not first or not last: continue
            pid = insert_lead(conn, first, last, email, f"https://github.com/{login}",
                              'github-commit', {'search_term': q})
            if pid: total += 1
            time.sleep(0.3)
        time.sleep(1)

    conn.close()
    print(f"\n=== DONE: Inserted {total} leads ===")
    return total

if __name__ == '__main__':
    main()
