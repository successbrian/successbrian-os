#!/usr/bin/env python3
"""Health-scout date-qualified fresh-window sweep (the ONLY remaining productive angle).

When the niche is ~100% saturated (all topic-search + page-depth veins hit GitHub's
1000-result ceiling), brand-new repos pushed since a cutoff date are guaranteed-unmined.
Search API (date-qualified) + shallow `git clone` (zero core API) extracts real
commit-author name+email pairs.

Usage:  python3 health_date_sweep.py     (edit DATE + TERMS for the next window)
Output: LEAD:First|Last|email|repo|stars|term lines + TOTAL:N + SEARCH_CALLS:N on stdout,
        progress on stderr.

Run #20 (Aug 26 2026): pushed:>2026-08-12 across 22 health terms -> 17 raw -> 6 net-new
after email dedup vs DB. Rate-limit note: search API is 10 req/min unauthenticated ->
time.sleep(7) between searches (sleep(3) blew the bucket, run #4). Core API is untouched
(git clone), so the 60/hr core limit is never the binding constraint here.

Run #21 (Aug 27 2026): advanced DATE to >2026-08-15 -> 16 raw / 3 net-new (13 dupes — core
terms now saturated even at fresh windows). Supplemental FRESH-TERM sweep (drug names +
inflammation + metabolic: retatrutide, liraglutide, dulaglutide, inflammation+biomarker,
hs-crp, metabolic+syndrome, insulin+calculator, carb+counting, glucose+ketone,
diet+inflammation, semaglutide+app, insulin+sensitivity, anti+inflammatory+diet,
blood+glucose+prediction, glycemic+load, fasting+glucose, cortisol+glucose, glucose+spike)
-> 7 raw / 3 net-new (Shangze Huang DII-MetS, Barada Chakraborty gut project, Jordi
Marias i Parella NutritionalPlanner). Total 6 net-new this run. FRESH-TERM rotation is now
the more productive angle than advancing the date window.

Dedup: pre-query people.emails for the batch's addresses BEFORE insert (the emails table
has UNIQUE (person_id,email) but NOT a unique email column -> ON CONFLICT does NOT dedup).
"""
import urllib.request, json, subprocess, re, time, os, sys, tempfile, shutil

DATE = "2026-08-12"  # repos pushed in last ~14 days

TERMS = [
    "glucose+monitor", "semaglutide", "glp-1", "ozempic", "wegovy",
    "tirzepatide", "continuous+glucose+monitor", "diabetes+app",
    "blood+sugar+tracker", "inflammation+tracker", "insulin+resistance",
    "metabolic+health", "diabetes+prediction", "cgm", "blood+glucose",
    "prediabetes", "type+1+diabetes", "type+2+diabetes",
    "glycemic+index", "a1c", "hba1c", "diabetes+management",
    "glucose+sensor", "diabetic+retinopathy",
]

BIG_ORGS = {'microsoft','google','meta','openai','nvidia','amazon','apple','facebook',
            'intel','ibm','oracle','alibaba','tencent','baidu','api-evangelist'}

BAD_EMAILS = ['noreply.github.com','users.noreply.github.com','users.noreply.huggingface.co',
              'action@github.com','example.com','example.org','test.com','localhost.localdomain',
              '.home','.lan','.internal','health-scout.local']

BAD_NAMES = ['dependabot','bot','github-actions','renovate','codecov','semantic-release',
             'imgbot','auto-merge','greenkeeper','cursor','windsurf','copilot','cline','aider','devin',
             'your name']

NON_HEALTH = ['GLPI','ITIL','asset management','inventory','ticketing',
    'css','css3','sass','less','tailwind','bootstrap',
    'react','vue','angular','next.js','nuxt','svelte',
    'blockchain','crypto','bitcoin','ethereum','nft',
    'docker','kubernetes','terraform','ansible',
    'api wrapper','sdk','client library',
    'TRT','testosterone','hormone replacement',
    'car','vehicle','automotive',
    'subgrid','circumgalactic','cosmology','galaxy']

TITLE_PREFIX = {'dr','mr','mrs','ms','prof','md','sk','syed','haji','mohd','mohammed'}
ROLE_WORDS = {'developer','admin','info','support','sales','contact','team','marketing','hello','webmaster','owner'}

def is_bad_email(email):
    if not email or '@' not in email: return True
    el = email.lower()
    for b in BAD_EMAILS:
        if b in el: return True
    domain = el.split('@')[1]
    if '.' not in domain: return True
    for tld in ('.local', '.home', '.lan', '.internal'):
        if domain.endswith(tld): return True
    if re.search(r'@\d+-\d+-\d+-\d+\.', el): return True
    return False

def is_bad_name(name):
    if not name: return True
    nl = name.lower()
    for b in BAD_NAMES:
        if b in nl: return True
    name_clean = name.split('(')[0].split('|')[0].strip()
    name_clean = re.sub(r'\s*\[.*?\]\s*', ' ', name_clean).strip()
    parts = name_clean.split()
    if len(parts) < 2 or len(parts[0]) < 2 or len(parts[-1]) < 2: return True
    return False

def is_non_health(repo):
    desc = (repo.get('description') or '').lower()
    name = repo['full_name'].lower()
    topics_list = [t.lower() for t in repo.get('topics', [])]
    combined = f"{desc} {' '.join(topics_list)} {name}"
    for kw in NON_HEALTH:
        if kw.lower() in combined: return True
    return False

def fetch_json(url, timeout=15):
    req = urllib.request.Request(url, headers={
        "Accept":"application/vnd.github.v3+json",
        "User-Agent":"health-scout-cron/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())

def clean_name(name):
    name_clean = name.split('(')[0].split('|')[0].strip()
    name_clean = re.sub(r'\s*\[.*?\]\s*', ' ', name_clean).strip()
    name_clean = re.sub(r'\s+(MPH|MD|PhD|RN|MSc|DrPH|DNP|PA-C|DO|MBBS|MSW|RD|DPT)\b', '', name_clean, flags=re.IGNORECASE).strip()
    parts = name_clean.split()
    if len(parts) < 2: return None
    if parts[0].rstrip('.').lower() in TITLE_PREFIX:
        parts = parts[1:]
        if len(parts) < 2: return None
    if re.match(r'^[A-Za-z]\.?$', parts[0]) and len(parts) > 2:
        parts = parts[1:]
    if len(parts) < 2: return None
    fn, ln = parts[0], ' '.join(parts[1:])
    if ln.lower() in ROLE_WORDS or fn.lower() in ROLE_WORDS: return None
    fn = fn.title(); ln = ln.title()
    return fn, ln

def git_emails(clone_url):
    """Shallow clone + extract author name/email pairs from git log (zero core API)."""
    d = tempfile.mkdtemp(prefix="gh_")
    try:
        r = subprocess.run(["git","clone","--filter=blob:none","--no-checkout","--depth","30",
                            clone_url, d], capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            return []
        r = subprocess.run(["git","-C",d,"log","--all","--format=%an|%ae"],
                           capture_output=True, text=True, timeout=20)
        out = []
        for line in r.stdout.strip().splitlines():
            if '|' not in line: continue
            nm, em = line.rsplit('|', 1)
            out.append((nm.strip(), em.strip()))
        return out
    finally:
        shutil.rmtree(d, ignore_errors=True)

def main():
    leads = []
    seen_keys = set()
    seen_repos = set()
    search_calls = 0

    for term in TERMS:
        if search_calls >= 22:  # stay under search rate limit (10/min)
            break
        url = f"https://api.github.com/search/repositories?q={term}+pushed:>{DATE}&sort=updated&per_page=8"
        try:
            data = fetch_json(url)
            search_calls += 1
            repos = data.get('items', [])
            total = data.get('total_count', 0)
            print(f"SEARCH:{term} -> total={total} returned={len(repos)}", file=sys.stderr)
            for repo in repos:
                if not repo.get('owner'):  # owner:null (deleted account) — guard before .login
                    continue
                owner = repo['owner']['login'].lower()
                full = repo['full_name']
                if owner in BIG_ORGS: continue
                if full in seen_repos: continue
                if is_non_health(repo): continue
                seen_repos.add(full)
                print(f"  CLONE:{full} ({repo['stargazers_count']}*)\t{repo.get('description','')[:60]}", file=sys.stderr)
                for nm, em in git_emails(repo['clone_url']):
                    if is_bad_email(em): continue
                    if is_bad_name(nm): continue
                    parsed = clean_name(nm)
                    if not parsed: continue
                    fn, ln = parsed
                    local = em.split('@')[0].lower()
                    if local in ROLE_WORDS: continue
                    key = f"{fn.lower()}|{ln.lower()}|{em.lower()}"
                    if key in seen_keys: continue
                    seen_keys.add(key)
                    leads.append({'first':fn,'last':ln,'email':em,'repo':full,'stars':repo['stargazers_count'],'term':term})
        except Exception as e:
            print(f"FAIL:{term}:{e}", file=sys.stderr)
        time.sleep(7)  # throttle search API

    # dedup by email within batch
    by_email = {}
    for l in leads:
        by_email.setdefault(l['email'].lower(), l)
    leads = list(by_email.values())

    for l in leads:
        print(f"LEAD:{l['first']}|{l['last']}|{l['email']}|{l['repo']}|{l['stars']}*|{l['term']}")
    print(f"TOTAL:{len(leads)}")
    print(f"SEARCH_CALLS:{search_calls}")

if __name__ == '__main__':
    main()
