#!/usr/bin/env python3
"""Health-scout residual #14 supplemental — date-qualified fresh-repo harvest + new rephrase angles."""
import urllib.request, json, sys, random, re

# Date-qualified searches surface repos pushed in last ~13 days (guaranteed-unmined)
DATE_TOPICS = [
    'diabetic+retinopathy+pushed:>2026-08-01',
    'glucose+monitor+pushed:>2026-08-01',
    'inflammation+pushed:>2026-08-01',
    'diabetes+tracker+pushed:>2026-08-01',
    'continuous+glucose+pushed:>2026-08-01',
    'prediabetes+pushed:>2026-08-01',
    'gestational+diabetes+pushed:>2026-08-01',
    'blood+sugar+pushed:>2026-08-01',
]

BIG_ORGS = {'microsoft','google','meta','openai','nvidia','amazon','apple','facebook',
            'intel','ibm','oracle','alibaba','tencent','baidu','api-evangelist'}

BAD_EMAILS = ['noreply.github.com','users.noreply.github.com','users.noreply.huggingface.co',
              'action@github.com','example.com','example.org','test.com','localhost.localdomain',
              '.home','.lan','.internal','health-scout.local']

BAD_NAMES = ['dependabot','bot','github-actions','renovate','codecov','semantic-release',
             'imgbot','auto-merge','greenkeeper','cursor','windsurf','copilot','cline','aider','devin']

NON_HEALTH = ['GLPI','ITIL','asset management','inventory','ticketing',
    'css','css3','sass','less','tailwind','bootstrap',
    'react','vue','angular','next.js','nuxt','svelte',
    'blockchain','crypto','bitcoin','ethereum','nft',
    'docker','kubernetes','terraform','ansible',
    'api wrapper','sdk','client library',
    'TRT','testosterone','hormone replacement',
    'car','vehicle','automotive']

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
        "User-Agent":"health-scout-cron/1.9"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())

def get_commits(full_name, per_page=8):
    try:
        return fetch_json(f"https://api.github.com/repos/{full_name}/commits?per_page={per_page}", timeout=10)
    except: return []

def main():
    all_leads = []
    seen = set()
    api_calls = 0
    for topic in DATE_TOPICS:
        if api_calls >= 30: break
        url = f"https://api.github.com/search/repositories?q={topic}&sort=updated&per_page=8"
        try:
            data = fetch_json(url)
            api_calls += 1
            repos = data.get('items', [])
            print(f"TOPIC:{topic} → {len(repos)} repos", file=sys.stderr)
            random.shuffle(repos)
            for repo in repos[:5]:
                owner = repo['owner']['login'].lower()
                if owner in BIG_ORGS: continue
                if is_non_health(repo):
                    print(f"  SKIP:{repo['full_name']} (non-health)", file=sys.stderr)
                    continue
                commits = get_commits(repo['full_name'])
                api_calls += 1
                for c in commits:
                    email = c['commit']['author']['email']
                    name = c['commit']['author']['name']
                    if is_bad_email(email) or is_bad_name(name): continue
                    name_clean = name.split('(')[0].split('|')[0].strip()
                    name_clean = re.sub(r'\s*\[.*?\]\s*', ' ', name_clean).strip()
                    name_clean = re.sub(r'\s+(MPH|MD|PhD|RN|MSc|DrPH|DNP|PA-C|DO|MBBS|MSW|RD|DPT)\b', '', name_clean, flags=re.IGNORECASE).strip()
                    parts = name_clean.split()
                    if len(parts) < 2: continue
                    if parts[0].rstrip('.').lower() in {'dr','mr','mrs','ms','prof'}:
                        parts = parts[1:]
                        if len(parts) < 2: continue
                    fn, ln = parts[0], ' '.join(parts[1:])
                    key = f"{fn.lower()}|{ln.lower()}|{email.lower()}"
                    if key in seen: continue
                    seen.add(key)
                    all_leads.append({'first':fn,'last':ln,'email':email,
                        'repo':repo['full_name'],'stars':repo['stargazers_count'],'topic':topic})
        except Exception as e:
            print(f"FAIL:{topic}:{e}", file=sys.stderr)

    for lead in all_leads:
        print(f"LEAD:{lead['first']}|{lead['last']}|{lead['email']}|{lead['repo']}|{lead['stars']}★|{lead['topic']}")
    print(f"TOTAL:{len(all_leads)}")
    print(f"API_CALLS:{api_calls}")

if __name__ == '__main__':
    main()
