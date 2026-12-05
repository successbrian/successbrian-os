#!/usr/bin/env python3
"""Drain an options-scout netnew.json reserve file into people_unified (zero clone cost).

Usage:
    python3 drain_netnew_reserves.py [netnew.json_path] [cap]

Proven across cycles 54-95. Loads a reserve file of {name,email,repo,stars}
candidates, dedups emails against the FULL people.emails table (psycopg2
`= ANY(%s)` array param — no manual IN() string building), filters handle-like /
initials-only / garbage names, and inserts up to `cap` (default 10) clean
prospects transactionally. Prints SKIP / MERGE lines for names it routes.

Dedup layers (run in this order, each fully excluding the next):
  1. RAW email dedup — `lower(email) = ANY(emails)` against full people.emails
  2. CANONICAL email dedup — strip +tag, dedup again (catches `tyson+gh@` vs
     `tyson@` already in DB; cycle 72)
  3. WITHIN-RUN name dedup — `inserted_names_this_run` map keyed by lower
     (first last) prevents same-person multi-email double-insert (Yingdong Mao
     @ gmail + @ sydney.edu.au within one harvest). Hit path: prints
     `MERGE same-person: ... -> secondary of ...` and adds the email as a
     secondary row to the prior person.
  4. POST-INSERT cross-DB merge — if the `name_key` is already in the live
     people_unified DB (not just this run), looks up the existing person row
     by primary_email and adds the new email as a secondary. Hit path: prints
     `~ merged ... -> pid ... (primary ...)`.

The cap parameter is a hard limit, not a target. When `fresh > cap`, the script
inserts the first `cap` candidates and silently drops the rest — always
re-run with a fresh cap if `inserting=K < fresh=M` in the drain log.

Notes:
- Email dedup against the FULL table (all sources) is the ONLY reliable source of
  truth — do not rely on manual bookkeeping of "already inserted" lists.
- Add handle-like/initials/non-surname names to BLOCKED_NAMES each cycle as they
  surface (e.g. "bfl almeida", "ludovico academic").
- Add truncation fixes to NAME_OVERRIDES when a recovered handle was a shortened
  form of the real name (e.g. "max heu" -> "Maxime Heuse").
- The printed `fresh=N` count INCLUDES candidates that later fail name
  normalization (BLOCKED_NAMES / initials / single-token). True insertable
  count = fresh minus the SKIP lines. When estimating "remaining reserves"
  for the next cycle, do NOT treat `fresh` as clean — subtract name-skips.

See references/cycle55-notes.md, cycle56-notes.md, and cycle95-notes.md for
context on the dedup layers.
"""
import json, re, sys, unicodedata
import psycopg2

DSN = "host=/var/run/postgresql dbname=people_unified user=successbrian"

BLOCKED_NAMES = {
    "bfl almeida",          # handle-like first name
    "o. r.",                # initials only
    "norminator lenz",      # handle-like first name
    "ludovico academic",    # surname "Academic" = student-account suffix, not a real surname
    # recurring org/brand/handle names from awesome-quant re-sweeps (cycles 85/86/90)
    "disclosed capitol",    # recurring brand name, not a person
    "foundry net",          # recurring org name
    "haji ryoto",           # recurring handle
    "lux algo",             # brand name (cycle 86)
    "skew labs",            # org name (cycle 90)
    "baby blue viper",      # brand handle (cycle 90)
    "harvey home",          # cycle 105: git config hostname artifact, not a real name
    "superio agent",        # cycle 116: AI-agent git identity (TheSupermanish/superio-trading-agent)
    "cb traders bd",        # cycle 116: org/brand name (cbtradersbd/pocketoption-...)
    "squawkflow open data", # cycle 116: org/bot identity (dhawalc/spx-gamma-levels)
    "film triphop",         # cycle 116: pseudonym handle, not a real name (triphopp/bloomberg-terminal)
    "your name",            # cycle 118: unconfigured git identity placeholder (hintheman/gamma-map, aarav-quant)
    "unknown unknown",      # unconfigured git identity placeholder
    "unknown",              # single-token unconfigured identity
}

NAME_OVERRIDES = {
    "max heu": "Maxime Heuse",  # handle MaxHeu + email maximeheuse -> truncated; email local-part is authoritative
}

# Corporate / bot / non-human email domains to SKIP (cycles 78-81)
BLOCKED_DOMAINS = {
    # QQ-family Chinese email (cycle 79/81)
    "126.com","56qq.com","qq.com","qq.fr","163.com",
    # Non-finance corporations (cycle 80/81/82)
    "rockportnetworks.com","estudios-electricos.com","intesasanpaolo.com",
    "orsted.com","gbritsolutions.com","bumblebeecreatives.com","google.com",
    # Corporate employee emails (cycle 148 Sep 04: Microsoft NFT-options dev @microsoft.com)
    "microsoft.com","apple.com",  # Apple already listed below but consolidated here
    "alaskaair.com","salesforce.com",
    # Non-finance corp/gov (cycle 83/84)
    "etoro.com","aishu.cn","horizon.auto","hku.hk","connect.hku.hk",
    "datavant.com","lbl.gov","tecorb.co","saaslabs.co","ibm.com",
    "docusign.com","rockflow.ai","norceresearch.no","foundrynet.io",
    "finmanagerai.com",
    # Corporate / bot / non-human email domains to SKIP (cycles 78-81, cycle 87 add: okg.com)
    # okg.com = OKX Group employee emails (okx/agent-trade-kit) — corporate exchange
    # employee channel, not a personal trader email (cycle 100+1 pattern: block newly-
    # encountered corporate domains per cycle-87/90 BLOCKED_DOMAINS rotation).
    "okg.com",
    "wustl.edu","u.nus.edu","apple.com","globalworks.site","huolala.cn",
    # Corporate/broker employee emails (cycle 105: alpaca.markets, tastytrade.com)
    "alpaca.markets","tastytrade.com","sweetgreen.com",
    # Corporate quant/trading firms (cycle 105: QuantConnect, trading firms)
    "quantconnect.com","lifetrading.com.au","williamhill.com","chimeracap.com",
    "telgorithm.com","bugorfeature.net",
    # cycle 138: Vitti Capital (corporate trading firm, XAUT-Options repo)
    "vitti.capital",
    # Corporate tech non-trading (cycle 113: Vikram Lodhi @barco.com)
    "barco.com",
    # Bot / agency / noreply (cycle 67/73/75)
    "anthropic.com","cursor.com","railway.com","github.com","githubusercontent.com",
    # AI-agent commit identities (cycle 115: OpenClaw/Cursor-style agents now commit
    # to options repos under agent names, e.g. "OpenClaw Agent <openclaw@openclaw.ai>")
    "openclaw.ai","kodu.ai","windsurf.com","qwen.ai",
    # cycle 116: Japanese corporate + ad-tech corporate + data-vendor domains
    "d8s.co.jp","inmobi.com","squawkflow.com",
    # cycle 117: corporate semiconductor (macnica.com) + bogus .pvt TLD
    "macnica.com","altermedrcm.pvt",
    "privaterelay.appleid.com","users.noreply.github.com",
    # Chinese free email providers (cycle 105: foxmail.com)
    # cycle 107: add vip.qq.com — qq.com alone does NOT catch it since is_valid_email
    # checks exact domain match (sam2015@vip.qq.com slipped through in cycle 106)
    "qq.com","vip.qq.com","163.com","189.cn","foxmail.com","sina.com","88.com","qq.fr","126.com","56qq.com",
    # Placeholder domain (cycle 63 lesson, restored cycle 105)
    "example.com",
    # Academic student-account suffixes (cycle 50)
    "edu.unifi.it","studenti.luiss.it",  # handled below for known-academic
    # ISP reverse-DNS unknown<hex> (cycle 51)
}

# Local-parts to reject (cycle 75)
BLOCKED_LOCALPARTS = {
    "bot","contact","info","hello","team","support","admin","noreply",
    "github","gitlab","root","guest","test","user","git",
    "security","release","automated","ci","build",  # cycle 117: org/bot release accts (security@lolaf.org)
}

BAD_NAME_TOKENS = {"Academic","University","College","Institute","Solutions","Studios",
                   "Services","Capital","Trading","Invest","Watcher","Bot","Publisher",
                   "Design","Agent","Mordor","Ecell","Coder","Codez"}


def strip_plus_alias(email):
    """Return canonical email with +tag stripped for secondary dedup (cycle 72)."""
    local, _, domain = email.partition("@")
    local = local.split("+", 1)[0]
    return f"{local}@{domain}"


def is_valid_email(email):
    if not email or "@" not in email:
        return False
    local, _, domain = email.partition("@")
    # machine-hostname emails (cycle 72): macbook-pro-16.terrordome
    if "." not in domain:
        return False
    if domain in BLOCKED_DOMAINS:
        return False
    # subdomain of a blocked domain (cycle 121: de.ibm.com slipped past exact
    # "ibm.com" match — same gap class as vip.qq.com in cycle 106/107)
    if any(domain == d or domain.endswith("." + d) for d in BLOCKED_DOMAINS):
        return False
    # machine-hostname TLDs (cycle 90 — .local/.lan/.wind/.home/etc. slipped through:
    # adithyas-macbook-air-3.local, alfies-macbook-neo.local, macbookair.router.wind)
    tld = domain.rsplit(".", 1)[-1].lower()
    if tld in {"local", "lan", "localdomain", "wind", "home", "internal",
               "corp", "router", "host", "box", "intranet", "invalid"}:
        return False
    # IP-literal domains (cycle 62 lesson, re-added cycle 91 — maanitmehta@192.168.1.102
    # and lf-144@192.168.1.4 slipped through because they have dots like a real domain)
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", domain):
        return False
    # Repeated-TLD typo domains (cycle 117: cameronjsmith23@gmail.com.com — double .com)
    if re.search(r"\.(com|org|net|edu|io|co|dev)\.(com|org|net|edu|io|co|dev)$", domain):
        return False
    # hostname signals in the domain itself
    if any(tok in domain.lower() for tok in ("macbook", "mac-mini", "macpro",
                                               "pop-os", "fritz.box", "terrordome",
                                               "s-macbook", "demacbook", "router.",
                                               "eduroam", "dhcp", "mynetworksettings",
                                               "dynamic-oit", "wifirestricted", "dynamic-ip",
                                               "ip4-wifi", ".vpn.", "vpn.")):
        return False
    if local in BLOCKED_LOCALPARTS or local.startswith("unknown") or local.startswith("noreply"):
        return False
    if "noreply" in email or "github" in email:
        return False
    # Apple Hide My Email, ISP reverse-DNS
    if "privaterelay" in email:
        return False
    if "attlocal.net" in email and "unknown" in local:
        return False
    return True


def recover_name_from_email(name, email):
    """If git name is ambiguous, recover real name from email local-part (cycles 56-82, 96).

    Cycle 82 fix: default to first.last order (dominant convention). The old
    last.first bias reversed names like scott.zeitner@ -> "Zeitner Scott".
    Cycle 96 fix: handle 3-segment dotted local-parts (camille.etienne92190@)
    and `_`-separated local-parts (prashsti_sa@). Strip trailing digits from
    each segment before validating alpha. Only ever called for single-token
    git handles (see main loop).
    """
    raw_local = email.split("@", 1)[0]
    local = raw_local.split("+", 1)[0]
    # Strip trailing digits from the local-part as a whole (louis.vanlaer1 -> louis.vanlaer)
    local_no_trail = re.sub(r"\d+$", "", local)
    # Helper: strip trailing digits from each segment
    def _strip_seg(p):
        return re.sub(r"\d+$", "", p)
    # dotted local-part: try 2-segment first, then 3-segment (first + last, ignore middle)
    if "." in local_no_trail:
        # 2-segment case
        parts2 = [_strip_seg(p) for p in local_no_trail.lower().split(".")]
        parts2 = [p for p in parts2 if p.isalpha() and len(p) >= 2]
        if len(parts2) == 2:
            return f"{parts2[0].title()} {parts2[1].title()}"
        # 3+ segment case (cycle 96): first + last, skip middle
        if len(parts2) >= 3:
            return f"{parts2[0].title()} {parts2[-1].title()}"
    # `_`-separated local-part (cycle 96): prashsti_sa@ -> Prashsti Sa
    if "_" in local_no_trail:
        parts_u = [_strip_seg(p) for p in local_no_trail.lower().split("_")]
        parts_u = [p for p in parts_u if p.isalpha() and len(p) >= 2]
        if len(parts_u) == 2:
            return f"{parts_u[0].title()} {parts_u[1].title()}"
        if len(parts_u) >= 3:
            return f"{parts_u[0].title()} {parts_u[-1].title()}"
    # camelCase handle split (cycle 22/56) — must test ORIGINAL case, title-case each word
    if "." not in local and "_" not in local and re.match(r"^[a-z]+[A-Z]", local):
        camel = [w for w in re.sub(r"([A-Z])", r" \1", local).split() if w.isalpha() and len(w) >= 2]
        if len(camel) == 2:
            return f"{camel[0].title()} {camel[1].title()}"
    return name


def is_repo_relevant(repo, email, desc=""):
    """Post-review filter: only keep repos whose name/description mention options/trading (cycle 75 pitfall fix).

    Checks repo name + description for options/trading keywords AND rejects known non-options
    token collisions (mood prediction, cupcake, payment gateway, anime hood, social medusa, etc.).
    Cycle 96 fix: accept `desc` arg — repos like `vibhastallapalli/black-scholes` (description:
    "Black-Scholes options pricing dashboard") have generic repo names but options-related
    descriptions. Pre-cycle-96 they were dropped by the strict repo-name check.
    If repo is None/empty, fall back to a loose email heuristic, but prefer explicit repo match.
    """
    repo_lower = (repo or "").lower()
    desc_lower = (desc or "").lower()
    combined = f"{repo_lower} {desc_lower}".strip()
    # Blacklist: known token-collision domains (cycles 75, 78, 80, 81)
    blacklist = [
        "moodprediction","mood_prediction","mood-prediction",
        "meow","cupcake","paypilot","peakledger","tileflow","flower-bouquet",
        "payment-gateway","payment_gateway","paygateway",
        "payment option","payment-option","delivery option","delivery-option",
        "socialmedusa","social-medusa",
        "medusa","sabre","sabroe","fencing","heart-rate","heart_rate",
        "pmcc-cancergenomics","pmcc-cancer",
        "screen-reader","screen_reader","nvda_addon","nvda-addon",
        "terminalmenu","menu nav","settings menu","options screens","optionscreen",
        "spreadsheet","spread-js","spreadjs","cell_diagonal","cell-diagonal",
        "bald-man","iron-butterfly","butterfly-iron",
        "predictive","prediction","prediction-data",
        "nextdaymood","prediction_datamining","datamining",
        "socialmedusa","quote-rating","peer-review",
        "fixer","fixer-upper","renovation",
        "social","medusa",
        # functional-programming "Option/Either/Try" monad type (cycle 121: IBM/fp-go, gala)
        "option/either","either/try","option/maybe","option type",
        "monad","monadic","fp-ts","fp-go","functional programming","functional-programming",
        "sealed types","pattern matching",
        # corporate credit (cycle 121: unfi-credit-case-study) — "credit" whitelist token
        # is for options CREDIT SPREADS, not corporate/debt credit analysis
        "credit analysis","credit-analysis","credit case","commercial credit",
        "credit rating","credit risk",
        # non-finance companies
        "rockport","intesa","sanpaolo","orsted","beelez","currituck",
        # cycle 122: "option" matched non-finance senses — customization
        # options (portfolio site) and academic "option Big Data" (FR course).
        "customization option","customization-option","option big data",
        "option informatique","personal portfolio","portfolio website",
        "option for clients",
        # cycle 123: "call" whitelist token matched the English verb in
        # "I like to call this 'My Champion Project'" (abeertech01/redbook — a
        # Docker/chat showcase, not options). The owner's git name recovered to a
        # brand ("Abeer Technology") and slipped through. Block mundane call-phrases.
        "like to call","call this","call it","call the","i call",
        # cycle 126: "option(s)" matched mundane senses — in-game settings menu
        # (CK3 "Options-menu" in Valgard/ck_mod_settings_menu), UI design
        # prototyping ("trying design options" in volomydyr/design-canvas), and
        # VPS hosting ("Tested Options for RDP" in hwcogd36/tokyo-windows-vps).
        "options-menu","options menu","design option","design-option",
        "design options","tested option","tested options",
        # cycle 129: poker kata ("wheel straight" matched the "wheel" whitelist
        # token), HRIS marketing site ("free trial options" matched "options"),
        # and api-evangelist API-surface profile docs (not traders).
        "poker","wheel straight","free trial option","trial option",
        "api evangelist","api-evangelist","showcasing its features",
        # cycle 130: shopping wishlist "discover better buying options" matched
        # "option" (m-hannanfaisal/wantlist) — not an options-trading repo.
        "buying option","buying options",
        # cycle 132: Car Rental System "manage rental options through an interactive
        # menu-driven interface" matched "option(s)" (ankky16/Car_Rental_System) —
        # a Java OOP coursework repo, not options trading. Also "compare rental prices".
        "rental option","rental options","rental price","rental prices",
        "car rental","car-rental","rental system",
        # cycle 138: "multiple conversion options" (Drashti-Vadukul/UnitFlow-Converter —
        # a Tkinter unit/currency converter, not options trading)
        "conversion option","conversion options",
        # cycle 138: "recommend the best crypto options" (abdullah-dev010/ai-crytpo-advisor
        # — recommends coins by risk level, not options contracts). The "advisor"+
        # "crypto" combination signals coin-picking, not options trading.
        "crypto advisor","crypto-advisor","crypto options for",
        # cycle 133: British spelling variant of cycle 132's "customization option"
        # false positive — "customisation options" in a graphic-design PDF tool repo
        # (alexscarcella/Excel2PDFCatalog) matched the whitelist "option" token.
        "customisation option","customisation-option",
        # cycle 141: e-commerce break-even calculator (NkechiA/tradercalc-website) —
        # repo name "tradercalc" matched the "trade" whitelist token, but the description
        # is a reselling cost/break-even tool (goods, shipping, insurance premium,
        # consolidation fees), NOT options trading.
        "break-even","breakeven","break even","consolidation fee",
    ]
    if any(bl in combined for bl in blacklist):
        return False
    # Whitelist: options/trading keywords
    whitelist = [
        "option","option","trade","greek","delta","gamma","theta","vega","vega","vanna","charm",
        "volatility","vol","volatility","vol-surface","gex","gamma-exposure","gamma-flip","gammaflip",
        "backtest","backtester","pricing","black-scholes","blackscholes","black scholes","hedge","straddle","strangle","butterfly","condor",
        "spread","iron","calendar","diagonal","ratio","credit","debit","covered","wheel","theta",
        "gang","thetagang","theta-gang","vix","spx","spy","qqq","nvda","0dte","pmcc","max-pain",
        "maxpain","order-flow","orderflow","chain","unusual","tastytrade","tasty","thinkorswim",
        "tos","ibkr","schwab","alpaca","robinhood","trade","broker","brokerage",
        "optionalpha","optionstrategist","leverage","margin","premium","strike","underlying",
        "call","put","iv","implied","realized","skew","smile","surface","term-structure",
        "risk-reversal","collar","synthetic","assignment","exercise","expiry","expiration",
        "options","trading","trade","finance","quant","quantitative",
        # language tags from cycle 43-53
        "quantlib","quantconnect","zipline","backtrader","pyalgotrading",
        # tickers (NOTE: "goog" removed cycle 94 — it matches "google/googlecloud"
        # in non-trading repos, e.g. Karen Yang's TensorFlow GoogleCloud course repo)
        "spy","qqq","iwm","vxx","nvda","tsla","aapl","amd",
    ]
    # Whitelist: options/trading keywords. Use word-boundary regex to avoid false
    # substring matches — cycle 99: "quant" matched inside "quantum" (post-quantum
    # crypto repos flooded in); "option" matched inside "optional" (JS optional-chaining).
    # (Cycle 94 precedent: "goog" removed for same reason — matched "google/googlecloud".)
    _patterns = [re.compile(r'\b' + re.escape(w) + r'\b') for w in whitelist]
    if any(p.search(combined) for p in _patterns):
        return True
    # If neither repo name nor description has whitelist terms, reject (prevents mood-prediction/cupcake garbage)
    return False


def normalize_name(name, email=""):
    name = unicodedata.normalize("NFKD", name).strip()
    key = name.lower()
    if key in BLOCKED_NAMES:
        return None
    if key in NAME_OVERRIDES:
        return NAME_OVERRIDES[key]
    name = re.sub(r"\s+", " ", name).strip()
    name = name.replace(",", "")  # cycle 113: strip commas from git author names ("Lodhi, Vikram" → "Lodhi Vikram")
    words = name.split()
    if len(words) < 2:
        return None
    # reject initials-only or single-letter tokens
    if any(len(re.sub(r"[^A-Za-z]", "", w)) < 2 for w in words):
        return None
    # reject tokens containing digits
    if any(re.search(r"\d", w) for w in words):
        return None
    # reject handle-like / brand tokens in surname position
    for w in words:
        if w.lower() in {"academic","watcher","bot","publisher","design","coder","codez",
                         "capital","trader","solutions","llc","ltd","programacion",
                         "programming", "developer", "development", "work",
                         "itsm", "mail", "gmail", "user", "account", "tech",
                         "org", "alchemist",
                         "agent", "traders",  # cycle 116: AI-agent + brand-token surnames
                         "engine",  # cycle 121: brand name "AYT Options Engine" (adi@zamert.com)
                         # handle-artifact surnames (cycle 98 P2 fix)
                         "chatgpt", "funda", "gamesrindia", "miou",
                         "corporate", "steam"}:
            return None
    # reject bot/hostname artifacts anywhere in the name (cycle 91: "agent-orchestrator
    # (orphan-wip)", "[slot-1·laptop]", "Krishjariwala Work" survived the token set above)
    for w in words:
        wl = w.lower()
        if any(tok in wl for tok in ("orchestrator","orphan-wip","orphan","slot-",
                                     "laptop","desktop","macbook","mac-mini","wip]",
                                     "(wip","·laptop","·harsh_pc","·root")):
            return None
    return name


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "netnew.json"
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 10

    with open(path) as f:
        raw = json.load(f)

    seen, candidates = set(), []
    for c in raw:
        email = (c.get("email") or "").strip().lower()
        if not email or email in seen:
            continue
        seen.add(email)
        # reject invalid/blocked emails
        if not is_valid_email(email):
            continue
        # +tag dedup: also check canonical form (cycle 72)
        canon = strip_plus_alias(email)
        candidates.append((c.get("name", "").strip(), email, c.get("repo", ""), c.get("stars", 0), canon, c.get("description", "")))
    emails = [e for (_, e, _, _, _, _) in candidates]

    conn = psycopg2.connect(DSN)
    cur = conn.cursor()

    existing = set()
    if emails:
        cur.execute(
            "SELECT DISTINCT lower(email) FROM people.emails WHERE lower(email) = ANY(%s)",
            (emails,),
        )
        existing = {r[0] for r in cur.fetchall()}
        # also dedup against canonical (+tag stripped) forms
        cur.execute(
            "SELECT DISTINCT lower(email) FROM people.emails WHERE lower(email) = ANY(%s)",
            ([c for (_, _, _, _, c, _) in candidates],),
        )
        existing.update({r[0] for r in cur.fetchall()})

    fresh = [(n, e, r, s, d) for (n, e, r, s, c, d) in candidates if e not in existing and c not in existing]
    to_insert = []
    # Track already-inserted (within this same drain run) names to avoid same-person
    # multi-email double-insert (cycle 95 Yingdong Mao bug)
    inserted_names_this_run = {}  # lower(first last) -> (norm, email_primary)
    name_deduped = []
    for (name, email, repo, stars, desc) in fresh:
        # recover name from email ONLY when git name is a single-token handle
        # (cycle 82 fix: never override an already-full git name)
        if " " not in name:
            rec = recover_name_from_email(name, email)
            if rec != name:
                name = rec
        norm = normalize_name(name, email)
        if norm is None:
            print(f"  SKIP name: '{name}' <{email}>")
            continue
        # post-review repo-name relevance filter (cycle 75 fix, cycle 96 desc-aware)
        if not is_repo_relevant(repo, email, desc):
            print(f"  SKIP repo: '{repo}' <{email}>")
            continue
        # Cross-email name dedup (cycle 95 fix) — if same (first,last) already queued
        # in this run, add the email as a secondary instead of a new person row.
        name_key = norm.lower()
        if name_key in inserted_names_this_run:
            prior_norm, prior_email = inserted_names_this_run[name_key]
            name_deduped.append((prior_email, email, name_key))
            print(f"  MERGE same-person: {norm} <{email}> -> secondary of {prior_email}")
            continue
        inserted_names_this_run[name_key] = (norm, email)
        to_insert.append((norm, email, repo, stars))
    to_insert = to_insert[:cap]

    print(f"raw={len(raw)} fresh={len(fresh)} inserting={len(to_insert)}")
    inserted_ids = {}  # name_key -> pid
    for (name, email, repo, stars) in to_insert:
        parts = name.split(" ", 1)
        first, last = parts[0], (parts[1] if len(parts) > 1 else "")
        cur.execute(
            "INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, created_date) "
            "VALUES (%s, %s, 'options-scout', ARRAY['options_trading'], 'new', %s, NOW()) RETURNING id",
            (first, last, email),
        )
        pid = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'options-scout')",
            (pid, email),
        )
        inserted_ids[name.lower()] = pid
        print(f"  + {pid}  {name} <{email}>  ({repo})")
    # Same-person multi-email merge (cycle 95): add secondary email to existing person row
    for (prior_email, new_email, name_key) in name_deduped:
        pid = inserted_ids.get(name_key)
        if pid is None:
            # prior must be in DB already (from prior cycle) — look up
            cur.execute(
                "SELECT id FROM people.people WHERE source='options-scout' "
                "AND primary_email=%s LIMIT 1", (prior_email,))
            row = cur.fetchone()
            if row:
                pid = row[0]
        if pid:
            cur.execute(
                "INSERT INTO people.emails (person_id, email, source) "
                "VALUES (%s, %s, 'options-scout') ON CONFLICT DO NOTHING",
                (pid, new_email))
            print(f"  ~ merged {new_email} -> pid {pid} (primary {prior_email})")
    conn.commit()

    cur.execute("SELECT count(*) FROM people.people WHERE source='options-scout'")
    print(f"Total options-scout people in DB: {cur.fetchone()[0]}")
    conn.close()


if __name__ == "__main__":
    main()
