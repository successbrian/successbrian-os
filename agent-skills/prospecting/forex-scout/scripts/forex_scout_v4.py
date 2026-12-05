#!/usr/bin/env python3
"""Targeted forex scout — search specific terms in earlier 2024 windows,
clone promising repos, extract real trader emails+names, insert to DB."""
import subprocess, json, re, os, sys, time, urllib.parse, unicodedata
from datetime import datetime, timezone

CLONE_DIR = f"/tmp/forex_hunt_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
os.makedirs(CLONE_DIR, exist_ok=True)

# More specific terms that find individual trader repos, not student projects
SPECIFIC_TERMS = [
    'gold-ea', 'xauusd', 'scalping-bot', 'forex-bot', 'metatrader-ea',
    'mql5-ea', 'tradingview', 'expert-advisor', 'scalper', 'mt4-ea',
    'carry-trade', 'order-block', 'ichimoku',
]

# Window log:
# MAR-JUN 2024  → exhausted (39% yield, then binary 0)
# NOV/OCT/SEP-2023 → exhausted
# AUG/JUL-2023 → mined Aug 31 (20 net-new)
# JUN-2023 + MAY-2023 → mined Aug 31 Run 2 (34 net-new)
# APR-2023 + MAR-2023 → mined Aug 31 Run 3 (35 net-new, 111 repos — windows thinning)
# FEB-2023 + JAN-2023 → mined Aug 31 Run 4 (41 net-new, 180 repos processed)
# DEC-2022 + NOV-2022 → mined Aug 31 Run 5 (49 raw → 42 net-new after cleanup, 151 repos)
# OCT-2022 + SEP-2022 → mined Aug 31 Run 6 (37 raw → 32 net-new after cleanup, 149 repos)
# AUG-2022 + JUL-2022 → mined Aug 31 Run 7 (49 raw → 37 net-new after cleanup, 170 repos)
# APR-2022 + MAR-2022 → mined Aug 31 Run 8 (48 raw → 22 net-new after cleanup, 163 repos)
# JUN-2022 + MAY-2022 → mined Aug 31 Run 8 (43 raw → 37 net-new after cleanup, 134 repos)
# FEB-2022 + JAN-2022 → mined Aug 31 Run 9 (51 raw → 43 net-new after cleanup, 159 repos)
# DEC-2021 + NOV-2021 → re-mined Sep 1 Run 11 (15 net-new, 142 repos, ZERO rate-limited — Run 10 under-mine resolved)
# OCT-2021 + SEP-2021 → re-mined Sep 1 Run 12 + re-run (31 net-new, 0 new on re-run — 3 previously rate-limited terms resolved)
# AUG-2021 + JUL-2021 → mined Sep 1 Run 14 (27 net-new after 37 junk cleaned — xau/xaut false-positive cluster)
# JUN-2021 + MAY-2021 → mined Sep 1 Run 15 (39 raw → 28 net-new after 11 junk cleaned — scalper ambiguity + binance/uniswap crypto)
# APR-2021 + MAR-2021 → mined Sep 1 Run 16 (42 raw → 33 net-new after 9 junk cleaned — corporate emails + handle names)
# FEB-2021 + JAN-2021 → mined Sep 1 Run 17 (43 net-new, 107 repos, 0 rate-limited)
# DEC-2020 + NOV-2020 → mined Sep 1 Run 18 (28 raw → 19 clean, 93 repos, 2 rate-limited terms re-checked=0)
# OCT-2020 + SEP-2020 → mined Sep 1 Run 19 (26 raw → 23 net-new, 74 repos; 3 rate-limited terms ichimoku/carry-trade/order-block in OCT-2020 re-checked = 0 viable, all noreply/handle/non-forex)
# NOV-2019 + OCT-2019 → mined Sep 1 Run 20 (18 raw → 16 net-new after 2 corporate removed, 45 repos; 2 rate-limited terms metatrader-ea/mql5-ea in OCT-2019 re-checked = 0 new)
# SEP-2019 + AUG-2019 → mined Sep 1 Run 21 (18 raw → 16 net-new after 2 removed, 47 repos; 0 rate-limited; corporate 'Lunar Assets' + dup 'Rafael Far' removed)
# JUL-2019 + JUN-2019 → mined Sep 1 Run 22 (12 net-new, 43 repos, 0 rate-limited)
# MAY-2019 + APR-2019 → mined Sep 2 Run 1 (16 net-new, 45 repos, 0 rate-limited)
# MAR-2019 + FEB-2019 → mined Sep 2 Run 2 (0 net-new, 26 repos, 0 rate-limited — EXHAUSTED)
# JAN-2019 + DEC-2018 → mined Sep 2 Run 2 (9 net-new, 39 repos, 3 rate-limited terms re-checked=0 viable)
# NOV-2018 + OCT-2018 → mined Sep 2 Run 3 (11 net-new → 6 clean after 5 junk removed; 35 repos, 6 rate-limited terms re-checked=0 viable)
# SEP-2018 + AUG-2018 → mined Sep 2 Run 4 (15 raw → 7 clean after 8 junk/dup removed; 37 repos, 0 rate-limited)
# JUL-2018 + JUN-2018 → mined Sep 2 Run 5 (12 raw → 10 clean after 2 junk removed — corporate @verve-inc.jp + crypto bitso; 38 repos, 1 rate-limited term forex-bot re-checked=0 viable)
# MAY-2018 + APR-2018 → mined Sep 2 Run 6 (15 raw → 11 clean after 4 junk removed — angular-cli bot, @cloupack.jp corporate, .markhome fake-TLD localhost, webmailexec name/email mismatch; 39 repos, 1 rate-limited term ichimoku re-checked=0 viable)
# NEXT: MAR-2018 + FEB-2018
WINDOWS = [
    ("2018-03-01..2018-03-31", "MAR-2018"),
    ("2018-02-01..2018-02-28", "FEB-2018"),
]

FOREX_TERMS = SPECIFIC_TERMS

KEEP_REGEX = re.compile(
    r'forex|fx|mt4|mt5|mql4|mql5|metatrader|xauusd|xau|gold-ea|gold-trading|gold-scalper|'
    r'gold-bot|eurusd|gbpusd|usdjpy|scalper|scalping|expert-advisor|cTrader|prop-firm|'
    r'smart-money|order-block|ichimoku|elliott-wave|pips|carry-trade|hedging-fx|tradingview', re.I
)
REJECT_REGEX = re.compile(
    r'board-game|chess|monopoly|jira|safe-chain|security|vulnerability|antigravity|'
    r'smart-home|portfolio|stock|equity|crypto|bitcoin|ethereum|polymarket|web-scraping|'
    r'svelte|react|nextjs|fastapi|django|firebase|supabase|kubernetes|terraform|docker|aws|gcp|'
    r'ml-pipeline|data-pipeline|obituary|genealogy|excel|csv|tabular|nlp|llm|fine-tun|'
    r'face-recog|object-detect|classifier|regression|cluster|microservice|'
    r'xauth|libxau|xautolock|xautomation|xaudio|xaut|xaur|xaub|xaup|xauh|xaun|'
    r'binance|uniswap|bybit|coinbase|ftx|kraken|poloniex|bitso', re.I
)

# Ambiguous-term guard (Sep 1 2026 Run 15): the 'scalper' term matches retail/ticket/game/
# ecommerce scalping repos that are NOT forex. If the only KEEP hit is a scalp-family word AND
# the context is clearly non-trading (tickets, retail deals, games, reservations, ecommerce),
# reject. Crypto-exclusive repos (binance/uniswap) are handled in REJECT_REGEX above.
SCALPER_NONFOREX_REJECT = re.compile(
    r'ticket|currys|bestbuy|best-buy|mapleranking|maplestory|product|concert|reservation|'
    r'yelp|omnivox|schedule|flashloan|gpu|ps5|xbox|sneaker|shoes|retail|'
    r'gis|web-scalp|de-scalp|de-scaler|decaler|no-scalper', re.I
)

JUNK_EMAIL_PATTERNS = [
    r'noreply@', r'support@', r'info@', r'admin@', r'contact@', r'sales@',
    r'webmaster@', r'hello@', r'team@', r'bot@', r'example@',
    r'develop@',  # role email (develop@lumtu.de slipped Aug 31 Run 8)
    r'dev@',  # role email (dev@phil.world slipped Sep 2 Run 1)
    r'office@',  # role email (office@dnilabs.com slipped Aug 31 Run 9)
    r'bots@',  # role email (bots@boppleton.com slipped Sep 1 Run 21)
    r'@.*\.local', r'@bot\.', r'@forge\.mql5\.io', r'@users\.noreply\.github\.com',
    r'@replit\.com', r'@anthropic\.com', r'@privaterelay\.appleid\.com',
    r'@cursor\.com', r'@github-actions', r'@sentry', r'@wixpress', r'@users\.noreply\.replit\.com',
    r'rambler\.ru', r'@passmail\.com', r'@trading\.local', r'@container',
    r'xaunjt', r'xaupzr', r'xauiij', r'xauyac', r'xauvwl',
    # Corporate/brand employee emails - not individual traders
    r'@tradingview\.com', r'@binance\.com', r'@alibaba\.com', r'@juliadocs\.github\.io',
    r'@seagate\.com', r'@iondv\.com', r'@eztechmedia\.com',  # corporate emails (Aug 31 Run 6)
    r'@fx168group\.com', r'@w3\.org', r'@starsgroup\.com', r'@amazon\.com', r'@comarch\.com',  # corporate (Aug 31 Run 8)
    r'@openfin\.co', r'@paradise-soft\.com\.tw', r'@gecko\.rent', r'@securekey\.com',  # corporate (Aug 31 Run 8)
    r'\[',  # bracketed/malformed emails from commit parsing
    r'^\d{5,}@qq\.com$', r'^[a-z]{1,2}@',
    r'notname', r'noname', r'example', r'test123', r'asdf', r'qwer', r'businessmail',
    r'gmai\.com', r'gmmail\.com', r'gamil\.com',  # typo domains only, NOT gmail.com
    r'^[a-z]+[0-9]{3,}',  # Alpha+numeric handle burners at local-part start
    r'^[a-z][0-9]',  # Interleaved handle emails (a1b2c3@)
    r'\.internal$',  # AWS/Cloud internal domains
    r'root@localhost',  # localhost junk
    r'\.com\.com$',  # Double-domain typo
    # Cloud/VPS defaults
    r'vps\.', r'^ubuntu@',
    r'^[0-9]',  # local parts starting with digits
    r'^[a-z]{10,}[0-9]{2,3}@',  # long no-separator handle + 2-digit suffix
    r'\.home$', r'\.lan$',  # local-network hostnames
    r'\.local$', r'\.internal',
    # Corporate/OSS-maintainer emails (Sep 1 Run 14, AUG/JUL-2021 windows)
    r'@ibm\.com', r'@redhat\.com', r'@suse\.com', r'@intuit\.com', r'@arturia\.com',
    r'@armory\.com', r'@wavebridgelabs\.com', r'@hellocld\.com', r'@marsworks\.com',
    r'@greenfield-br\.com', r'@openet\.com', r'@dotcomintl\.com', r'@mentormate\.com',
    r'@dronecode\.org\.uk', r'@netbsd\.org', r'@freebsd\.org', r'@linux-m68k\.org',
    r'@mandriva\.org', r'@reinform\.de', r'@student\.codam\.nl',
    r'@intel\.com', r'@dish\.com', r'@spglobal\.com', r'@netsuite\.com', r'@miyatsu\.vn',  # corporate (Sep 1 Run 16)
    r'@somotsoftvn\.com', r'@saic\.com', r'@ebi\.ac\.uk', r'@get-it\.us', r'@brokerchooser\.com',  # corporate/institutional (Sep 1 Run 18)
    r'@agrometrics\.com', r'@tintash\.com', r'@gwave\.io', r'@puzzle\.ch', r'@eightfour\.de', r'@monsanto\.com',  # corporate employee domains (Sep 1 Run 19)
    r'@[a-z0-9]+$',  # single-label domain, no TLD (jean.pougetoux@dl151219k — Sep 1 Run 16)
    r'@alpaca\.markets', r'@mgm-tp\.com',  # corporate (Sep 1 Run 20 — alpaca.markets founder, mgm-tp.com broker)
    r'@lunardigitalassets\.com', r'@uci\.edu',  # corporate/company email (Sep 1 Run 21 — 'Lunar Digital Assets' company author)
    r'@blockheaders\.com', r'51fanli\.com', r'@pelotoncycle\.com', r'@sigma\.co\.id', r'@alibaba-inc\.com',  # corporate (Sep 2 Run 4)
    r'@verve-inc\.jp',  # corporate (Sep 2 Run 5)
    r'@angular\.io', r'@cloupack\.jp', r'\.markhome$',  # bot/corporate/fake-TLD localhost (Sep 2 Run 6)
]

SKIP_FIRST_NAMES = {
    'no', 'reply', 'cyber', 'email', 'fgcompany', 'digitima',
    'wiseman228', 'nguyendoanphong', 'soham', 'robert', 'avend',
    'devnova', 'new', 'samemon', 'ze', 'management',
    'loopingfx', 'nutchatgpt', 'jousample', 'mr',
    'liteboho', 'brickstype', 'sahibnoor', 'andr', 'ceyx', 'dev', 'ahmet',
    'aka', 'vikaspatel', 'web', 'space', 'codes', 'qwenlm',
    'documenter', 'justalike', 'matthias', 'warhammer', 'scrwdrv',
    'business',  # "Im Business" — handle-adopted-as-name (Aug 31 run)
    'everyone', 'brilight', 'neko', 'kme', 'ormraat',  # handle-derived first names (Aug 31 run)
    'tradingview', 'softech', 'fx',  # brand/company first names (Aug 31 Run 3)
    'mail', 'herklos', 'amysoj', 'lucem', 'lazy', 'lamdt', 'dmt',  # handle/common-word first names (Aug 31 Run 5, DEC/NOV-2022 windows)
    'info', 'coder', 'intelligent', 'dariansteyn', 'deepakkurmi', 'too', 'stramaz',  # handle/prefix first names (Aug 31 Run 7, AUG/JUL-2022 windows)
    'tershixia', 'solitarior', 'leb', 'ch',  # handle-derived first names (Aug 31 Run 7)
    'nigga', 'finance', 'olzy', 'devmood', 'polux', 'cerebrux',  # offensive/handle/company first names (Aug 31 Run 8)
    'ppratik', 'karthu', 'sh', 'dni', 'af',  # fragment/handle first names (Aug 31 Run 9: Ppratik Cr, Karthu Karthu, Sh Es, Dni Khr, Af Escobar)
    'desktop', 'domo',  # Windows hostname + slang placeholder (Aug 31 Run 10: 'Desktop Kalvin', 'Domo Arigato')
    'trading', 'smiltnieks', 'mujoko', 'anvar', 'dr', 'davidazzi', 'azurekn', 'engelbert',  # handle/title/fragment first names (Sep 1 Run 14)
    'ta',  # reversed-name fragment (Sep 1 Run 16: ta.danial@gmail.com → 'Ta Danial')
    'nh', 'ingf', 'qhuy',  # fragment/mangled first names (Sep 1 Run 17: 'Nh Dinh', 'Ingf Ivan', 'Qhuy Phm')
    'lunar', 'fer',  # company/author-name + mangled first names (Sep 1 Run 21: 'Lunar Digital Assets' company, 'Fer Maiajr' from fer.maiajr@)
    'it', 'am', 'data', 'quant',  # phrase/handle first names (Sep 2 Run 3: 'It Alex' from "It's only Alex", 'Am Exp' from am.businessmail.exp@)
}

SKIP_LAST_NAMES = {
    'pf', 'anda', 'developer', 'in', 'reply', 'it',
    'satan2', 'savadi27', 'tidball1', '2006', 'id', 'nigeria',
    'fx', 'ps', 'boss', 'uclan', 'maars', 'gif', 'example',
    'maseli', 'type', 'singh', 'wmarin', 'trading', 'israelbede', 'lu',
    'mince', 'jdp', 'chef', 'invader', 'traders', 'intl',
    'trade', 'develop', 'atendimento', 'dam', 'nd',
    'algo', 'prog', 'bc', 'nh', 'pte', 'logically', 'shiner', 'algodev',  # handle/company suffixes (Aug 31 run)
    'series', 'financegroup', 'army',  # handle/company suffixes (Aug 31 Run 3)
    'dev', 'me', 'geek', 'leliel', 'anb', 'jithisha', 'lhs',  # common-word/handle surnames (Aug 31 Run 5, DEC/NOV-2022 windows)
    'ninja', 'pinscher',  # handle-derived names (Aug 31 Run 6: 'Pinscher Ninja')
    'team', 'gp', 'design', 'emoment', 'margin', 'com', 'hwc', 'torre',  # team/company/handle surnames (Aug 31 Run 7: 'Leb Team', 'Intelligent Gp', etc.)
    'labs', 'innovation', 'nchez', 'ski', 'tw', 'hi', 'point', 'gr',  # fragment/country-code surnames (Aug 31 Run 8)
    'es', 'cr', 'karthu', 'thatsit', 'codes', 'khr',  # fragment/handle surnames (Aug 31 Run 9: Sh Es, Ppratik Cr, Andy Thatsit, Dennis Codes, Dni Khr)
    'kp',  # initials-as-surname fragment (Aug 31 Run 10: 'Kishan Kp' from kishan.sutex.kp@)
    'iii', 'private', 'mri', 'master', 'art', 'personal', 'rez', 'xaut', 'ibm', 'ght',  # suffix/fragment/handle surnames (Sep 1 Run 14)
    'mr', 'one',  # title/handle surnames (Sep 1 Run 16: 'Nguyentranhoan Mr', 'Yasnov One')
    'studio', 'phm', 'yjaden',  # company/fragment/handle surnames (Sep 1 Run 17: 'Goxr Studio', 'Qhuy Phm', 'Wood Yjaden')
    'kh',  # fragment surname (Sep 1 Run 18: 'Phatcharaphon Kh')
    'web', 'work',  # fragment/role surnames (Sep 1 Run 19: 'Suhang Web' suhang_web@, 'Shibisuriya Work' shibisuriya.work@)
    'assets', 'maiajr',  # company + fragment surnames (Sep 1 Run 21: 'Lunar Assets', 'Fer Maiajr' from fer.maiajr@)
    'exp', 'steak', 'rekt', 'wdg', 'projects', 'atari',  # fragment/slang surnames (Sep 2 Run 3: 'Am Exp' from am.businessmail.exp@, 'Liz Steak' joke name)
}

SLANG_FULL_NAMES = {
    ('ben', 'dover'),
    ('matthias', 'mt'), ('justalike', 'ds'), ('warhammer', 'ss'),
    ('scrwdrv', 'tech'), ('documenter', 'jl'), ('codes', 'traders'),
    ('web', 'chef'), ('space', 'invader'), ('qwenlm', 'intl'),
}


def run_cmd(cmd, timeout=120, cwd=None):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           timeout=timeout, cwd=cwd)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)

def search_github(term, window_spec):
    encoded = urllib.parse.quote(f"{term} created:{window_spec}", safe='')
    url = f"https://api.github.com/search/repositories?q={encoded}&per_page=100"
    success, output, _ = run_cmd(f"curl -s '{url}'", timeout=30)
    if not success:
        return []
    try:
        data = json.loads(output)
        if 'message' in data and 'rate' in str(data.get('message','')).lower():
            print(f"  RATE LIMITED on {term}")
            return []
        return data.get('items', [])
    except:
        return []

def is_forex_repo(name, description):
    text = f"{name} {description or ''}".lower()
    if REJECT_REGEX.search(text):
        return False
    if not KEEP_REGEX.search(text):
        return False
    # Ambiguous-term guard: scalp-family word matched but context is non-forex (ticket/retail/game)
    if re.search(r'scalp', text) and SCALPER_NONFOREX_REJECT.search(text):
        return False
    return True

def extract_authors_and_emails(repo_path):
    success, output, _ = run_cmd(
        "git log --all --format='%an|%ae' --no-merges",
        cwd=repo_path, timeout=60
    )
    if not success:
        return []
    pairs = []
    seen = set()
    for line in output.split('\n'):
        line = line.strip()
        if '|' not in line:
            continue
        an = line.rsplit('|', 1)[0].strip()
        ae = line.rsplit('|', 1)[1].strip().lower()
        key = f"{an}|{ae}"
        if key in seen:
            continue
        seen.add(key)
        if '@' in ae:
            pairs.append((an, ae))
    return pairs

def is_junk_email(email):
    if any(ord(c) > 127 for c in email):
        return True  # non-ASCII chars (smart quotes, CJK) = malformed commit email
    for pat in JUNK_EMAIL_PATTERNS:
        if re.search(pat, email, re.I):
            return True
    return False

def infer_name(author_name, email):
    local = email.split('@')[0]
    if re.match(r'^[a-z]+[0-9]{3,}', local, re.I):
        return None, None
    if re.search(r'[0-9]{3,}$', local):
        return None, None
    if '\\' in author_name:
        author_name = author_name.split('\\')[-1]  # Windows DOMAIN\user -> user only (Aug 31 Run 10)
    author_name = re.sub(r'\([^)]*\)', '', author_name)  # strip parenthetical handle (Sep 1 Run 16: 'Juan Ardissone (micayael)')
    author_name = unicodedata.normalize('NFKD', author_name).encode('ascii', 'ignore').decode()  # accent-normalize (Sep 1 Run 16: Rašetina → Rasetina)
    tokens = re.findall(r'[A-Za-z]+', author_name)
    tokens = [t for t in tokens if len(t) >= 2 and not t.isdigit()]
    if len(tokens) >= 2:
        if any(t[0].isupper() for t in tokens):
            first = tokens[0].title()
            last = tokens[-1].title()
            if (not re.search(r'\d', first) and not re.search(r'\d', last)
                and first.lower() not in SKIP_FIRST_NAMES
                and last.lower() not in SKIP_LAST_NAMES
                and (first.lower(), last.lower()) not in SLANG_FULL_NAMES):
                return first, last
    for sep in ['.', '_', '-']:
        if sep in local:
            parts = local.split(sep)
            clean_parts = []
            for p in parts:
                p_clean = re.sub(r'\d+$', '', p)
                if len(p_clean) >= 2:
                    clean_parts.append(p_clean)
            if len(clean_parts) >= 2:
                first = clean_parts[0].title()
                last = clean_parts[-1].title()
                if (not re.search(r'\d', first) and not re.search(r'\d', last)
                    and first.lower() not in SKIP_FIRST_NAMES
                    and last.lower() not in SKIP_LAST_NAMES):
                    if re.match(r'^[A-Z][a-zA-Z]+$', first) and re.match(r'^[A-Z][a-zA-Z]+$', last):
                        return first, last
    return None, None

def get_user_real_name(username):
    url = f"https://api.github.com/users/{username}"
    success, output, _ = run_cmd(f"curl -s '{url}'", timeout=15)
    if not success:
        return None
    try:
        data = json.loads(output)
        name = data.get('name', '') or ''
        return name if name else None
    except:
        return None

def db_email_exists(email):
    check = f"SELECT 1 FROM people.emails WHERE lower(email) = lower('{email}') LIMIT 1;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
    return bool(s and o.strip())

def insert_prospect(first_name, last_name, email):
    if db_email_exists(email):
        print(f"  DUP (email exists): {email}")
        return False
    check = f"SELECT id FROM people.people WHERE first_name = '{first_name}' AND last_name = '{last_name}' AND source = 'forex-scout' LIMIT 1;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{check}\"")
    if s and o.strip():
        pid = o.strip()
        print(f"  EXISTS (name): {first_name} {last_name} (ID: {pid})")
        # Reuse existing person id — do NOT insert a duplicate person (bug fix Aug 31)
        eins = f"INSERT INTO people.emails (person_id, email, source, email_type, holehe_status, validation_status, cadence_state) VALUES ({pid}, '{email}', 'forex-scout', 'personal', 'invalid', 'pending', 'cold_42d') ON CONFLICT DO NOTHING;"
        run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -c \"{eins}\"")
        return False
    ins = f"INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, created_date) VALUES ('{first_name}', '{last_name}', 'forex-scout', ARRAY['forex','trader'], 'new', '{email}', NOW()) RETURNING id;"
    s, o, _ = run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \"{ins}\"")
    if s and o.strip():
        pid = o.strip().split('\n')[0]
        print(f"    INSERTED: {first_name} {last_name} (ID: {pid}) email={email}")
        eins = f"INSERT INTO people.emails (person_id, email, source, email_type, holehe_status, validation_status, cadence_state) VALUES ({pid}, '{email}', 'forex-scout', 'personal', 'invalid', 'pending', 'cold_42d') ON CONFLICT DO NOTHING;"
        run_cmd(f"psql -h /var/run/postgresql -U successbrian -d people_unified -c \"{eins}\"")
        return True
    else:
        print(f"    FAILED: {first_name} {last_name}")
        return False

def main():
    print(f"=== Targeted Forex Hunt — {len(SPECIFIC_TERMS)} terms x {len(WINDOWS)} windows ===")
    print(f"Clone dir: {CLONE_DIR}")
    all_repos = []
    seen_keys = set()
    for window_spec, window_label in WINDOWS:
        print(f"\n--- Window: {window_label} ({window_spec}) ---")
        for term in SPECIFIC_TERMS:
            items = search_github(term, window_spec)
            print(f"  {term}: {len(items)} repos")
            time.sleep(7)
            for item in items:
                key = f"{item['owner']['login']}/{item['name']}"
                if key not in seen_keys:
                    seen_keys.add(key)
                    desc = item.get('description') or ''
                    if is_forex_repo(item['name'], desc):
                        all_repos.append(item)
    print(f"\nTotal forex repos after pre-filter: {len(all_repos)}")
    all_repos.sort(key=lambda x: x.get('stargazers_count', 0), reverse=True)
    repos = all_repos[:180]
    print(f"Processing {len(repos)} repos (sorted by stars)")
    prospects = 0
    for i, repo in enumerate(repos, 1):
        owner = repo['owner']['login']
        name = repo['name']
        repo_dir = f"{CLONE_DIR}/{owner}_{name}"
        stars = repo.get('stargazers_count', 0)
        print(f"\n[{i}/{len(repos)}] {owner}/{name} (⭐{stars})")
        success, _, err = run_cmd(
            f"git clone --filter=blob:none --no-checkout '{repo['clone_url']}' '{repo_dir}'",
            timeout=120, cwd=CLONE_DIR
        )
        if not success:
            print(f"  Clone FAILED: {err[:80]}")
            continue
        pairs = extract_authors_and_emails(repo_dir)
        clean_pairs = [(an, ae) for an, ae in pairs if not is_junk_email(ae)]
        print(f"  Found {len(pairs)} pairs, {len(clean_pairs)} clean")
        emails_seen = set()
        for author_name, email in clean_pairs:
            if email in emails_seen:
                continue
            emails_seen.add(email)
            if db_email_exists(email):
                continue
            first, last = infer_name(author_name, email)
            if first and last:
                print(f"  -> {first} {last} via {email} (author: '{author_name}')")
                if insert_prospect(first, last, email):
                    prospects += 1
                continue
            if owner == author_name.lower() or owner.lower() in author_name.lower():
                real_name = get_user_real_name(owner)
                if real_name:
                    tokens = [t for t in re.findall(r'[A-Za-z]+', real_name) if len(t) >= 2]
                    if len(tokens) >= 2:
                        first = tokens[0].title()
                        last = tokens[-1].title()
                        if (not re.search(r'\d', first) and not re.search(r'\d', last)
                            and first.lower() not in SKIP_FIRST_NAMES
                            and last.lower() not in SKIP_LAST_NAMES):
                            print(f"  -> {first} {last} via {email} (profile: '{real_name}')")
                            if insert_prospect(first, last, email):
                                prospects += 1
                            time.sleep(1)
        if i % 20 == 0:
            print(f"  --- {i}/{len(repos)} done, {prospects} prospects ---")
    print(f"\n=== DONE: {prospects} new prospects ===")
    run_cmd("""psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
    SELECT p.id, p.first_name, p.last_name, e.email, p.created_date
    FROM people.people p JOIN people.emails e ON p.id = e.person_id
    WHERE p.source = 'forex-scout' ORDER BY p.id DESC LIMIT 15;\"""")
    return prospects

if __name__ == "__main__":
    sys.exit(main())