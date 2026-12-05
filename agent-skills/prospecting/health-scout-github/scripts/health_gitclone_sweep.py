#!/usr/bin/env python3
"""Health-scout git-clone sweep — email extraction with ZERO core-API usage.

Why this script exists: the canonical health_github_harvest.py uses the GitHub
REST API's /commits endpoint (CORE bucket, 60/hr). When that bucket is exhausted
or you want to clone 30-60 repos in one run, this variant finds repos via the
SEARCH API (separate 10/min bucket) then extracts commit emails with
`git clone --depth 25` + `git log` — no core API at all.

Proven Aug 14 2026: 59 repos cloned, 22 net-new people / 24 emails, 0 core-API calls.
Latest Aug 17 2026 (residual #20): 95 repos cloned, 29 net-new people / 29 emails
  (728/679 cumulative). DATE_QUAL pushed:>2026-08-16; retinopathy detection p21-22
  still the richest vein. See references/db-insert-pitfalls.md for the psql
  `RETURNING id` two-line-output bug + email-pairing recovery pattern.

Usage:
  python3 health_gitclone_sweep.py   # prints LEAD:First|Last|email|repo|stars lines

Config (edit before each run — advance pointers past consumed pages/angles):
  - DATE_QUAL: `pushed:>YYYY-MM-DD`. RULE: advance to ~1 day BEFORE the current
    run's date, never the same day (same-day windows return 0 repos — the window
    outruns the push index). If a window returns 0 across all terms, the date
    sweep is dry: fall back to PAGE_DEPTH_TOPICS (date-independent).
  - PAGE_DEPTH_TOPICS: retinopathy page-depth is the last rich date-independent
    vein (detection has 3,188 repos). sort=stars, push pages deeper each run.
"""
import urllib.request, json, sys, re, os, subprocess, time, random

DATE_QUAL = "pushed:>2026-08-16"  # advance ~1 day before current run (Aug 17); NEVER same-day

DATE_TOPICS = [
    'continuous+glucose+monitor', 'glucose+tracker', 'diabetes+tracker',
    'cgm+app', 'insulin+pump', 'blood+sugar+monitor', 'glucometer+app',
    'inflammation+tracker', 'insulin+resistance+tracker', 'prediabetes+tracker',
    'metabolic+health+tracker', 'diabetic+retinopathy+detection',
]

PAGE_DEPTH_TOPICS = {
    'diabetic+retinopathy+detection': [21, 22],  # 3188 repos; push deeper
    'diabetic+retinopathy+segmentation': [11, 12],
    'diabetic+retinopathy+classification': [8, 9],
    'continuous+glucose+monitor': [6, 7],  # residual #19 recommendation: push p6+
}

FRESH_ANGLES = ['retinal+image+diabetes+classification', 'fundus+image+classification',
                'diabetic+retinopathy+grading', 'glucose+monitor+machine+learning',
                'chronic+inflammation+analysis', 'insulin+resistance+prediction']

BIG_ORGS = {'microsoft','google','meta','openai','nvidia','amazon','apple','facebook',
            'intel','ibm','oracle','alibaba','tencent','baidu','api-evangelist'}

BAD_EMAILS = ['noreply.github.com','users.noreply.github.com','users.noreply.huggingface.co',
              'action@github.com','example.com','example.org','test.com','localhost.localdomain',
              '.home','.lan','.internal','health-scout.local']

BAD_NAMES = ['dependabot','bot','github-actions','renovate','codecov','semantic-release',
             'imgbot','auto-merge','greenkeeper','cursor','windsurf','copilot','cline','aider','devin',
             'your name','first last','john doe','name surname']

NON_HEALTH = ['GLPI','ITIL','asset management','inventory','ticketing',
    'css','css3','sass','less','tailwind','bootstrap',
    'react','vue','angular','next.js','nuxt','svelte',
    'blockchain','crypto','bitcoin','ethereum','nft',
    'docker','kubernetes','terraform','ansible',
    'api wrapper','sdk','client library',
    'TRT','testosterone','hormone replacement','car','vehicle','automotive']

DEGREE_SUFFIX = re.compile(r'\s+(MPH|MD|PhD|RN|MSc|DrPH|DNP|PA-C|DO|MBBS|MSW|RD|DPT)\b', re.IGNORECASE)
DEGREE_SUFFIX_DOTS = re.compile(r'\s+(M\.S\.|B\.S\.|Ph\.D\.|M\.D\.|Sc\.D\.)\b', re.IGNORECASE)
TITLE_PREFIX = {'dr','mr','mrs','ms','prof'}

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

def clean_name(name):
    name = name.split('(')[0].split('|')[0].strip()
    name = re.sub(r'\s*\[.*?\]\s*', ' ', name).strip()
    name = DEGREE_SUFFIX.sub('', name)
    name = DEGREE_SUFFIX_DOTS.sub('', name)
    return name.rstrip(',').strip()

def is_bad_name(name):
    if not name: return True
    nl = name.lower()
    for b in BAD_NAMES:
        if b in nl: return True
    parts = clean_name(name).split()
    if len(parts) < 2 or len(parts[0]) < 2 or len(parts[-1]) < 2: return True
    if parts[0].rstrip('.').lower() in TITLE_PREFIX:
        parts = parts[1:]
        if len(parts) < 2: return True
    return False

def is_non_health(repo):
    desc = (repo.get('description') or '').lower()
    name = repo['full_name'].lower()
    topics_list = [t.lower() for t in repo.get('topics', [])]
    combined = f"{desc} {' '.join(topics_list)} {name}"
    for kw in NON_HEALTH:
        if kw.lower() in combined: return True
    return False

def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={
        "Accept":"application/vnd.github.v3+json", "User-Agent":"health-scout-cron/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())

def extract_commits(full_name, workdir):
    """Shallow clone + git log → unique (name, email) pairs. Zero core API."""
    slug = full_name.replace('/', '__')
    dest = os.path.join(workdir, slug)
    if os.path.exists(dest):
        subprocess.run(['git','-C',dest,'fetch','--depth','25','--quiet'], capture_output=True, timeout=60)
    else:
        r = subprocess.run(['git','clone','--quiet','--depth','25',
                            f'https://github.com/{full_name}.git', dest],
                           capture_output=True, timeout=90)
        if r.returncode != 0: return []
    if not os.path.isdir(os.path.join(dest, '.git')): return []
    r = subprocess.run(['git','-C',dest,'log','--format=%an|%ae'], capture_output=True, text=True, timeout=30)
    seen = set(); pairs = []
    for line in r.stdout.splitlines():
        if '|' not in line: continue
        name, email = line.split('|', 1)
        name = name.strip(); email = email.strip()
        if is_bad_email(email) or is_bad_name(name): continue
        key = f"{name.lower()}|{email.lower()}"
        if key in seen: continue
        seen.add(key)
        pairs.append((name, email))
    return pairs

def main():
    workdir = '/tmp/health_clone'
    os.makedirs(workdir, exist_ok=True)
    repos = {}
    api_calls = 0

    for topic in DATE_TOPICS:
        q = f"{topic}+{DATE_QUAL}"
        try:
            data = fetch_json(f"https://api.github.com/search/repositories?q={q}&sort=updated&per_page=8")
            api_calls += 1
            items = data.get('items', [])
            print(f"DATE-TOPIC:{topic} → {len(items)} repos", file=sys.stderr)
            random.shuffle(items)
            for repo in items[:6]:
                if repo['owner']['login'].lower() in BIG_ORGS: continue
                if is_non_health(repo): continue
                repos[repo['full_name']] = repo
        except Exception as e:
            print(f"FAIL-date:{topic}:{e}", file=sys.stderr)
        time.sleep(6.5)

    for topic, pages in PAGE_DEPTH_TOPICS.items():
        for page in pages:
            try:
                data = fetch_json(f"https://api.github.com/search/repositories?q={topic}&sort=stars&per_page=8&page={page}")
                api_calls += 1
                items = data.get('items', [])
                print(f"PAGE:{topic}_p{page} → {len(items)} repos", file=sys.stderr)
                if not items: break
                random.shuffle(items)
                for repo in items[:6]:
                    if repo['owner']['login'].lower() in BIG_ORGS: continue
                    if is_non_health(repo): continue
                    repos[repo['full_name']] = repo
            except Exception as e:
                print(f"FAIL-page:{topic}_p{page}:{e}", file=sys.stderr)
            time.sleep(6.5)

    for topic in FRESH_ANGLES:
        try:
            data = fetch_json(f"https://api.github.com/search/repositories?q={topic}&sort=stars&per_page=8")
            api_calls += 1
            items = data.get('items', [])
            print(f"ANGLE:{topic} → {len(items)} repos", file=sys.stderr)
            random.shuffle(items)
            for repo in items[:6]:
                if repo['owner']['login'].lower() in BIG_ORGS: continue
                if is_non_health(repo): continue
                repos[repo['full_name']] = repo
        except Exception as e:
            print(f"FAIL-angle:{topic}:{e}", file=sys.stderr)
        time.sleep(6.5)

    print(f"=== Cloning {len(repos)} unique repos ===", file=sys.stderr)
    seen = set(); all_leads = []
    for full_name, repo in repos.items():
        for name, email in extract_commits(full_name, workdir):
            parts = clean_name(name).split()
            if parts[0].rstrip('.').lower() in TITLE_PREFIX:
                parts = parts[1:]
            if len(parts) < 2: continue
            fn, ln = parts[0], ' '.join(parts[1:])
            key = f"{fn.lower()}|{ln.lower()}|{email.lower()}"
            if key in seen: continue
            seen.add(key)
            all_leads.append({'first':fn,'last':ln,'email':email,'repo':full_name,'stars':repo['stargazers_count']})

    for lead in all_leads:
        print(f"LEAD:{lead['first']}|{lead['last']}|{lead['email']}|{lead['repo']}|{lead['stars']}★")
    print(f"TOTAL:{len(all_leads)}", file=sys.stderr)
    print(f"API_CALLS:{api_calls}", file=sys.stderr)

if __name__ == '__main__':
    main()
