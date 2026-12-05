#!/usr/bin/env python3
"""Business Credit Scout — Aug 28 cron v3 (minimal fixes).

Keeps v1 working pipeline (9 good inserts) + adds only 3 critical filters:
1. BLOCK placeholder domains (personaldomain.com, etc.)
2. GitHub name MUST be corroborated by email local/domain
3. Reject obvious non-name words from junk names (your, put, initials, robotics, etc.)
"""
import json, re, time, subprocess, urllib.request, urllib.parse, unicodedata

UA = {'User-Agent': 'Mozilla/5.0 (compatible; business-credit-scout/2.3)'}

EMAIL_RE = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')
HTML_TAG = re.compile(r'<[^>]+>')

ROLE_PREFIXES = {'support','info','contact','hello','admin','sales','billing','help',
    'jobs','careers','hr','ceo','cfo','cto','coo','founder','privacy','security',
    'abuse','postmaster','webmaster','hostmaster','news','press','media','team',
    'office','mail','mailbox','noreply','no-reply','notifications','marketing',
    'business','hi','hey','actions','action','bot','automation','github','git','root',
    'comercial','ventas','legal','team'}

PLACEHOLDER_DOMAINS = {
    'personaldomain.com', 'example.com', 'test.com', 'user.com', 'email.com',
    'foo.bar', 'bar.baz', 'example.org', 'example.net', 'localhost', 'local',
    'yourdomain.com', 'mydomain.com', 'domain.com', 'website.com', 'site.com',
}

PERSONAL_PROVIDERS = {
    'gmail.com','proton.me','protonmail.com','outlook.com','yahoo.com',
    'hotmail.com','icloud.com','fastmail.com','hey.com','pm.me','aol.com',
    'msn.com','live.com','ymail.com','rocketmail.com','mail.com','inbox.com',
}

BLOCK_DOMAINS = {
    'amd.com','adyen.com','stanford.edu','google.com','microsoft.com','amazon.com',
    'apple.com','meta.com','netflix.com','intel.com','nvidia.com','oracle.com',
    'ibm.com','stjude.org','recycleye.com','ubc.ca','mozmail.com','snap.com',
}

TLD_SEGS = {'com','net','org','io','co','dev','app','ai','me','info','biz','tech','xyz',
    'online','site','work','email','mail','blog','news','media','shop','store','web','page',
    'pro','live','cloud','digital','space','design','studio','agency','group','ltd',
    'inc','llc','corp','edu','gov','mil','eu','uk','us','ca','de','fr','au','nz','in','jp',
    'ch','nl','se','no','dk','fi','es','it','pt','pl','ru','ua','cz','at','be','ie'}

BRAND_WORDS = {
    'media','innovations','solutions','studios','group','labs','digital','creative',
    'design','studio','agency','company','technologies','systems','services','ventures',
    'capital','partners','consulting','marketing','productions','software','inc','llc',
    'corp','ltd','co','exchange','cloud','network','international','institute','foundation',
    'holdings','enterprises','academy','center','community','energy','global','page',
    'hardware','products','product','store','shop','supplies','supply','clothing','apparel',
    'foods','farms','builders','construction','logistics','transport','manufacturing',
    'automotive','fitness','wellness','climate','cyber','cybersecurity','works','workshop',
    'collective','house','kitchen','market','mart','coffee','brewing','roasters','distillery',
    'winery','bakery','restaurant','tech','technology','ai','app','io','dev','lab','hub','plus',
    'official','news','magazine','accounting','ceo','cto','finance','fund','funding','credit',
    'legal','feed','openyc','binarysource','priv','no','co','uk','gulbrandsen','polishchuk',
    'personaldomain','yourdomain','mydomain','example','test','user','email','domain',
    'website','site','localhost','foo','bar','baz',
}

JUNK_WORDS = {
    'languages','php','ruby','java','javascript','golang','rust','sql',
    'silent','partner','factory','reboot','fail','more','golden','abc','north','creao',
    'kyle','neon','taking','run','block','blocks','crafted','works','eminent','went',
    'greenie','beans','sage','cookinghelp','prime','venture','enthusiast','shiv','cat',
    'manage','address','tpm','ntt','ask','car','wagner','steven','yuriy','aryya','brandon',
    'language','dev','developer','coder','programmer','founder','engineer','designer',
    'consultant','freelance','freelancer','freelancing','agency','company','startup',
    'business','credit','loan','funding','money','capital','accounting','marketing',
    'sales','support','info','contact','hello','hi','hey','seeking','interested',
    'interests','location','remote','willing','available','looking','guru','fan',
    'expert','specialist','generalist','currently','previously','former','worked',
    'based','react','node','typescript','swift','kotlin','golang','rust','crypto',
    'blockchain','ai','web','mobile','data','cloud','devops','design','product',
    'growth','fullstack','full','stack','back','end','front','backend','frontend',
    'senior','junior','lead','staff','principal','manager','director','head','vp',
    'hacker','maker','creator','first','last','name','user','email','test','example',
    'sample','placeholder','dotdot','dotcom','nobody','someone','anyone','anonymous',
    'username','talent','jobsites','jobsite','external','notches','hoses','hackernews',
    'thrive','th','quot','liar','formerly','grabbag','ogg','countify','engineering',
    'properties','frameworks','django','via','phone','text','discord','forth','then',
    'mobilapp','finswim','everything','loving','badtuple','sarl','care','humble','auto',
    'studium','robot','so','why','bespoke','bookin','issues','daemon','script','scripty',
    'designs','faker','qwert','thought','tky','team','development','society','management',
    'pub','eirl','programmer','prog','root','crab','webkul','laravel','inxenio','tualaweb',
    'koszykarz','toofff','integration','accett','icfr','fixit','articoder',
    'computacionales','slordef','vikamet','minmg','pinky','drink','backtrack','canguro',
    'silenzio','photo','cool','icsm','foto','paradox','paradoxxx','firemage','lapin',
    'nmtm','icsc','zero','transbot','visioncode','odooexperts','workspace','wedoo',
    'usdoo','haidd','entrepreneur','funkyapes','aqrashu','instancia','trolka','olug',
    'bees','server','eng','socks','blvk','arcanedev','maroc','parking',
    'recovering','traditional','hand','coder','web','developer','from','area',
    'build','things','contribute','open','source','software','engineer',
    # NEW: non-name words that appeared in junk names
    'your','put','initials','elegant','koala','civets','holy','robotics','denmark',
    'embedding','shapes','android','kitkat','personaldomain','androidkitkat',
    # NEW: role/label words from about fields (Aug 28 cycle 2)
    'craftsman','citizen','primary','polyglot','australian','tube','youtube',
    'jon','adiuvat','consulting','languages','language','backend','backend',
    # NEW: more role/label words (Aug 28 cycle 3)
    'side','projects','website','web','app','startup','company','business',
    'entrepreneur','programmer','developer','engineer','designer','consultant',
}

PSEUDONYM = {
    'shining','wizard','mr','mrs','ms','dr','sir','lord','king','queen','dragon',
    'ninja','pirate','zombie','ghost','demon','angel','devil','warlock','master',
    'slayer','hunter','beast','monster','hero','legend','boss','chief','captain',
    'colonel','general','sarge','professor','doctor','the','a','an','and','or',
    'of','in','on','at','to','for',
}

LABEL_PREFIXES = {
    'seeking','interested','interests','location','remote','willing','available',
    'looking','contact','email','socials','linkedin','github','twitter','website',
    'about','based','currently','previously','former','worked','working','ex','hello',
    'hi','hey','happy','open','skills','stack','experience','experiences','focus',
    'focused','building','founder','cofounder','ceo','cto','cfo','president','vp',
    'engineer','developer','consultant','freelance','freelancer','passionate','love',
    'interested','specialize','specializing','background','resume','cv','portfolio',
    'technologies','tools','languages','contact','reach','email','e','email:',
    'your','put','initials',
}

BUSINESS_KEYWORDS = [
    'startup','founder','business','company','funding','credit','loan','entrepreneur',
    'revenue','sba','capital','investor','venture','seed','series','pitch','demo day',
    'incorporation','llc','sole proprietor','freelance','consultant','client',
    'product','saas','app','platform','mvp','beta','launch','bootstrapped','side hustle',
    'passive income','equity','valuation','business credit','line of credit','net 30',
    'vendor credit','duns','paydex','ein','working capital','equipment financing',
    'invoice factoring','mca','revenue based','sba loan','business grant','fund my',
    'raise capital','looking for investors','first business loan','corporate card',
    'small business','self employed','side business','new llc','freelancer business',
]

PHRASES = [
    "my email is", "reach me at", "email me at", "contact me at",
    "ping me at", "shoot me an email", "drop me a line", "happy to chat",
    "drop me an email", "can be reached at", "feel free to email",
]

INTENT_QUERIES = [
    "business credit card", "business line of credit", "business credit for LLC",
    "how to build business credit", "EIN business credit", "net 30 business credit",
    "vendor credit new business", "business credit no personal guarantee",
    "DUNS number business credit", "paydex score", "business credit score",
    "startup business loan", "small business funding", "need business funding",
    "SBA loan", "first business loan", "business credit building",
]


def hf(url, timeout=15):
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def pg(sql, timeout=60):
    p = subprocess.run(
        ['psql', '-h', '/var/run/postgresql', '-U', 'successbrian', '-d', 'people_unified',
         '-t', '-A', '-c', sql],
        capture_output=True, text=True, timeout=timeout)
    return p.stdout.strip(), p.stderr.strip(), p.returncode


def email_exists(email):
    ee = email.lower().replace("'", "''")
    out, _, _ = pg(f"SELECT 1 FROM people.emails WHERE lower(email)='{ee}' LIMIT 1;")
    return bool(out.strip())


def valid_email(email):
    email = email.strip().strip('.').strip(',')
    if not re.fullmatch(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}', email):
        return False
    local, domain = email.split('@')
    local_l = local.lower()
    domain_l = domain.lower()

    # Block placeholder domains
    if domain_l in PLACEHOLDER_DOMAINS:
        return False
    for pd in PLACEHOLDER_DOMAINS:
        if domain_l.endswith('.' + pd):
            return False

    for junk in ['example','exmaple','exmple','test','sample','placeholder',
                 'username','name@','subscribe','unsubscribe','signup','noreply',
                 'no-reply','temporary','temp','mailto','foo','bar','baz',
                 'deadline','variety','billboard']:
        if junk in local_l or junk in domain_l:
            return False
    if domain_l in BLOCK_DOMAINS or domain_l.endswith('.mozmail.com') or domain_l.endswith('.snap.com'):
        return False
    if domain_l.endswith('.edu') or domain_l.endswith('.gov') or domain_l.endswith('.mil'):
        return False
    if domain_l.endswith('.ac.uk') or domain_l.endswith('.edu.au') or domain_l.endswith('.ac.in') or domain_l.endswith('.ac.nz'):
        return False
    if '.edu.' in domain_l or domain_l.startswith('edu.') or domain_l.endswith('.edu.'):
        return False
    if '.gob.' in domain_l or '.gouv.' in domain_l or '.gov.' in domain_l:
        return False
    if domain_l == 'ubc.ca' or domain_l.endswith('.ubc.ca'):
        return False
    if domain_l.endswith(('.local', '.lan', '.internal', '.home', '.corp', '.intranet',
                          '.localdomain', '.fritz.box', '.internet')):
        return False
    if '.intra.' in domain_l or '.int.' in domain_l:
        return False
    if domain_l == 'github.com' or domain_l.endswith('.github.com') or domain_l == 'gitlab.com':
        return False
    if '.corp.' in domain_l or domain_l.endswith('.google.com'):
        return False
    if domain_l in {'amd.com','adyen.com','stanford.edu','google.com','microsoft.com','amazon.com',
                    'apple.com','meta.com','netflix.com','intel.com','nvidia.com','oracle.com','ibm.com',
                    'stjude.org','recycleye.com'}:
        return False
    if local_l in {'user','test','testuser','user1','admin','foo'} and domain_l in {'user.com','test.com','example.com','email.com'}:
        return False
    if len(local_l.split('+')[0]) < 2:
        return False
    if re.search(r'20\d\d', local_l.split('+')[0]):
        return False
    base = local_l.split('+')[0]
    if base in ROLE_PREFIXES or base.split('.')[0] in ROLE_PREFIXES or base.split('_')[0] in ROLE_PREFIXES:
        return False
    if base.startswith('hn') and base.endswith('hn') and len(base) >= 3:
        return False
    return True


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
    if len(f) == 2 and fl not in {'al','jo','fa','li','le','yu','an','is','el','ma','no','so','lu','ka','ra','ta','da','pa','vi','na','sa','mo','bo','ci','di','re','pe','gu','ro','bi','ni','si','ki','ti','li','mi','fi','hi','wi','ki'}:
        return False
    if len(l) == 2 and ll not in {'li','le','an','is','el','ma','no','so','lu','ka','ra','ta','da','pa','vi','na','sa','mo','bo','ci','di','re','pe','gu','ro','bi','ni','si','ki','ti','mi','fi','wi','hi','jo','al','fa','as','us','ad','ed','od','ox','ex','ax','if','of','or','in','on','at','to','be','go','no','so','up','us','em','ha','he','me','we','ye','ah','oh','eh','ih','uh','un','um'}:
        return False
    if len(l) == 3 and ll in {'dev','io','co','ai','org','net','com','edu','gov','mil','app','web','xyz','uk','us','ca','de','fr','au','in','jp','ch','nl','se','no','dk','fi','es','it','pt','pl','ru','ua','cz','at','be','ie'}:
        return False
    if len(l) in (2, 3) and not any(c in 'aeiouy' for c in ll):
        return False
    return True


def strip_emails(text):
    return EMAIL_RE.sub('', text)


def name_from_about(about):
    if not about:
        return None
    text = HTML_TAG.sub('\n', about)  # <p> becomes newline so each section is its own line
    text = text.replace('&#x2F;', '/').replace('\u2019', "'").replace('&', '&')
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Strip leading 'e:' or 'email:' markers BEFORE stripping emails
        line = re.sub(r'^\s*(?:e|email|contact)\s*:\s*', '', line, flags=re.IGNORECASE)
        clean = strip_emails(line)
        clean = clean.replace('e:', '').strip()
        if not clean:
            continue
        # Block lines that are PRIMARILY a URL (start with http or contain only URL-like content)
        if re.match(r'^https?://', clean) or re.match(r'^www\.', clean):
            continue
        # Strip trailing URL fragments like " ... https://github.com/foo"
        clean = re.sub(r'\s*https?://\S+\s*$', '', clean).strip()
        if not clean:
            continue
        clean = re.split(r'\s*(?:email|Email|E:|contact|Contact|reach|at|Reach|Contact:)\b', clean)[0].strip()
        words = re.findall(r"[A-Za-z][A-Za-z.'\-]+", clean)
        if not words:
            continue
        if words[0].lower() in LABEL_PREFIXES:
            continue
        # Drop label-prefix-starting words (e.g. "Entrepreneur, Programmer living in X")
        # AND drop known junk words
        words = [w for w in words if w.lower() not in LABEL_PREFIXES and w.lower() not in JUNK_WORDS]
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
    """Extract name from email local part. Accept single-word local if it's a common first name."""
    local, domain = email.split('@')
    local = local.split('+')[0].lower()
    if local.split('.')[0] in ROLE_PREFIXES or local.split('_')[0] in ROLE_PREFIXES:
        return None
    if any(c.isdigit() for c in local):
        return None
    if len(local) < 2:
        return None
    # Try split first
    for sep in ['.', '_', '-']:
        parts = [p for p in local.split(sep) if p.isalpha() and len(p) >= 2]
        if len(parts) >= 2:
            if parts[-1] in TLD_SEGS:
                continue
            first, last = parts[0], parts[-1]
            if valid_person_name(first, last):
                return first.capitalize(), last.capitalize()
    # Single-word local: accept if it's a common first name and domain provides surname
    if local.isalpha() and len(local) >= 3:
        common = {'mike','michael','john','david','james','robert','daniel','paul','mark',
                  'steve','steven','andrew','kevin','brian','jason','matthew','ryan','scott',
                  'eric','tom','thomas','peter','richard','william','joseph','charles','george',
                  'edward','frank','henry','sam','samuel','alex','ben','benjamin','greg',
                  'gregory','nick','nicholas','jon','jonathan','josh','joshua','adam','alan',
                  'patrick','jeff','jeffrey','tim','timothy','tony','anthony','jim','bob',
                  'joe','jack','jacob','max','ian','simon','phil','rick','alexander',
                  'lawrence','stephen','martin','nathaniel','sebastian','ted','ed','ken',
                  'neil','craig','rob','curt','guy','dean','ross','andy','shaun','bill',
                  'fred','carl','doug','ray','larry','bruce','dan','matt','nathan',
                  'aaron','kyle','justin','brandon','sean','ethan','zach','cody','dustin',
                  'travis','gabe','jimmy','tommy','jeremy','victor','eugene','al','jo',
                  'dave','anton','amber','pablo','davide','gabriel','zak','jung','lee',
                  'mo','omar','raj','nikhil','rahul','amit','vikram','chris','jose',
                  'sarah','jennifer','jessica','lisa','emily','amanda','ashley','michelle',
                  'laura','emily','olivia','sophia','ava','mia','isabella','charlotte',
                  'amelia','harper','evelyn','abigail','elizabeth'}
        if local in common:
            # Derive surname from domain (e.g. mike@hydraulic.dev -> surname from domain)
            domain_l = domain.lower()
            for pd in PLACEHOLDER_DOMAINS:
                if domain_l == pd or domain_l.endswith('.' + pd):
                    return None
            if domain_l in PERSONAL_PROVIDERS or domain_l in BLOCK_DOMAINS:
                return None
            parts = domain_l.split('.')
            for i in range(len(parts) - 1, -1, -1):
                candidate = parts[i]
                if _looks_like_name_part(candidate):
                    return (local.capitalize(), candidate.capitalize())
    return None


def _looks_like_name_part(word):
    """Check if a word could be a first or last name (lenient)."""
    if not word or len(word) < 2:
        return False
    w = word.lower()
    if w in BRAND_WORDS or w in JUNK_WORDS or w in PSEUDONYM or w in TLD_SEGS:
        return False
    if not word.isalpha():
        return False
    if len(word) > 20:
        return False
    return True


def name_from_domain(email):
    local, domain = email.split('@')
    domain_l = domain.lower()
    if domain_l in PERSONAL_PROVIDERS or domain_l in BLOCK_DOMAINS:
        return None
    for pd in PLACEHOLDER_DOMAINS:
        if domain_l == pd or domain_l.endswith('.' + pd):
            return None
    parts = domain_l.split('.')
    for i in range(len(parts) - 1, -1, -1):
        candidate = parts[i]
        if _looks_like_name_part(candidate):
            return ('FromDomain', candidate.capitalize())
    return None


def github_name_lookup(hn_username, email):
    if not hn_username or len(hn_username) < 2:
        return None
    # Reject placeholder emails outright
    local, domain = email.lower().split('@')
    if domain in PLACEHOLDER_DOMAINS:
        return None
    for pd in PLACEHOLDER_DOMAINS:
        if domain.endswith('.' + pd):
            return None
    try:
        prof = hf(f'https://api.github.com/users/{urllib.parse.quote(hn_username)}', timeout=10)
        name = (prof or {}).get('name') or ''
        blog = (prof or {}).get('blog') or ''
        if not name:
            return None
        parts = name.strip().split()
        if len(parts) < 2:
            return None
        first, last = parts[0], parts[-1]
        if not valid_person_name(first, last):
            return None

        # CORROBORATE: email local part or domain must contain name components
        local, domain = email.lower().split('@')
        if (first.lower() in local or last.lower() in local or
            first.lower() in domain or last.lower() in domain):
            return first, last

        if blog:
            blog_clean = blog.replace('https://', '').replace('http://', '').replace('www.', '')
            if first.lower() in blog_clean or last.lower() in blog_clean:
                return first, last

        return None  # GitHub name not corroborated by email
    except Exception:
        return None


def pick_email(about, comment_emails):
    """Prefer about-field email; fall back to comment emails (v1 behavior)."""
    about_emails = []
    if about:
        for e in EMAIL_RE.findall(HTML_TAG.sub(' ', about)):
            if valid_email(e):
                about_emails.append(e.lower())

    comment_emails = [e.lower() for e in comment_emails if valid_email(e)]

    # If profile has email, use it; else use best comment email
    if about_emails:
        return about_emails[0]

    def score(e):
        local, dom = e.split('@')
        s = 0
        if dom in PERSONAL_PROVIDERS:
            s += 1
        if local.split('+')[0] not in ROLE_PREFIXES:
            s += 1
        if '.' in local or '_' in local:
            s += 1
        if dom.endswith('.io') or dom.endswith('.co') or dom.endswith('.ai'):
            s += 0.5
        return s

    if not comment_emails:
        return None
    return sorted(set(comment_emails), key=score, reverse=True)[0]


def has_business_context(author, about, comment_text, source):
    combined = (about or '') + ' ' + (comment_text or '')
    combined_l = combined.lower()
    if any(kw in combined_l for kw in BUSINESS_KEYWORDS):
        return True
    if source.startswith('intent:'):
        return True
    return False


def insert(first, last, email, query_tag):
    ee = email.lower().replace("'", "''")
    if email_exists(ee):
        return None, 'exists'
    fe, le = first.replace("'", "''"), last.replace("'", "''")
    notes_tag = query_tag[:40].replace("'", "''") if query_tag else ''
    _, _, rc = pg(
        f"INSERT INTO people.people (first_name,last_name,source,tags,status,created_date,occupation) "
        f"VALUES ('{fe}','{le}','credit-scout',ARRAY['business_credit','entrepreneur'], "
        f"'new',NOW(),{repr(notes_tag) if notes_tag else 'NULL'});"
    )
    if rc != 0:
        return None, 'err_insert'
    out, _, rc = pg(
        f"SELECT id FROM people.people WHERE first_name='{fe}' AND last_name='{le}' "
        f"AND source='credit-scout' ORDER BY id DESC LIMIT 1;"
    )
    if not out.strip().isdigit():
        return None, 'err_id'
    pid = int(out.strip())
    _, _, rc = pg(
        f"INSERT INTO people.emails (person_id,email,source) VALUES ({pid},'{ee}','credit-scout') "
        f"ON CONFLICT DO NOTHING;"
    )
    return pid, 'ok'


def main():
    NOW = int(time.time())
    WINDOW = NOW - 30 * 86400  # 30-day window for more volume

    seen_authors = {}

    # Phrase queries — also search STORIES (Show HN / Ask HN posts where founders promote products)
    for phrase in PHRASES:
        for tag in ['comment', 'story']:
            url = ('https://hn.algolia.com/api/v1/search_by_date?query='
                   + urllib.parse.quote(phrase)
                   + f'&tags={tag}&hitsPerPage=100&numericFilters=created_at_i>{WINDOW}')
            try:
                data = hf(url)
            except Exception as e:
                print(f"[!] phrase fail {phrase!r}/{tag}: {e}")
                continue
            for hit in data.get('hits', []):
                author = hit.get('author', '')
                if not author:
                    continue
                text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
                c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
                if author not in seen_authors:
                    seen_authors[author] = {
                        'ctx': text[:300], 'c_emails': c_emails,
                        'source': f'phrase:{phrase}/{tag}', 'full_text': text
                    }
                else:
                    seen_authors[author]['c_emails'] += c_emails
                    if not seen_authors[author].get('full_text'):
                        seen_authors[author]['full_text'] = text
            time.sleep(0.05)
    print(f"[*] Phrase queries: {len(seen_authors)} unique authors")

    # Intent queries
    for q in INTENT_QUERIES:
        for tag in ['comment', 'ask_hn', 'story']:
            url = ('https://hn.algolia.com/api/v1/search?query='
                   + urllib.parse.quote(q)
                   + f'&tags={tag}&hitsPerPage=15&numericFilters=created_at_i>{WINDOW}')
            try:
                data = hf(url)
            except Exception as e:
                print(f"[!] intent fail {q!r}/{tag}: {e}")
                continue
            for hit in data.get('hits', []):
                author = hit.get('author', '')
                if not author:
                    continue
                text = (hit.get('comment_text') or '') + ' ' + (hit.get('story_text') or '')
                c_emails = [e for e in EMAIL_RE.findall(text) if valid_email(e)]
                if author not in seen_authors:
                    seen_authors[author] = {
                        'ctx': text[:300], 'c_emails': c_emails,
                        'source': f'intent:{q}/{tag}', 'full_text': text
                    }
                else:
                    seen_authors[author]['c_emails'] += c_emails
                    if not seen_authors[author].get('full_text'):
                        seen_authors[author]['full_text'] = text
            time.sleep(0.05)
    print(f"[*] Combined queries: {len(seen_authors)} unique authors")

    inserted = []
    skipped = 0
    skipped_reasons = {'no_profile': 0, 'no_email': 0, 'no_name': 0, 'exists': 0,
                       'no_biz_ctx': 0, 'low_confidence': 0, 'gh_mismatch': 0}

    for author, info in sorted(seen_authors.items()):
        try:
            prof = hf(f'https://hacker-news.firebaseio.com/v0/user/{author}.json')
        except Exception:
            skipped_reasons['no_profile'] += 1
            skipped += 1
            continue

        about = (prof or {}).get('about') or ''

        if not has_business_context(author, about, info.get('full_text', ''), info.get('source', '')):
            skipped_reasons['no_biz_ctx'] += 1
            skipped += 1
            continue

        email = pick_email(about, info.get('c_emails', []))
        if not email:
            skipped_reasons['no_email'] += 1
            skipped += 1
            continue

        name = name_from_about(about)
        if not name:
            name = name_from_email_local(email)
        if not name:
            name = name_from_domain(email)
        if not name:
            name = github_name_lookup(author, email)
            if not name:
                skipped_reasons['gh_mismatch'] += 1
        if not name:
            skipped_reasons['no_name'] += 1
            skipped += 1
            continue

        first, last = name

        pid, status = insert(first, last, email, info.get('source', ''))
        if pid:
            inserted.append((pid, first, last, email, info.get('source', '')))
            print(f"  + {first} {last} <{email}> id={pid} [{info.get('source','')}]")
        else:
            skipped_reasons[status] += 1
            skipped += 1
        time.sleep(0.05)

    print(f"\n==== RESULT ====")
    print(f"Inserted: {len(inserted)} | Skipped: {skipped}")
    print(f"Skip breakdown: {skipped_reasons}")
    print()
    for pid, first, last, email, src in inserted:
        print(f"  {pid}\t{first} {last}\t{email}\t[{src}]")

    return inserted


if __name__ == '__main__':
    main()