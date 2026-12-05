#!/usr/bin/env python3
"""Business Credit Scout — pass 2 (hardened).

Fixes over credit_scout_v2.py:
  1. name_from_email_local rejects TLD-like last segments (.work, .com, .tech ...).
  2. Expanded BRAND_WORDS + JUNK_WORDS (hardware, products, seeking, interests...).
  3. name_from_about skips label lines (seeking/interests/location/remote/...).
  4. Business-credit-focused query list across comment + ask_hn + story pools.
"""
import json, re, time, subprocess, urllib.request, urllib.parse, unicodedata

UA = {'User-Agent': 'Mozilla/5.0 (compatible; business-credit-scout/2.1)'}
EMAIL_RE = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')
HTML_TAG = re.compile(r'<[^>]+>')

ROLE_PREFIXES = {'support','info','contact','hello','admin','sales','billing','help','jobs',
    'careers','hr','ceo','cfo','cto','coo','founder','privacy','security','abuse',
    'postmaster','webmaster','hostmaster','news','press','media','team','office','mail',
    'mailbox','noreply','no-reply','notifications','marketing','business','hello','hi','hey',
    'actions','action','bot','automation','github','git','root',
    # Spanish/Portuguese role prefixes (bank #29): comercial = sales/commercial
    'comercial','ventas'}

# Expanded brand words — anything a company/product name would use as a surname/first name
BRAND_WORDS = {'media','innovations','solutions','studios','group','labs','digital','creative',
    'design','studio','agency','company','technologies','systems','services','ventures',
    'capital','partners','consulting','marketing','productions','software','inc','llc',
    'corp','ltd','co','exchange','cloud','network','international','institute','foundation',
    'holdings','enterprises','academy','center','community','energy','global','page',
    'hardware','products','product','store','shop','supplies','supply','clothing','apparel',
    'foods','farms','builders','construction','logistics','transport','manufacturing',
    'automotive','fitness','wellness','climate','cyber','cybersecurity','solutions',
    'works','workshop','studio','studios','collective','collective','house','kitchen',
    'market','mart','coffee','brewing','roasters','distillery','winery','bakery','restaurant',
    'tech','technology','ai','app','io','dev','lab','hub','plus','searchrush',
    'official','news','magazine','accounting','founder','engineer','developer','ceo','cto',
    'gentrace','tinfoil','judicata','ceejayoz','aircada','breakrs','agfunder','aidscholar',
    'kotsf','tymar','westwind','west','wind','block','crafted','fuel','security',
    'gecko','safety','guard','protect','front','end','money','sql','design','hire','the',
    'xero','wave','quickbooks','automattic','thoughtworks','fintecheando','vendo',
    'space','filmport','moneyco','deepsql','finance','fund','funding','capital','loan','credit',
    'officials','helpdesk',
    # bank #16 (Aug 19 cron #3): OCA/odoo integrator company names used as git-author
    # surnames — SerpentCS (Indian integrator), Aktiv Software, Heliconia Solutions,
    # and the OCA translation bot "transbot"
    'serpentcs','aktiv','heliconia','transbot','odoo',
    # bank #17 (Aug 20): OCA l10n-* / account / sale / manufacture / hr / pos / website
    # company + role words used as names — 'Odooexperts Visioncode', 'Solomon Workspace',
    # 'Usdoo Wedoo' (wedoo.tech), 'Entrepreneur Aj', 'Haidd Uit'
    'visioncode','odooexperts','workspace','wedoo','usdoo','haidd','entrepreneur',
    # bank #20 (Aug 21): OCA verticals — company names used as git-author first/last
    # 'Vauxoo Server' (instancia@vauxoo.com), 'Gooderp Wang' (jeff@osbzr.com)
    'vauxoo','gooderp',
    # bank #21 (Aug 21): OCA remaining verticals — company names used as git-author
    # first names ('Lunextlabs Tobi' tp@lunextlabs.de, 'Decindustrie Dsi'
    # decindustrie.dsi@gmail.com)
    'lunextlabs','decindustrie',
    # bank #25 (Aug 21 cron #6): company name used as git-author surname —
    # 'Adrian Btactic' (adrian.gibanel@btactic.com, Btactic = Salesforce partner).
    'btactic',
    # bank #27 (Aug 22 cron): company name used as surname via free-mail alias —
    # 'Denish Prolink' (denish.prolink@gmail.com, Prolink = prolinkinfo/RealEstateCRM).
    # Also 3-part Indonesian names ('Fariz Yoga Syahputra' -> middle name 'yoga'
    # mistaken for surname) and initial-bearing git names ('Dr. M H B Ariyaratne'
    # -> surname truncated to 'Ari' from abbreviated email local 'buddhika.ari').
    'prolink',
    # bank #29 (Aug 24): company-name-as-surname — 'Raul Nazca'
    # (comercial@nazcanetworks.com, Nazca Networks = company)
    'nazca'}

PSEUDONYM = {'shining','wizard','mr','mrs','ms','dr','sir','lord','king','queen','dragon',
    'ninja','pirate','zombie','ghost','demon','angel','devil','warlock','master','slayer',
    'hunter','beast','monster','hero','legend','boss','chief','captain','colonel','general',
    'sarge','professor','doctor','the','a','an','and','or','of','in','on','at','to','for'}

JUNK_WORDS = {'languages','php','python','ruby','java','javascript','golang','rust','sql',
    'silent','partner','factory','reboot','fail','more','golden','abc','north','creao',
    'kyle','neon','taking','run','me','block','blocks','crafted','works','eminent','went',
    'greenie','beans','sage','cookinghelp','prime','venture','enthusiast','shiv','cat',
    'manage','address','tpm','ntt','ask','car','wagner','steven','yuriy','aryya','brandon',
    'language','dev','developer','coder','programmer','founder','engineer','designer','consultant',
    'freelance','freelancer','freelancing','agency','company','startup','business','credit',
    'loan','funding','money','capital','accounting','marketing','sales','support','info',
    'contact','hello','hi','hey','seeking','interests','interested','location','remote',
    'willing','available','looking','guru','fan','expert','specialist','generalist',
    'currently','previously','former','worked','based','javascript','react','node',
    'python','typescript','swift','kotlin','golang','rust','crypto','blockchain','ai',
    'web','mobile','data','cloud','devops','design','product','growth','fullstack',
    'full','stack','back','end','front','backend','frontend','senior','junior','lead',
    'staff','principal','manager','director','head','vp','engineer','hacker','maker','creator',
    # placeholder/spam signals (Aug 13 cron #3)
    'first','last','name','user','email','test','example','sample','placeholder',
    'dotdot','dotcom','nobody','someone','anyone','anonymous','username',
    # junk words surfaced by the sweep pass (Aug 13 cron #4)
    'talent','jobsites','jobsite','external','notches','hoses','hackernews','thrive',
    'th','quot','liar','formerly','grabbag','ogg','countify','engineering','properties',
    'frameworks','django','via','phone','text','discord','forth','then','mobilapp',
    'finswim','everything','loving','badtuple','sarl','care','humble','talent',
    'auto','studium',
    # bot/joke/placeholder words from git repo mining (Aug 17 bank #9):
    # 'Rich Robot', 'Why So', 'Issues Bookin', 'Davidvan Bespoke'
    'robot','so','why','bespoke','bookin','issues',
    # junk from bank #12 (Aug 18): 'Daemon Script' (KDE scripty bot), 'Thought Designs'
    # (company), 'Ben Faker', 'Qwert Izayoi', 'Tky Saitama'
    'daemon','script','scripty','designs','faker','qwert','thought','tky',
    # bank #14 (Aug 19): role/org-word surnames from French/Indian git configs + company
    # accounts + pseudonyms — 'Toofff Development', 'Integration Society',
    # 'Fixit Management', 'Navneet Webkul', 'Anis Programmer', 'Pinky Crab',
    # 'Slordef Vikamet', 'Prog Hasan', 'Icfr Eirl' (EIRL = FR sole-proprietorship form)
    'team','development','society','management','pub','eirl','programmer','prog',
    'root','crab','webkul','laravel','inxenio','tualaweb','koszykarz','toofff',
    'integration','accett','icfr','fixit','articoder','computacionales','slordef',
    'vikamet','minmg','pinky',
    # bank #15 (Aug 19 cron #2): pseudonym/role-word surnames & acronym first names
    # from Main-Street niches — 'Evangeline Drink', 'Mitak Backtrack',
    # 'Silenzio Canguro' (IT "silent kangaroo"), 'Konstantin Photo', 'Adam Cool'
    # (name/email mismatch), 'Icsm Arafat' (ICSM acronym)
    'drink','backtrack','canguro','silenzio','photo','cool','icsm',
    # bank #16 (Aug 19 cron #3): OCA repo-mining junk — 'Mendez Foto' (foto=photo ES),
    # 'Paradoxxx Zero', 'Firemage Dima', 'Lapin Mike' (lapin=rabbit FR) pseudonyms,
    # acronym surnames 'Nmtm'/'Icsc', and the OCA translation bot 'transbot'
    'foto','paradox','paradoxxx','firemage','lapin','nmtm','icsc','zero','transbot',
    # bank #17 (Aug 20): OCA l10n-* junk — company/role names used as git-author
    # first/last ('Odooexperts Visioncode', 'Solomon Workspace', 'Usdoo Wedoo',
    # 'Entrepreneur Aj', 'Haidd Uit')
    'visioncode','odooexperts','workspace','wedoo','usdoo','haidd','entrepreneur',
    # bank #20 (Aug 21): pseudonym/role-word surnames from OCA verticals —
    # 'Funkyapes Bees', 'Aqrashu Asus/Micro', 'Vauxoo Server' (instancia),
    # 'Trolka Olug' (OLUG acronym), 'Eng Eslam' (engineer title)
    'funkyapes','aqrashu','instancia','trolka','olug','bees','server','eng','socks',
    # bank #26 (Aug 22): pseudo/dev-handle + consonant-only-4char + country-name surnames
    # from restaurant/POS/accounting repos — 'Ameenahsan Blvk' (blvk = stylized "black",
    # 4-char consonant-only, no vowel), 'Arcanedev Maroc' (arcanedev = Laravel dev handle,
    # maroc = Morocco FR), 'Beckmann Timo' (DE lastname.firstname local-part order swap).
    'blvk','arcanedev','maroc',
    # bank #29 (Aug 24): English-noun surnames from provider-domain dot-split
    # ('Dfernandez Parking' <- dfernandez.parking@gmail.com)
    'parking'}

# TLD-like segments that must never be a name part from email local-part splitting
TLD_SEGS = {'com','net','org','io','co','dev','app','ai','me','info','biz','tech','xyz',
    'online','site','work','email','mail','blog','news','media','shop','store','web','page',
    'pro','xyz','live','cloud','digital','space','design','studio','agency','group','ltd',
    'inc','llc','corp','edu','gov','mil','eu','uk','us','ca','de','fr','au','nz','in','jp',
    'ch','nl','se','no','dk','fi','es','it','pt','pl','ru','ua','cz','at','be','ie'}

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
    'anton','justin','amber','harry','pablo','davide','gabriel','vanny','clay','peter','huzaifa',
    'ilya','ilya','zak','jung','lee','mo','omar','raj','nikhil','rahul','amit','vikram'}

# Lines whose first token is a label, not a name
LABEL_PREFIXES = {'seeking','interested','interests','location','remote','willing','available',
    'looking','contact','email','socials','linkedin','github','twitter','website','about',
    'based','currently','previously','former','worked','working','ex','hello','hi','hey',
    'happy','open','skills','stack','experience','experiences','focus','focused','building',
    'founder','cofounder','co','ceo','cto','cfo','president','vp','engineer','developer',
    'consultant','freelance','freelancer','passionate','love','interested','specialize',
    'specializing','background','resume','cv','portfolio','technologies','tools','languages'}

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
    if len(f) > 15 or len(l) > 20:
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
    # consonant-only 2-3 char surnames are initials/abbreviations (Kv, Mv, Svm)
    if len(l) in (2, 3) and not any(c in 'aeiouy' for c in ll):
        return False
    return True

def name_from_about(about):
    if not about:
        return None
    text = HTML_TAG.sub(' ', about)
    text = text.replace('&#x2F;','/').replace('&#x27;',"'").replace('&amp;','&')
    # Strip accents so Şentürk -> Senturk (prevents "Rk"-style corruption when regex drops non-ASCII)
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if '@' in line or 'http' in line.lower() or '/' in line:
            continue
        line = re.split(r'\s*(?:email|Email|E:|contact|Contact|reach|at)\b', line)[0].strip()
        words = re.findall(r"[A-Za-z][A-Za-z.'\-]+", line)
        if not words:
            continue
        # skip label lines
        if words[0].lower() in LABEL_PREFIXES:
            continue
        # drop trailing colon-attached labels and known junk words
        words = [w for w in words if w.lower() not in JUNK_WORDS]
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
    local, domain = email.split('@')
    local = local.split('+')[0].lower()
    if local.split('.')[0] in ROLE_PREFIXES or local.split('_')[0] in ROLE_PREFIXES:
        return None
    for sep in ['.', '_']:
        parts = [p for p in local.split(sep) if p.isalpha() and len(p) >= 2]
        if len(parts) >= 2:
            # reject TLD-like last segment
            if parts[-1] in TLD_SEGS:
                continue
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
    # literal placeholder local parts on generic domains (bank #9: user@user.com)
    if local_l in {'user','test','testuser','user1','admin','foo'} and domain_l in {'user.com','test.com','example.com','email.com'}:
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
    if 'hn' in base.split('.')[-1] and base.endswith(('.hn','hn')):
        return False
    if len(base) < 2:
        return False
    # throwaway signals: year digits in local part
    if re.search(r'20\d\d', base):
        return False
    if domain_l.endswith('.edu') or domain_l.endswith('.gov') or domain_l.endswith('.mil'):
        return False
    if domain_l.endswith('.ac.uk') or domain_l.endswith('.edu.au'):
        return False
    # Extended education-domain block (Aug 14 cron #6): foreign academic 2LDs and
    # university host patterns that slipped through — .ac.in, .edu.mm, edu.<host>.<cc>
    if domain_l.endswith('.ac.in') or domain_l.endswith('.ac.nz'):
        return False
    if '.edu.' in domain_l or domain_l.startswith('edu.') or domain_l.endswith('.edu.'):
        return False
    # Government domains (Aug 20 bank #18): Spanish/Portuguese/French government
    # use `.gob.<cc>` / `.gov.<cc>` / `.gouv.<cc>` (msp.gob.ec, minsa.gob.pe,
    # foo.gov.br, foo.gouv.fr) — government employees, not business owners.
    if '.gob.' in domain_l or '.gouv.' in domain_l or '.gov.' in domain_l:
        return False
    # Known university hostnames without an .edu/.ac TLD (Aug 14 cron #6): UBC's
    # department subdomains (cs.ubc.ca) have no .edu and slipped through.
    if domain_l == 'ubc.ca' or domain_l.endswith('.ubc.ca'):
        return False
    # unreachable local/intranet domains (Aug 13 cron #4). Extended Aug 26 bank #46:
    # `.internet` is NOT an IANA TLD — internal lab networks use it as a fake TLD
    # (aparriel.mrc.cossi.internet — COSSI/CNRS lab hostname), unreachable.
    if domain_l.endswith(('.local', '.lan', '.internal', '.home', '.corp', '.intranet',
                          '.localdomain', '.fritz.box', '.internet')):
        return False
    # intranet-hostname git configs (Aug 26 bank #45 follow-up): committer set a
    # laptop hostname as email (fjo@t480.intra.ogris.net — ThinkPad t480 +
    # .intra. internal subdomain). Block any '.intra.' segment.
    if '.intra.' in domain_l or '.int.' in domain_l:
        return False
    # CI/bot domains — never a personal address
    if domain_l == 'github.com' or domain_l.endswith('.github.com') or domain_l == 'gitlab.com':
        return False
    # Corporate-internal laptop/roam hostnames (Aug 24 cron #8 bank #36):
    # adiamondstein@adiamondstein-macbookpro.roam.corp.google.com — a Google
    # employee's laptop git config, NOT a business-owner email. Block any
    # `.corp.` segment (corporate internal) and any `.google.com` subdomain.
    if '.corp.' in domain_l or domain_l.endswith('.google.com'):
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
    # Full-table SELECT lower(email) times out on 7M+ rows. The per-candidate
    # indexed check (WHERE lower(email)=... LIMIT 1) inside insert() is the
    # authoritative dedup — return empty here and let insert() gate.
    return set()

def insert(first, last, email, tag):
    out,_,rc = pg(f"SELECT 1 FROM people.emails WHERE lower(email)='{email.lower().replace(chr(39),chr(39)*2)}' LIMIT 1;")
    if out.strip():
        return None, 'exists'
    fe, le = first.replace("'","''"), last.replace("'","''")
    ee = email.lower().replace("'","''")
    _,_,rc = pg(f"INSERT INTO people.people (first_name,last_name,source,tags,status,created_date) VALUES ('{fe}','{le}','credit-scout',ARRAY['business_credit'],'new',NOW());")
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
    print(f"[*] existing emails in people.emails: {len(existing)}")
    queries = [
        "business credit card", "business line of credit", "business credit for LLC",
        "how to build business credit", "EIN business credit", "net 30 business credit",
        "vendor credit new business", "business credit no personal guarantee",
        "DUNS number business credit", "paydex score", "business credit score",
        "startup business loan", "small business funding", "need business funding",
        "get a business loan", "business working capital", "equipment financing business",
        "invoice factoring", "merchant cash advance", "revenue based financing",
        "SBA loan", "business grant", "seed funding startup", "angel investor business",
        "minority business funding", "veteran business loan", "self employed funding",
        "freelancer business credit", "side business funding", "new LLC funding",
        "looking for investors", "raise capital", "fund my business", "startup line of credit",
        "first business loan", "business credit building", "corporate credit card startup",
    ]
    seen_authors = {}
    for q in queries:
        for tag in ['comment','ask_hn','story']:
            url = ("https://hn.algolia.com/api/v1/search?query=" + urllib.parse.quote(q)
                   + f"&tags={tag}&hitsPerPage=12&numericFilters=created_at_i>1672531200")
            try:
                data = hf(url)
            except Exception as e:
                print(f"[!] query fail {q}/{tag}: {e}")
                continue
            for hit in data.get('hits', []):
                author = hit.get('author')
                if not author:
                    continue
                text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
                c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
                if author not in seen_authors:
                    seen_authors[author] = {'ctx': text[:200], 'c_emails': c_emails, 'q': q}
                else:
                    seen_authors[author]['c_emails'] += c_emails
                    seen_authors[author]['ctx'] = seen_authors[author]['ctx'] or text[:200]
            time.sleep(0.1)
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
        pid, status = insert(first, last, email, info.get('q',''))
        if pid:
            inserted.append((pid, first, last, email, info.get('q','')))
            print(f"  + {first} {last} <{email}> id={pid} [{info.get('q','')}]")
        else:
            skipped += 1
        time.sleep(0.05)
    print(f"\n==== RESULT ====\nInserted: {len(inserted)} | Skipped: {skipped}")
    for pid, first, last, email, q in inserted:
        print(f"  {pid}\t{first} {last}\t{email}\t[{q}]")

if __name__ == '__main__':
    main()
