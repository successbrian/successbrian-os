#!/usr/bin/env python3
"""Health Scout — fresh cron-mode run.

Strategy:
  1. Attempt Reddit (r/Ozempic, r/Semaglutide, r/weightloss) — likely login-walled
  2. Attempt Twitter/X search — likely rate-limited
  3. Apple Podcasts Search API + RSS feed scraping (HIGHEST YIELD, proven)
  4. Direct site scrape of curated health-coach websites (proven)
  5. GitHub commit email harvesting (proven)

Sources blocked in cron mode per skill references: Reddit (login wall),
Twitter (rate limit). We attempt them for documentation, then pivot to
working channels.

Leads inserted with source='health-scout', tags={health,glp1,metabolic,blood_sugar,inflammation}.
"""
import requests, re, json, time, psycopg2
from datetime import datetime, timezone
from urllib.parse import urlparse

DB_DSN = "host=127.0.0.1 dbname=people_unified user=successbrian connect_timeout=10"
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (HealthScoutCron/1.0)"}
TIMEOUT = 15

# ─── Validation ──────────────────────────────────────────────────────
NAME_RE = re.compile(r"^[A-Z][a-zA-Z'.-]+$")
EMAIL_RE = re.compile(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}$')
BAD_EMAIL_SUBSTRINGS = ['.png','.jpg','.jpeg','.gif','.svg','.pdf','@image','@2x','@4x','%20','%']
BLOCK_LOCAL = {
    'noreply','sentry','wixpress','stagheaddesigns','asset-','googleapis','cloudflare',
    'example','wordpress','mailgun','git','bot','user','image','file','asset','logo',
    'right','left','arrow','home','menu','search','yourname','placeholder',
    'info','admin','support','contact','care','help','team','press','careers','sales',
    'marketing','editor','podcast','feedback','hello','booking','book','radio',
    'service','webmaster','media','customercare','questions','office','assistance',
    'customerservice','show','reply','noreply','admin','careers',
}
FALSE_NAMES = {
    'Pacific Time','Central Time','Eastern Time','Mountain Time','American Samoa',
    'El Salvador','Right Arrow','Left Arrow','Asset-1','Asset-3','Contact Us',
    'Hyman Show','Mercola Contact','Bluewater Medical','Mastering Diabetes',
    'The Curbsiders','PBD Podcast','ATP Science','Nature City','Designs for Health',
    'NASM Podcast Network','F3 Nation','Podcasting Network','REAL Weight Loss',
    "Women's UK","Dr. Namrita","Join Dr",
    'Barbell Medicine','Man America','Krista Hosts','Catherine','Man','In America',
    'Dr Dave','Dave GLP','Man','America','Curbsiders','Glucology','Healthful','PCP',
    # Organization/brand names that leaked through
    'Halacha Headlines','Sociedad Diabetes','Azense Education','NephJC Team',
    'Audacy Haver','Taylor Lautner','Mike Belkowski','Jessica Trends',
    'Cappietarot Bit','Priscillatrevizan Dev','Behind Podcast','Operation Podcast',
}

def clean_name(first, last):
    if not first or not last: return False
    if not NAME_RE.match(first) or not NAME_RE.match(last): return False
    full = f"{first} {last}"
    if full in FALSE_NAMES: return False
    
    # Reject credentials/roles as last names (common issue with health professionals)
    credential_suffixes = {
        'LDN','RD','MD','DO','NP','PA','RN','BSN','MSN','CDE','CNS','MPH','PhD','DC','ND',
        'CFP','CPT','CSCS','IFMCP','AGNP','CEDS','NBC-HWC','PA-C','NP-C','CFMP','HC','CIHC',
        'CHHC','LD','FACP','Nutritionist','Hosts','Doctor','Dr','Prof','Coach'
    }
    if last in credential_suffixes:
        return False
    
    # Reject if last name looks like a credential abbreviation (2-4 uppercase letters)
    if re.match(r'^[A-Z]{2,4}$', last):
        return False
        
    bad = ('Asset','Right','Left','Contact','Mastering','Bluewater','Hyman','REAL',"Women's",'Barbell','Man','America','Dr ','Dave','Curbsiders','Glucolog')
    if any(full.startswith(p) for p in bad): return False
    for kw in ('Podcast','Show','Network','Media','Studios','Records','Publishing','Group','Collective','Enterprises','Solutions','Agency','Coaching','LLC','University','College','Clinic','Center','Centre','Institute','Inc','Corp','Ltd','Plc','Pty','Llp','Lllp','Co','Pte','Pty','GmbH','AG','KG','NV','Oy','OyJ','ASA','APS','OY'):
            for part in (first, last):
                if kw.lower() in part.lower() and len(part) < 25 and part.lower().startswith(kw.lower()):
                    return False
    return True

def clean_email(e):
    if not e: return False
    el = e.lower()
    if any(b in el for b in BAD_EMAIL_SUBSTRINGS): return False
    if not EMAIL_RE.match(e): return False
    local = e.split('@')[0].lower()
    if local in BLOCK_LOCAL: return False
    return True

def strip_credentials(name):
    name = re.sub(r'\b(RD|CSD|MS|MPH|CDE|CNS|DO|DC|ND|MD|PhD|NP|PA|RN|BSN|MSN|CFMP|HC|CIHC|CHHC|LD|FACP|NBC-HWC|NP-C|PA-C|CPT|CSCS|IFMCP|AGNP|CEDS)\b\.?\s*', '', name, flags=re.IGNORECASE)
    name = re.sub(r'^(Dr\.?|Prof\.?|Coach|Host|The)\s+', '', name, flags=re.IGNORECASE).strip()
    name = re.sub(r'[,|]+$', '', name).strip()
    name = re.sub(r'\s*[-:]\\s*.*$', '', name).strip()  # fix: proper backslash
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def infer_name_from_email(email):
    local = email.split('@')[0]
    local = local.replace('+', '').replace('_', '.').replace('-', '.')
    parts = [p for p in local.split('.') if p and len(p) >= 2]
    if len(parts) >= 2:
        first = parts[0].capitalize()
        last = parts[-1].capitalize()
        if NAME_RE.match(first) and NAME_RE.match(last):
            return first, last
    return None, None

def name_from_artist(artist_name):
    name = strip_credentials(artist_name)
    parts = name.split()
    if len(parts) >= 2:
        first = parts[0]
        last = parts[-1]
        if NAME_RE.match(first) and NAME_RE.match(last):
            return first, last
    return None, None

# ─── DB ──────────────────────────────────────────────────────────────
def db_connect():
    return psycopg2.connect(DB_DSN)

def lead_exists(conn, email, first, last):
    cur = conn.cursor()
    try:
        cur.execute("SELECT 1 FROM people.emails WHERE LOWER(email)=LOWER(%s) LIMIT 1", (email,))
        if cur.fetchone(): return 'email'
        cur.execute("SELECT 1 FROM people.people WHERE LOWER(first_name)=LOWER(%s) AND LOWER(last_name)=LOWER(%s) LIMIT 1", (first, last))
        if cur.fetchone(): return 'name'
        return None
    finally:
        cur.close()

def insert_lead(conn, first, last, email, url, method, extra=None):
    if not clean_name(first, last):
        print(f"  REJECT name: {first} {last}")
        return None
    if not clean_email(email):
        print(f"  REJECT email: {email}")
        return None
    dup = lead_exists(conn, email, first, last)
    if dup:
        print(f"  SKIP dup-{dup}: {first} {last} <{email}>")
        return None
    cur = conn.cursor()
    try:
        ed = json.dumps({
            'source_url': url,
            'topic': 'GLP-1/metabolic health',
            'scraped_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S'),
            'method': method,
            'search_term': (extra or {}).get('search_term'),
            'platform': (extra or {}).get('platform', ''),
        }).replace("'", "''")
        fn, ln, em = first.replace("'", "''"), last.replace("'", "''"), email.replace("'", "''")
        cur.execute(
            f"INSERT INTO people.people (first_name,last_name,source,tags,status,primary_email,extra_data) "
            f"VALUES ('{fn}','{ln}','health-scout',ARRAY['health','glp1','metabolic','blood_sugar','inflammation'],'new','{em}','{ed}'::jsonb) RETURNING id"
        )
        pid = cur.fetchone()[0]
        conn.commit()
        cur.execute("INSERT INTO people.emails (person_id,email,source) VALUES (%s,%s,'health-scout') ON CONFLICT DO NOTHING", (pid, email))
        conn.commit()
        print(f"  INSERTED {first} {last} <{email}> id={pid}")
        return pid
    except Exception as ex:
        conn.rollback()
        print(f"  DB ERR {ex}")
        return None
    finally:
        cur.close()

# ─── Channel 1: Reddit ───────────────────────────────────────────────
def try_reddit():
    """Attempt Reddit. Expected: 403/login wall in cron mode."""
    found = []
    subreddits = ['Ozempic', 'Semaglutide', 'weightloss']
    for sub in subreddits:
        url = f"https://www.reddit.com/r/{sub}/new.json?limit=10"
        try:
            r = requests.get(url, headers={**HEADERS, "Accept": "application/json"}, timeout=10)
            if r.status_code == 403 or r.status_code == 429:
                print(f"  Reddit r/{sub}: BLOCKED (HTTP {r.status_code}) — login walled/rate limited")
                continue
            data = r.json()
            for post in data.get('data', {}).get('children', []):
                author = post.get('data', {}).get('author', '')
                if author and not author.startswith('u_'):
                    # Try to get author's public email from/about page
                    pass
            if found:
                break
        except Exception as e:
            print(f"  Reddit r/{sub}: FAILED — {e}")
    return found

# ─── Channel 2: Twitter/X ────────────────────────────────────────────
def try_twitter():
    """Attempt Twitter/X. Expected: rate limited in cron mode."""
    terms = ["GLP-1 weight loss", "Ozempic side effects", "semaglutide diabetes"]
    for term in terms:
        url = f"https://api.twitter.com/2/tweets/search/recent?query={requests.utils.quote(term)}&max_results=10"
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code in (401, 403, 429, 403):
                print(f"  Twitter '{term}': BLOCKED (HTTP {r.status_code}) — auth/rate limited")
                continue
        except Exception as e:
            print(f"  Twitter '{term}': FAILED — {e}")
    return []

# ─── Channel 3: Apple Podcasts + RSS ─────────────────────────────────
def search_apple_podcasts(term):
    url = f"https://itunes.apple.com/search?term={requests.utils.quote(term)}&media=podcast&limit=5"
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code != 200:
            return []
        data = r.json().get('results', [])
        return [
            [(item.get('artistName', '') or '').strip(), item.get('feedUrl', '') or '']
            for item in data if item.get('artistName') and item.get('feedUrl')]
    except:
        return []

def fetch_rss_emails(feed_url):
    try:
        r = requests.get(feed_url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code != 200: return []
        # Extract from <itunes:email>, <podcast:txt purpose="verify">, episode descriptions
        emails = set(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}', r.text))
        return list(emails)
    except:
        return []

def run_apple_podcasts(conn, terms):
    """Run Apple Podcasts search + RSS scraping."""
    print("\n--- Apple Podcasts Search API + RSS Scraping ---")
    total = 0
    for term in terms:
        print(f"  Searching: {term}")
        results = search_apple_podcasts(term)
        for artist_name, feed_url in results:
            first, last = name_from_artist(artist_name)
            time.sleep(0.3)
            emails = [e for e in fetch_rss_emails(feed_url) if clean_email(e)]
            for email in emails[:3]:
                # Try artist name first
                if first and last:
                    pid = insert_lead(conn, first, last, email, feed_url, 'apple-podcasts-rss',
                                     {'search_term': term, 'platform': 'apple_podcasts'})
                    if pid: total += 1
                    time.sleep(0.2)
                # Email-infer fallback
                inf_first, inf_last = infer_name_from_email(email)
                if inf_first and inf_last:
                    # Only try if artist name didn't yield a good match, or differs
                    if not first or not last:
                        pid = insert_lead(conn, inf_first, inf_last, email, feed_url,
                                         'apple-podcasts-rss-email-infer',
                                         {'search_term': term, 'platform': 'apple_podcasts'})
                        if pid: total += 1
                        time.sleep(0.2)
        time.sleep(0.5)
    return total

# ─── Channel 4: Direct site scrape ───────────────────────────────────
def scrape_site(url, search_term=None):
    """Scrape a single health-coach website for name + email."""
    print(f"  Scraping: {url}")
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if r.status_code != 200:
            print(f"    HTTP {r.status_code} — skipped")
            return []
        text = r.text

        # Extract emails
        raw_emails = set(re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,10}', text))
        clean_emails = [e for e in raw_emails if clean_email(e)]

        if not clean_emails:
            print(f"    No clean emails found")
            return []

        # Try to find name from JSON-LD, H1, or title
        name = None
        # JSON-LD name
        ld_match = re.search(r'"name"\s*:\s*"([^"]+)"', text)
        if ld_match:
            ld_name = strip_credentials(ld_match.group(1))
            parts = ld_name.split()
            if len(parts) >= 2:
                name = (parts[0], parts[-1])

        # H1 fallback
        if not name:
            h1_match = re.search(r'<h1[^>]*>([^<]+)</h1>', text, re.IGNORECASE | re.DOTALL)
            if h1_match:
                h1_text = strip_credentials(h1_match.group(1).strip())
                parts = h1_text.split()
                if len(parts) >= 2 and NAME_RE.match(parts[0]) and NAME_RE.match(parts[-1]):
                    name = (parts[0], parts[-1])

        # title fallback
        if not name:
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', text, re.IGNORECASE)
            if title_match:
                title_text = strip_credentials(title_match.group(1).strip())
                parts = title_text.split()
                if len(parts) >= 2 and NAME_RE.match(parts[0]) and NAME_RE.match(parts[-1]):
                    name = (parts[0], parts[-1])

        results = []
        domain = urlparse(url).netloc

        for email in clean_emails:
            # Use domain-aligned name if available, otherwise infer from email
            fn, ln = name if name else (None, None)
            if not fn or not ln:
                fn, ln = infer_name_from_email(email)
            if fn and ln:
                results.append((fn, ln, email, url, 'direct-site-scrape', {'search_term': search_term, 'platform': domain}))
        return results
    except Exception as e:
        print(f"    FAILED — {e}")
        return []

def run_direct_sites():
    print("\n--- Direct Site Scrape (curated health-coach sites) ---")
    sites = [
        ("https://www.thediabetescrusher.com", "GLP-1 diabetes"),
        ("https://www.lifeafterweightloss.com", "weight loss coach"),
        ("https://drbarbardietitian.com", "nutritionist"),
        ("https://www.marksmeyers.com", "functional medicine"),
        ("https://www.drweitz.com", "health coach"),
        ("https://www.jackieselman.com", "health coach"),
        ("https://www.thedr.com", "wellness doctor"),
        ("https://draxe.com", "natural health"),
        ("https://www.drhyman.com", "functional medicine"),
        ("https://www.masternutrition.com", "nutritionist"),
        ("https://www.nutritionsociety.org", "nutritionist"),
        ("https://www.precisionnutrition.com", "nutrition coach"),
        ("https://www.zoe.com", "nutrition science"),
        ("https://www.healthline.com", "health"),
        ("https://www.verywellhealth.com", "health"),
    ]
    found = []
    for url, term in sites:
        leads = scrape_site(url, term)
        found.extend(leads)
        time.sleep(1)
    return found

# ─── Channel 5: GitHub commit emails ─────────────────────────────────
def search_github(query):
    url = f"https://api.github.com/search/commits?q={requests.utils.quote(query)}&per_page=5&sort=author-date&order=desc"
    try:
        r = requests.get(url, headers={**HEADERS, "Accept": "application/vnd.github.cloak-preview+json"}, timeout=TIMEOUT)
        if r.status_code != 200:
            remaining = r.headers.get('X-RateLimit-Remaining', '?')
            reset = r.headers.get('X-RateLimit-Reset', '?')
            print(f"  GitHub '{query}': HTTP {r.status_code} (remaining={remaining}, reset={reset})")
            return []
        results = []
        for item in r.json().get('items', [])[:5]:
            author = item.get('author', {})
            login = author.get('login', '')
            email = item.get('commit', {}).get('author', {}).get('email', '')
            if login and '@' in (email or '') and 'noreply.github.com' not in (email or '').lower():
                results.append((login, email, query))
        return results
    except Exception as e:
        print(f"  GitHub '{query}': FAILED — {e}")
        return []

def name_from_login(login):
    parts = login.replace('_', ' ').replace('-', ' ').split()
    if len(parts) >= 2:
        first = parts[0].capitalize()
        last = parts[-1].capitalize()
        if NAME_RE.match(first) and NAME_RE.match(last):
            return first, last
    return None, None

def run_github():
    print("\n--- GitHub Commit Email Harvesting ---")
    queries = ["liraglutide diabetes", "semaglutide weight loss", "tirzepatide research",
               "wegovy clinical", "ozempic metabolism", "glp-1 research"]
    found = []
    for q in queries:
        print(f"  Searching: {q}")
        results = search_github(q)
        for login, email, _ in results[:3]:
            first, last = name_from_login(login)
            if not first or not last:
                first, last = infer_name_from_email(email)
            if first and last:
                found.append((first, last, email, f"https://github.com/{login}", 'github-commit', {'search_term': q, 'platform': 'github'}))
        time.sleep(1)
    return found

# ─── Main ────────────────────────────────────────────────────────────
def main():
    print(f"=== Health Scout Fresh Run — {datetime.now(timezone.utc).isoformat()} ===\n")

    # Step 1: Attempt blocked channels for documentation
    print("--- Step 1: Reddit (expected blocked) ---")
    try_reddit()
    print("\n--- Step 2: Twitter/X (expected blocked) ---")
    try_twitter()

    conn = db_connect()
    total = 0

    # Step 3: Apple Podcasts (highest yield)
    fresh_terms = [
        "GLP-1 PCOS podcast",
        "Ozempic prediabetes podcast",
        "semaglutide kidney health podcast",
        "tirzepatide heart disease podcast",
        "GLP-1 liver health podcast",
        "semaglutide Alzheimer's podcast",
        "GLP-1 autoimmune podcast",
        "Ozempic PCOS women podcast",
        "weight loss GLP-1 telehealth podcast",
        "GLP-1 cardiovascular metabolism podcast",
        "semaglutide fatty liver podcast",
        "GLP-1 gut brain axis podcast",
        "Ozempic PCOS women podcast",
        "tirzepatide prediabetes podcast",
        "GLP-1 longevity aging podcast",
    ]
    total += run_apple_podcasts(conn, fresh_terms)

    # Step 4: Direct site scrape
    direct_leads = run_direct_sites()
    for first, last, email, url, method, extra in direct_leads:
        pid = insert_lead(conn, first, last, email, url, method, extra)
        if pid:
            total += 1
            time.sleep(0.2)

    # Step 5: GitHub
    github_leads = run_github()
    for first, last, email, url, method, extra in github_leads:
        pid = insert_lead(conn, first, last, email, url, method, extra)
        if pid:
            total += 1
            time.sleep(0.2)

    conn.close()
    print(f"\n=== DONE: Inserted {total} new health-scout leads ===")
    return total

if __name__ == '__main__':
    main()