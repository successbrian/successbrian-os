#!/usr/bin/env python3
"""HN Show HN → GitHub health leads: cron-safe batch script.
Uses SIMPLE psql INSERT pattern (NOT DO-blocks — they silently fail in cron).

Usage: Write to /tmp/ via write_file, then terminal('python3 /tmp/hn_health_scout_batch.py')
"""
import urllib.request
import json
import re
import subprocess
import os
import time

DB = {'host': '127.0.0.1', 'user': 'successbrian', 'dbname': 'people_unified'}
pg_password = os.environ.get("PGPASSWORD")
pgpass_path = os.path.expanduser('/home/successbrian/.pgpass')
if os.path.exists(pgpass_path):
    with open(pgpass_path) as f:
        pg_password = f.read().strip()

def psql(sql, timeout=15):
    env = os.environ.copy()
    if pg_password: env['PGPASSWORD'] = pg_password
    r = subprocess.run(
        ['psql', '-h', DB['host'], '-U', DB['user'], '-d', DB['dbname'], '-t', '-A', '-c', sql],
        capture_output=True, text=True, timeout=timeout, env=env,
    )
    return r.stdout.strip(), r.stderr.strip(), r.returncode

def is_clean_email(e):
    if not e: return False
    el = e.lower()
    bad = ['noreply', '.local', 'sentry', 'wixpress', 'stagheaddesigns',
           'asset-', '.png', '.jpg', '.gif', '.svg', '@image', '@2x', '@4x',
           'users.noreply', 'cloudflare', 'googleapis', 'wordpress',
           'mailgun', 'git', 'bot', 'user', 'image', 'file', 'asset', 'logo',
           'right', 'left', 'arrow', 'home', 'menu', 'search']
    if any(b in el for b in bad): return False
    local = el.split('@')[0].lower()
    blocklist = {'sentry','wixpress','googleapis','cloudflare','example','wordpress',
                 'mailgun','git','bot','user','image','file','asset','logo',
                 'right','left','arrow','home','menu','search'}
    if local in blocklist: return False
    if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|org|io|net|co|ai|health|me|us|uk|ca|edu|gov|biz|info)', e):
        return False
    return True

def clean_name(first, last):
    if not first or not last: return None, None
    first = first.strip(); last = last.strip()
    for c in ['MD','DO','PhD','MS','RD','RN','NP','PA','RDN','NBC-HWC','BSN','MSN','MBA']:
        last = last.replace(c,'').strip(); first = first.replace(c,'').strip()
    stop = {'inflammation','warrior','patient','user','contact','filename',
            'podcast','show','network','media','health','iisc','institute',
            'foundation','center','clinic','doula','coach','nutritionist',
            'dietitian','practitioner','therapist','consultant','specialist',
            'wellness','fitness','pcos','substack','abc','svg','png'}
    if first.lower() in stop or last.lower() in stop: return None, None
    if first.lower() in {'yourname','username','name'}: return None, None
    if not re.match(r"^[A-Z][a-zA-Z'-]+$", first): return None, None
    if not re.match(r"^[A-Z][a-zA-Z'-]+$", last): return None, None
    fp = {'Pacific Time','Central Time','Eastern Time','Mountain Time',
          'American Samoa','El Salvador','Right Arrow','Left Arrow'}
    if first in fp or last in fp: return None, None
    return first, last

def check_email(email):
    out, _, _ = psql(f"SELECT COUNT(*) FROM people.emails WHERE LOWER(email)=LOWER('{email}');")
    try: return int(out) > 0
    except: return False

def check_name(first, last):
    out, _, _ = psql(f"SELECT COUNT(*) FROM people.people WHERE first_name='{first}' AND last_name='{last}' AND source='health-scout';")
    try: return int(out) > 0
    except: return False

def insert_simple(first, last, email, tags):
    """Three-step simple psql insert — NOT DO-block."""
    out, err, rc = psql(
        f"INSERT INTO people.people (first_name,last_name,source,tags,status) "
        f"VALUES ('{first}','{last}','health-scout',ARRAY['{tags}'],'new')"
    )
    if rc != 0 and 'duplicate' not in err.lower():
        return f'FAIL p:{err[:80]}'
    out, _, _ = psql(
        f"SELECT id FROM people.people WHERE first_name='{first}' AND last_name='{last}' AND source='health-scout' LIMIT 1;"
    )
    try: pid = int(out)
    except: return f'FAIL id lookup:{out[:80]}'
    out, err, rc = psql(
        f"INSERT INTO people.emails (person_id,email,source) VALUES ({pid},'{email}','health-scout') ON CONFLICT DO NOTHING;"
    )
    if rc != 0: return f'FAIL e:{err[:80]}'
    return 'OK'

HN_HANDLES = []
print(f"Processing {len(HN_HANDLES)} HN handles...")
for handle, desc, tags in HN_HANDLES:
    try:
        url = f'https://api.github.com/search/commits?q=author:{handle}&per_page=3'
        req = urllib.request.Request(url, headers={
            'User-Agent': 'BS-OS-HealthScout/1.0',
            'Accept': 'application/vnd.github.cloak-preview'
        })
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read())
            for item in data.get('items', []):
                commit = item.get('commit', {})
                ad = commit.get('author', {})
                name = (ad.get('name','') or '').strip()
                email = (ad.get('email','') or '').strip().lower()
                if not email or 'noreply' in email or '@' not in email: continue
                if not is_clean_email(email): continue
                parts = name.split()
                if len(parts) < 2: continue
                first, last = clean_name(parts[0], ' '.join(parts[1:]))
                if not first or not last: continue
                if not check_email(email) and not check_name(first, last):
                    result = insert_simple(first, last, email, tags)
                    if result == 'OK':
                        print(f'  NEW: {first} {last} <{email}>')
                break
    except urllib.error.HTTPError as e:
        if e.code == 422: pass
    except: pass
    time.sleep(10)