#!/usr/bin/env python3
"""Business Credit Scout — hardened HN lead-discovery pipeline (v2+).

Proven working Aug 13 cron. Two keys over earlier versions:
  1. Name must come from the HN profile `about` field first line, OR a
     first.last / first_last email local part. NEVER from the handle alone.
  2. Aggressive junk-email + junk-name blocklists (example/test/placeholder,
     unsubscribe, googlegroups, mozmail, snap subdomains, role prefixes, and
     brand/pseudonym words that previously fabricated names).

Run:  python3 credit_scout_v2.py
Writes directly to people_unified via psql (two-step INSERT, email dedup).
"""
import json, re, time, subprocess, urllib.request, urllib.parse

UA = {'User-Agent': 'Mozilla/5.0 (compatible; business-credit-scout/2.0)'}
EMAIL_RE = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')
HTML_TAG = re.compile(r'<[^>]+>')

ROLE_PREFIXES = {'support','info','contact','hello','admin','sales','billing','help','jobs',
    'careers','hr','ceo','cfo','cto','coo','founder','privacy','security','abuse',
    'postmaster','webmaster','hostmaster','news','press','media','team','office','mail',
    'mailbox','noreply','no-reply','notifications','marketing','business','hello','hi','hey'}
BRAND_WORDS = {'media','innovations','solutions','studios','group','labs','digital','creative',
    'design','studio','agency','company','technologies','systems','services','ventures',
    'capital','partners','consulting','marketing','productions','software','inc','llc',
    'corp','ltd','co','exchange','cloud','network','international','institute','foundation',
    'holdings','enterprises','academy','center','community','energy','global','page',
    'gentrace','tinfoil','judicata','ceejayoz','aircada','breakrs','agfunder','aidscholar',
    'kotsf','tymar','westwind','west','wind','block','crafted','works','fuel','security',
    'gecko','safety','guard','protect','front','end','house','company','money','sql',
    'design','hire','the','space','filmport','moneyco','deepsql','finance','fund','funding',
    'capital','loan','credit','tech','ai','app','io','dev','lab','hub','plus','searchrush',
    'official','news','magazine','accounting','founder','engineer','developer','ceo','cto'}
PSEUDONYM = {'shining','wizard','mr','mrs','ms','dr','sir','lord','king','queen','dragon',
    'ninja','pirate','zombie','ghost','demon','angel','devil','warlock','master','slayer',
    'hunter','beast','monster','hero','legend','boss','chief','captain','colonel','general',
    'sarge','professor','doctor','the','a','an','and','or','of','in','on','at','to','for'}

# Non-name words that slipped through as first/last names in prior cycles
JUNK_WORDS = {'languages','php','python','ruby','java','javascript','golang','rust','sql',
    'silent','partner','factory','reboot','fail','more','golden','abc','north','creao',
    'kyle','neon','taking','run','me','block','blocks','crafted','works','eminent','went',
    'greenie','beans','sage','cookinghelp','prime','venture','enthusiast','shiv','cat',
    'manage','address','tpm','ntt','ask','car','wagner','steven','yuriy','aryya','brandon',
    'jeff','erik','language','dev','developer','founder','engineer','designer','consultant',
    'freelance','freelancer','agency','company','startup','business','credit','loan','funding',
    'money','capital','accounting','marketing','sales','support','info','contact','hello','hi','hey'}
COMMON_FIRST = {'chris','mike','michael','john','david','james','robert','daniel','paul','mark',
    'steve','steven','andrew','kevin','brian','jason','matthew','ryan','scott','eric','tom',
    'thomas','peter','richard','william','joseph','charles','george','edward','frank','harry',
    'henry','sam','samuel','alex','ben','benjamin','greg','gregory','nick','nicholas','jon',
    'jonathan','josh','joshua','adam','alan','patrick','jeff','jeffrey','tim','timothy','tony',
    'anthony','jim','bob','joe','jack','jacob','max','ian','iain','simon','phil','rick','duncan',
    'alexander','lawrence','stephen','martin','nathaniel','sebastian','ted','ed','ken','neil',
    'craig','rob','curt','guy','dean','ross','andy','shaun','bill','fred','carl','doug','ray',
    'larry','bruce','dan','matt','nathan','aaron','kyle','justin','brandon','sean','ethan',
    'zach','cody','dustin','travis','gabe','jimmy','scott','tommy','jeremy','victor','eugene',
    'al','jo','faiz','jason','harinder','kurtis','tomasz','william','leif','alberto','dave',
    'anton','justin','amber','harry','pablo','davide','gabriel','vanny','clay','peter','huzaifa'}

def hf(url, timeout=15):
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())

def pg(sql, timeout=60):
    p = subprocess.run(['psql','-h','/var/run/postgresql','-U','successbrian','-d','people_unified',
                        '-t','-A','-c',sql], capture_output=True, text=True, timeout=timeout)
    return p.stdout.strip(), p.stderr.strip(), p.returncode

def valid_person_name(first, last):
    if not first or not last:
        return False
    f, l = first.strip(), last.strip()
    if len(f) < 2 or len(l) < 2:
        return False
    if not f.isalpha() or not l.isalpha():
        return False
    fl, ll = f.lower(), l.lower()
    if fl in BRAND_WORDS or ll in BRAND_WORDS:
        return False
    if fl in JUNK_WORDS or ll in JUNK_WORDS:
        return False
    if fl in PSEUDONYM or ll in PSEUDONYM:
        return False
    if len(f) == 2 and fl not in COMMON_FIRST:
        return False
    if len(l) == 3 and ll in {'dev','io','co','ai','org','net','com','edu','gov','mil','app','web'}:
        return False
    return True

def name_from_about(about):
    """Extract a real 'First Last' from the first line(s) of the HN about field."""
    if not about:
        return None
    text = HTML_TAG.sub(' ', about)
    text = text.replace('&#x2F;','/').replace('&#x27;',"'").replace('&amp;','&')
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if '@' in line or 'http' in line.lower() or '/' in line:
            continue
        line = re.split(r'\s*(?:email|Email|E:|contact|Contact|reach|at)\b', line)[0].strip()
        words = re.findall(r"[A-Za-z][A-Za-z.'\-]+", line)
        if len(words) >= 2:
            first, last = words[0], words[-1]
            if valid_person_name(first, last):
                return first.capitalize(), last.capitalize()
        elif len(words) == 1 and len(words[0]) > 3:
            w = words[0]
            camel = re.findall(r'[A-Z][a-z]+', w)
            if len(camel) >= 2 and valid_person_name(camel[0], camel[-1]):
                return camel[0].capitalize(), camel[-1].capitalize()
    return None

def name_from_email_local(email):
    """first.last / first_last local part, only when personal domain or provider."""
    local, domain = email.split('@')
    local = local.split('+')[0].lower()
    if local.split('.')[0] in ROLE_PREFIXES or local.split('_')[0] in ROLE_PREFIXES:
        return None
    for sep in ['.', '_']:
        parts = [p for p in local.split(sep) if p.isalpha() and len(p) >= 2]
        if len(parts) >= 2:
            first, last = parts[0], parts[-1]
            if valid_person_name(first, last):
                return first.capitalize(), last.capitalize()
    return None

def valid_email(email):
    email = email.strip().strip('.').strip(',')
    if not re.fullmatch(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}', email):
        return False
    local, domain = email.split('@')
    local_l = local.lower()
    domain_l = domain.lower()
    for junk in ['example','exmaple','exmple','test','sample','placeholder','yourname',
                 'username','name@','subscribe','unsubscribe','signup','noreply','no-reply',
                 'temporary','temp','mailto','foo','bar','baz','deadline','variety','billboard']:
        if junk in local_l or junk in domain_l:
            return False
    if 'googlegroups' in domain_l or 'example.com' in domain_l or domain_l in {'email.com','email.deadline.com','foo.bar.baz'}:
        return False
    if domain_l == 'mozmail.com' or domain_l.endswith('.mozmail.com'):
        return False
    if domain_l == 'snap.com' or domain_l.endswith('.snap.com'):
        return False
    base = local_l.split('+')[0]
    segs = base.split('.')
    if sum(1 for s in segs if len(s) == 1) >= 3:
        return False
    if base in ROLE_PREFIXES:
        return False
    if base.split('.')[0] in ROLE_PREFIXES or base.split('_')[0] in ROLE_PREFIXES:
        return False
    if base.startswith(('hn_','hn-','hn.')):
        return False
    if len(base) < 2:
        return False
    if domain_l.endswith('.edu') or domain_l.endswith('.gov') or domain_l.endswith('.mil'):
        return False
    if domain_l.endswith('.ac.uk') or domain_l.endswith('.edu.au'):
        return False
    if domain_l in {'amd.com','adyen.com','stanford.edu','google.com','microsoft.com','amazon.com',
                    'apple.com','meta.com','netflix.com','intel.com','nvidia.com','oracle.com','ibm.com',
                    'stjude.org','recycleye.com'}:
        return False
    return True

def pick_email(about, comment_emails):
    cands = []
    if about:
        cands += [e for e in EMAIL_RE.findall(HTML_TAG.sub(' ', about)) if valid_email(e)]
    cands += [e for e in comment_emails if valid_email(e)]
    def score(e):
        local, dom = e.split('@')
        s = 0
        if dom.lower() in {'gmail.com','proton.me','protonmail.com','outlook.com','yahoo.com',
                           'hotmail.com','icloud.com','fastmail.com','hey.com','pm.me'}:
            s += 1
        if local.lower().split('+')[0] not in ROLE_PREFIXES:
            s += 1
        if '.' in local or '_' in local:
            s += 1
        return s
    if not cands:
        return None
    cands = sorted(set(c.lower() for c in cands), key=score, reverse=True)
    return cands[0]

def load_existing():
    out,_,_ = pg("SELECT lower(email) FROM people.emails WHERE source='credit-scout';")
    return set(out.splitlines())

def insert(first, last, email):
    out,_,rc = pg(f"SELECT 1 FROM people.emails WHERE lower(email)='{email.lower().replace(chr(39),chr(39)*2)}' LIMIT 1;")
    if out.strip():
        return None, 'exists'
    fe, le = first.replace("'","''"), last.replace("'","''")
    ee = email.lower().replace("'","''")
    _,_,rc = pg(f"INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('{fe}','{le}','credit-scout',ARRAY['business_credit'],'new');")
    if rc != 0:
        return None, 'err_insert'
    out,_,rc = pg(f"SELECT id FROM people.people WHERE first_name='{fe}' AND last_name='{le}' AND source='credit-scout' ORDER BY id DESC LIMIT 1;")
    if not out.strip().isdigit():
        return None, 'err_id'
    pid = int(out.strip())
    _,_,rc = pg(f"INSERT INTO people.emails (person_id,email,source) VALUES ({pid},'{ee}','credit-scout') ON CONFLICT DO NOTHING;")
    return pid, 'ok'

def main():
    existing = load_existing()
    print(f"[*] existing credit-scout emails: {len(existing)}")
    queries = ["who wants to be hired", "seeking freelance work", "available for hire",
               "looking for clients", "freelance available", "looking for contract",
               "my email is", "reach me at", "email me at", "contact me at",
               "business funding", "small business loan", "need funding startup"]
    seen_authors = {}
    for q in queries:
        url = ("https://hn.algolia.com/api/v1/search?query=" + urllib.parse.quote(q)
               + "&tags=comment&hitsPerPage=25&numericFilters=created_at_i>1672531200")
        try:
            data = hf(url)
        except Exception as e:
            print(f"[!] query fail {q}: {e}")
            continue
        for hit in data.get('hits', []):
            author = hit.get('author')
            if not author:
                continue
            if author in seen_authors:
                seen_authors[author]['queries'].add(q)
                continue
            text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
            c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
            seen_authors[author] = {'queries': {q}, 'ctx': text[:150], 'c_emails': c_emails}
        time.sleep(0.12)
    print(f"[*] unique authors to profile-check: {len(seen_authors)}")
    inserted = []
    skipped = 0
    for author, info in seen_authors.items():
        try:
            prof = hf(f'https://hacker-news.firebaseio.com/v0/user/{author}.json')
        except Exception:
            skipped += 1
            continue
        about = (prof or {}).get('about') or ''
        email = pick_email(about, info.get('c_emails', []))
        if not email or email in existing:
            skipped += 1
            continue
        name = name_from_about(about) or name_from_email_local(email)
        if not name:
            skipped += 1
            continue
        first, last = name
        pid, status = insert(first, last, email)
        if pid:
            inserted.append((pid, first, last, email, next(iter(info.get('queries', [''])))))
            print(f"  + {first} {last} <{email}> id={pid}")
        else:
            skipped += 1
        time.sleep(0.05)
    print(f"\n==== RESULT ====\nInserted: {len(inserted)} | Skipped: {skipped}")
    for pid, first, last, email, q in inserted:
        print(f"  {pid}\t{first} {last}\t{email}\t[{q}]")

if __name__ == '__main__':
    main()
