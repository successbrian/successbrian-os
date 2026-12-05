#!/usr/bin/env python3
"""Stage 2: filter git authors (drop bots/company emails/garbage names), dedupe
against the full people_unified DB, and write net_new.json for the insert stage.

Reads /tmp/blogscout/raw_authors.txt (from clone-extract.py).
Writes /tmp/blogscout/net_new.json (candidates flagged name_dupe/email_dupe).

Filter rules encoded here (accumulated across many sessions):
- BOT_NAME: `[bot]`, standalone `bot`, dependabot/renovate/github-actions/copilot/
  swe-agent/weblate, "the gitter badger", "the team", codecov, XSS (`img src`,
  `onerror`, `alert(`).
- BAD_EMAIL: noreply / no-reply / donotreply / notifications@ / weblate. /
  @git.wordpress.org / mailinator / .corp. / .internal / bot CI domains.
- COMPANY_EMAIL: company/role/institutional domains (.edu/.gov/.mil + curated list).
  Add newly-encountered company domains here (e.g. @gatsbyjs.com) each session.
- clean_name: strips control chars, emoji/symbol blocks, `[SSW]` and `(MeNo)`
  suffixes. NOTE: raw-string regexes DO interpret \\x / \\u / \\U escapes in py3.
- is_bad_name: rejects single-word names, <2-char words, all-caps, lowercase-first
  ASCII handles, and caret/angle/backtick artifacts (e.g. literal `^L^ King`).
  Diagnose name artifacts with `xxd`, NOT `cat -A` (both render ^L identically).
"""
import re, json

RAW = "/tmp/blogscout/raw_authors.txt"

BOT_NAME = re.compile(
    r"\[bot\]|\bbot\b|dependabot|renovate|github-actions|copilot|swe-agent|weblate|"
    r"the gitter badger|hosted weblate|\bthe team\b|codecov|img src|onerror|alert\(",
    re.IGNORECASE,
)

BAD_EMAIL = re.compile(
    r"@users\.noreply\.github\.com|noreply|no-reply|donotreply|notifications?@|"
    r"weblate\.|@git\.wordpress\.org|mailinator\.com|\.corp\.|\.internal\b|"
    r"\.default\b|\.localdomain\b|\.local\b|\.home\b|\.lan\b|attlocal|\.cable\.|"
    r"dependabot|renovate|github-actions|copilot|swe-agent",
    re.IGNORECASE,
)

COMPANY_EMAIL = re.compile(
    r"@onmicrosoft\.com|@99cloud\.net|@vercel\.com|@linkedin\.com|@sugarlabs\.org|"
    r"@meilleursagents\.com|@procensus\.com|@cqse\.eu|@holisticon\.de|"
    r"@ironsummitmedia\.com|@dppl\.com|@singular-it\.de|@webpro\.nl|"
    r"@dfkhelper\.com|@shadcn\.com|@gatsbyjs\.com|@redhat\.com|@splunk\.com|"
    r"@automattic\.com|@rtcamp\.com|@alleyinteractive\.com|@spryker\.com|"
    r"@senacor\.com|@wiredot\.com|@foxnet\.fi|"
    r"@neos\.io|@sandstorm\.de|@sandstorm-media\.de|@sitegeist\.de|@flownative\.com|"
    r"@mindscreen\.de|@netlogix\.de|@zwei14\.de|@techniconcept\.ch|@kapelan\.com|"
    r"@punkt\.de|@yeebase\.com|@isinett\.de|@netresearch\.de|@dfau\.de|@d-s-b\.jp|"
    r"@weissheiten\.at|@ongoing\.ch|@bluem\.net|@craftcms\.com|@pixelandtonic\.com|"
    r"@codemonauts\.com|@dantona\.be|@glue\.be|@funko\.com|@connectical\.com|"
    r"@developion\.com|@emico\.nl|@dolphiq\.nl|@lfamachines\.com|@reelworx\.at|"
    r"@tibe\.no|@3by5\.no|@punchbuggy\.com\.au|@union\.co|@neplanet\.com|"
    r"@servusalps\.com|@vividvisions\.com|@syncoda\.nl|@typo3\.org|@typo3\.com|"
    r"@wazum\.com|@ambranet\.de|@devsk\.io|@microstrategy\.com|@lookback\.io|"
    r"@derivco\.co\.za|@grrr\.nl|@tui\.de|@silexlabs\.org|@lundgrenlindqvist\.se|"
    r"@nitsan\.ai|@rostock-ahoi\.de|"
    r"@synology\.com|@fsfe\.org|@thenewdynamic\.com|@genodata\.de|"
    r"@users\.sourceforge\.net|@anonaddy\.me|"
    r"@pge\.com|@esstudio\.nl|@p-m\.si|@freeagent\.com|@sinch\.com|@ibm\.com|"
    r"@linux\.vnet\.ibm\.com|"
    r"@gitbook\.io|@gitbook\.com|@astro\.build|@write\.as|@swmansion\.com|"
    r"@invision\.de|@rockettheme\.com|@getgrav\.org|@gohugo\.io|@cloudflare\.com|"
    r"@mozilla\.com|@canonical\.com|@scaleway\.com|@schneider-electric\.com|@flextype\.org|"
    r"@gnu\.org|@gnome\.org|@igalia\.com|@softwire\.com|@gymglish\.com|@greenbone\.net|"
    r"@wearejust\.com|@wildfish\.com|@succont\.de|@infrabit\.net|@degoya\.de|@mrsenko\.com|"
    r"@uni-bremen\.de|\.ac\.in$|\.ac\.uk$|"
    r"@google\.com|@sap\.com|@ghost\.org|@tryghost\.com|@opensuse\.org|"
    r"\.edu\b|\.gov\b|\.mil\b|@users\.noreply"
    r"|@bytedance\.com|@roserocket\.com|@shopify\.com"
    r"|@ottonova\.de|@yodle\.com",
    re.IGNORECASE,
)

def clean_name(n):
    n = re.sub(r"[\x00-\x1f\x7f]", " ", n)                              # control chars
    n = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]", " ", n)  # emoji/symbol blocks
    n = re.sub(r"\s*\[.*?\]\s*", " ", n).strip()          # strip [SSW] etc
    n = re.sub(r"\s*\(.*?\)\s*", " ", n).strip()          # strip (MeNo) etc
    n = re.sub(r'"([^"]*)"', " ", n)                       # strip "Chief" nickname quotes
    n = re.sub(r"\s+", " ", n).strip()
    return n

def is_bad_name(n):
    if not n:
        return True
    if BOT_NAME.search(n):
        return True
    if "|" in n:
        return True
    # reject caret/angle/backtick artifacts (corrupted git author names)
    if re.search(r"[\^~<>`]", n):
        return True
    # must have a space => first + last
    if " " not in n.strip():
        return True
    words = n.split()
    if len(words) < 2:
        return True
    for w in words:
        if len(w) < 2:
            return True
    # reject all-caps
    if n == n.upper() and any(c.isalpha() for c in n):
        return True
    # reject if first word is lowercase (handle-ish) — allow CJK
    if words[0][0].isalpha() and words[0][0].islower() and words[0].isascii():
        return True
    # reject "a.k.a"/"aka" handle junk (e.g. "Akhil a.k.a Enforcer007")
    if re.search(r"\ba\.?k\.?a\b", n, re.IGNORECASE):
        return True
    # reject single-letter initial words (e.g. "A. Oguzhan Ozdemir" -> first name "A.")
    # NOTE: two-letter nicknames like "BJ" are legitimate and deliberately kept
    for w in words:
        if re.fullmatch(r"[A-Za-z]\.?", w):
            return True
    return False

# parse raw
authors = {}  # name -> set(emails)
repo_of = {}  # name -> set(repos)
cur_repo = None
for line in open(RAW):
    line = line.rstrip("\n")
    if line.startswith("### REPO"):
        cur_repo = line.split(" REPO ")[1].split(" AUTHORS")[0]
        continue
    if not line.strip() or "|" not in line:
        continue
    name, email = line.split("|", 1)
    name = clean_name(name)
    email = email.strip()
    if is_bad_name(name):
        continue
    if BAD_EMAIL.search(email):
        continue
    if COMPANY_EMAIL.search(email):
        continue
    authors.setdefault(name, set()).add(email)
    repo_of.setdefault(name, set()).add(cur_repo)

# choose best email per person: prefer gmail/outlook/protonmail/personal; drop role emails
def email_priority(e):
    p = 0
    low = e.lower()
    if re.search(r"@(gmail|googlemail|outlook|hotmail|live|protonmail|proton\.me|yahoo|icloud|foxmail|163\.com|qq\.com|pm\.me)\.", low):
        p += 100
    if low.startswith(("contact@", "info@", "hello@", "admin@", "support@", "sales@", "team@")):
        p -= 50
    return p

candidates = []
for name, emails in authors.items():
    best = sorted(emails, key=lambda e: -email_priority(e))[0]
    candidates.append((name, best, "|".join(sorted(repo_of[name]))))

candidates.sort(key=lambda x: x[0].lower())

# dedupe against DB (full table — catches dupes from ALL sources, not just blog-scout)
import psycopg2
conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
cur = conn.cursor()

net_new = []
for name, email, repos in candidates:
    parts = name.split(" ", 1)
    first = parts[0]
    last = parts[1] if len(parts) > 1 else ""
    cur.execute(
        "SELECT id FROM people.people WHERE lower(first_name)=lower(%s) AND lower(last_name)=lower(%s) LIMIT 1",
        (first, last))
    nd = cur.fetchone()
    cur.execute("SELECT person_id FROM people.emails WHERE lower(email)=lower(%s) LIMIT 1", (email,))
    ed = cur.fetchone()
    net_new.append({
        "name": name, "first": first, "last": last, "email": email,
        "repos": repos, "name_dupe": bool(nd), "email_dupe": bool(ed),
    })

conn.close()

print(f"TOTAL raw candidates (after name/email filter): {len(candidates)}")
print(f"NET-NEW (no name dup, no email dup): {sum(1 for c in net_new if not c['name_dupe'] and not c['email_dupe'])}")
print()
for c in net_new:
    flag = "NEW" if (not c['name_dupe'] and not c['email_dupe']) else ("NAME_DUP" if c['name_dupe'] else "EMAIL_DUP")
    print(f"[{flag}] {c['first']} {c['last']} | {c['email']} | {c['repos']}")

json.dump(net_new, open("/tmp/blogscout/net_new.json", "w"), indent=2)
print("\nSaved /tmp/blogscout/net_new.json")
