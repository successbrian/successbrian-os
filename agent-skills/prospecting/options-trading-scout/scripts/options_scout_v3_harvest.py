#!/usr/bin/env python3
"""options_scout_v3_harvest.py — Integrated harvest with GitHub Users API name resolution.

Pipeline:
  1. Search API (10 req/min) — discover NEW repos
  2. .patch + .atom web bypass (zero API cost) — extract (username, sha) + email
  3. GitHub Users API (60/hr core) — resolve handle-only git names to real names
  4. Canonical drain filters from drain_netnew_reserves.py — validate + dedup
  5. Drain netnew.json via drain_netnew_reserves.py for DB insertion

Key improvement over patch_atom_harvest.py: parses the Atom feed's <author><name>
field to extract the GitHub username, then resolves handle-only commit author
names (e.g. "Goyal Group", "philipodonnell") via GET /users/{username} to recover
the real profile name. This recovers ~20% of prospects that normalize_name would
otherwise reject.

See references/users-api-handle-resolution.md for the full technique.
"""
import json, os, re, subprocess, sys, time
from email.header import decode_header, make_header
from urllib.parse import quote_plus

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import drain_netnew_reserves as D  # canonical filter reuse

OUT_JSON = "/tmp/options_scout_v3_netnew.json"

# Budget: search API (10/min) for discovery, core API (60/hr) for user lookups.
# Allocate ~40 core requests for Users API lookups, keep headroom for retries.
MAX_API_CALLS = 55


def gh_api_get(url, timeout=15):
    """GitHub API call — counts against 60/hr unauthenticated core quota."""
    try:
        result = subprocess.run(
            ["curl", "-s", "--max-time", str(timeout),
             "-H", "Accept: application/vnd.github+json", url],
            capture_output=True, text=True, timeout=timeout + 5
        )
        return json.loads(result.stdout.strip())
    except Exception:
        return {}


def web_get(url, timeout=12):
    """Fetch a web URL (NOT API) — no rate limit, no auth needed."""
    try:
        result = subprocess.run(
            ["curl", "-sL", "--max-time", str(timeout), url],
            capture_output=True, text=True, timeout=timeout + 5
        )
        return result.stdout
    except Exception:
        return ""


def get_user_profile_name(username):
    """Resolve a GitHub username to the profile name via Users API.

    When git commit author name is a handle (e.g. "philipodonnell") or
    project-as-author artifact (e.g. "Goyal Group"), this looks up the
    GitHub profile name to recover the real person name.

    Uses 1 core API request per unique username.
    """
    url = f"https://api.github.com/users/{username}"
    data = gh_api_get(url)
    if isinstance(data, dict) and data.get('name'):
        return data['name']
    return None


def parse_atom_entries(atom_html, max_entries=20):
    """Parse Atom feed to extract (github_username, sha) pairs.

    The Atom feed's <author><name> field contains the GitHub username,
    which is needed for Users API name resolution.
    """
    entries = re.findall(
        r'<entry>.*?<author>\s*<name>([^<]+)</name>.*?commit/([a-f0-9]{40})',
        atom_html, re.DOTALL
    )
    # Deduplicate by sha, keep order
    seen_shas = set()
    unique = []
    for username, sha in entries:
        if sha not in seen_shas:
            seen_shas.add(sha)
            unique.append((username.strip(), sha))
    return unique[:max_entries]


def extract_email_from_patch(owner_repo, sha):
    """Fetch .patch for a SHA, return (git_name, email) or None."""
    patch_url = f"https://github.com/{owner_repo}/commit/{sha}.patch"
    patch_text = web_get(patch_url, timeout=10)
    from_match = re.search(r'^From: (.+)$', patch_text, re.MULTILINE)
    if from_match:
        from_line = from_match.group(1)
        email_match = re.search(r'<([^>]+)>', from_line)
        if email_match:
            email = email_match.group(1).strip().lower()
            name = re.sub(r'\s*<[^>]+>\s*', '', from_line).strip()
            if name.startswith('=?'):
                try:
                    name = str(make_header(decode_header(name)))
                except Exception:
                    pass
            name = name.replace("The ", "").strip()
            if name and email and "@" in email:
                return (name, email)
    return None


def harvest_repo(owner_repo, candidates, seen_emails, api_budget):
    """Harvest authors from a repo using .patch + .atom + Users API."""
    atom_url = f"https://github.com/{owner_repo}/commits.atom"
    atom_html = web_get(atom_url, timeout=12)
    entries = parse_atom_entries(atom_html, max_entries=20)
    if not entries:
        return

    name_part = owner_repo.split("/", 1)[1]
    print(f"  ⛏️  {owner_repo}", flush=True)

    for username, sha in entries:
        if len(candidates) >= 40:
            break
        result = extract_email_from_patch(owner_repo, sha)
        if not result:
            continue
        git_name, email = result

        # Validate email
        if not D.is_valid_email(email) or email in seen_emails:
            continue

        # Check repo relevance
        if not D.is_repo_relevant(name_part, email, ""):
            continue

        # Name validation — try Users API for handle-only names
        norm = D.normalize_name(git_name, email)
        if norm is None and " " not in git_name and api_budget[0] < MAX_API_CALLS:
            # Handle-only name — resolve via Users API
            real_name = get_user_profile_name(username)
            api_budget[0] += 1
            if real_name and " " in real_name:
                norm = D.normalize_name(real_name, email)
            if norm is None:
                # Fallback: email local-part recovery
                rec = D.recover_name_from_email(git_name, email)
                if rec != git_name:
                    norm = D.normalize_name(rec, email)
            if norm is None:
                continue
        elif norm is None:
            # No API budget — try email recovery only
            if " " not in git_name:
                rec = D.recover_name_from_email(git_name, email)
                if rec != git_name:
                    norm = D.normalize_name(rec, email)
            if norm is None:
                continue
        elif " " not in norm:
            # Git name had space but normalize still may need recovery
            rec = D.recover_name_from_email(norm, email)
            if rec != norm:
                norm = D.normalize_name(rec, email)

        if norm is None:
            continue

        seen_emails.add(email)
        parts = norm.split(" ", 1)
        candidates.append({
            "name": norm,
            "email": email,
            "repo": owner_repo,
            "stars": 0,
            "description": "",
        })
        print(f"     + {norm} <{email}>  (@{username})", flush=True)

    save_incremental(candidates)


def search_repos(query, api_budget, per_page=10, max_pages=2):
    """Use GitHub search API (separate 10/min rate limit) to find repos."""
    repos = []
    for page in range(1, max_pages + 1):
        if api_budget[0] >= MAX_API_CALLS:
            break
        url = f"https://api.github.com/search/repositories?q={quote_plus(query)}&sort=stars&order=desc&per_page={per_page}&page={page}"
        data = gh_api_get(url)
        api_budget[0] += 1
        if not isinstance(data, dict) or 'items' not in data:
            break
        items = data.get('items', [])
        if not items:
            break
        for it in items:
            full = it.get('full_name', '')
            if full and it.get('stargazers_count', 0) >= 1:
                repos.append(full)
            elif full and it.get('stargazers_count', 0) == 0 and it.get('updated_at', '')[:10] >= '2026-08-15':
                repos.append(full)
        if len(repos) >= 20:
            break
        time.sleep(7)  # search API: 10 req/min
    return repos


def save_incremental(candidates):
    with open(OUT_JSON, "w") as f:
        json.dump(candidates, f, indent=2)


SEARCH_ANGLES = [
    "options greeks python created:>2026-07-01",
    "options pricing python created:>2026-07-01",
    "options trading backtest python",
    "theta gang python",
    "options trading bot python",
    "options chain api python",
    "options strategy wheel python",
    "covered call python",
    "volatility surface python",
    "options greeks dashboard",
]

# Known repos that had handle-only authors (previously skipped)
KNOWN_REPOS = [
    "philipodonnell/paperbroker",
    "sbauwow/schwagent",
    "kay-ou/ptradeAPI",
    "NuPositron/Fast_Option_Library",
    "canciosamuel4/GreeksForGeeks",
    "dhairyabansal01-bit/Black-School-Model",
    "avmato/options-pricing-engine",
    "acarrillofintech/financial-options-pricing-engine",
    "Query-farm/vgi-quant",
    "zzx10-messi/QuantPricingEngine",
    "arifkhan4567/flashalpha-fill-simulator",
    "Weakpointplacentalmammal373/vol-surface-engine",
    "LmarHassan/options-pricing-model-evaluator",
    "omnomshom/Option-Greeks-Dashboard",
    "Futurecontingents/lyceum-ai-trading",
    "Ayotommy012/options-agent",
    "monikerprivacy-byte/options-trading-platform",
    "KushalAzza/ai_trading_bot",
    "omsingh090/options-research-platform",
    "jahanzaib-codes/ibkr-ai-trading-bot-gui",
    "sourabhch0a/option-strategy",
    "sourabhch0a/option-strategy-backtester",
    "sathishkumars673/Stock-Analysis-using-Python",
    "avinashkarni/option-pricer",
    "quantNinja/quantninja-options",
    "letrinhandn/Terminal-Trade",
    "nittygritty-zzy/quantlab",
    "sixteen-dev/obai",
    "ashok-kollipara/options-oi",
    "ashok-kollipara/multistrike-oi",
    "umeshpalai/Algorithmic-Trading---Backtesting---Banknifty-Straddle-using-Python",
    "raval137/NIFTY-BANKNIFTY-CALL-PUT-Live-Market-Analysis",
    "TechfaneTechnologies/ZerodhaStrikesAllowedToTrade",
    "TechfaneTechnologies/QtsApp",
    "TechfaneTechnologies/risk_free_interest_rate",
    "suresh-n/RichDotinScalperApp1",
    "RajeshSivadasan/alice-blue-futures",
    "buzzsubash/algo_trading_strategies_india",
    "deshwalmahesh/NSE-Stock-Scanner",
    "sriramvarun0636/SentinelPrime",
    "ratneshmhatre/trading_bot",
    "Omega-Xi/Adityas-Bot",
    "wesley1001/Agentic_FnO_Trader",
    "NotCheeseMaggi/options-pricing",
    "Antkky/Cpp_Monte_Carlo",
    "JustinMoser/option-pricing-cpp",
    "Nikhil-ssd/option-chain-analysis",
    "quantnishant/quantlab_cpp",
    "Gaurav06Poddar/options-pricing-suite-gaurav-poddar",
    "OlafLau/NeuralBlackScholes",
    "RiciT/Multi_Asset_Monte_Carlo_Engine",
    "jherekhealy/CharFuncPricing.jl",
    "NathanielYee/julia-options-pricing",
    "Joevue123/unusual-options-scanner",
    "pssolanki111/polygon",
    "Yehdar/Trader",
    "adambuilds/montecarlo-julia-poc",
    "Kayariyan28/Option-Trading",
    "DestrosCMC/Options-with-CPP",
    "kunal-jangid/LOCa",
    "LouisLuFin/Finite-Difference",
    "Marfusios/premium-tracker",
    "jasonstrimpel/volatility-trading",
    "dbrojas/optlib",
    "christangedylan-hash/dupire-local-volatility-pricing",
    "monikerprivacy-byte/dhan-options-analytics",
    "TradeEasyWithMe/BANKNIFTY-OPTION-ALGO-TRADING-USING-PYTHON-ZERODHA-API-with-LIVE-execution",
    "sathishkumars673/Stock-Analysis-using-Python",
    "Hakman21/options-pricing-tool",
    "Ayotommy012/options-agent-hackathon",
]


def main():
    print(f"options_scout_v3_harvest — {time.strftime('%Y-%m-%dT%H:%M:%S')}")
    print(f"Pipeline: Search API -> .patch + .atom -> Users API name resolution -> drain")
    print()

    candidates = []
    seen_emails = set()
    api_budget = [0]  # mutable counter

    # Phase 1: Search API for new repos
    print("=== Phase 1: Search API repo discovery ===", flush=True)
    search_repos_list = []
    for q in SEARCH_ANGLES:
        if api_budget[0] >= MAX_API_CALLS:
            print("  API limit reached, stopping search", flush=True)
            break
        print(f"  '{q}'", flush=True)
        found = search_repos_api(q, api_budget, max_pages=1)
        search_repos_list.extend(found)
        print(f"    Found {len(found)} repos", flush=True)
    print(f"  Total unique from search: {len(set(search_repos_list))}", flush=True)

    # Phase 2: Harvest known + search-discovered repos
    print(f"\n=== Phase 2: .patch + .atom + Users API harvest ===", flush=True)
    all_repos = list(dict.fromkeys(search_repos_list + KNOWN_REPOS))
    print(f"  Total repos to harvest: {len(all_repos)}\n", flush=True)

    for i, full in enumerate(all_repos):
        if api_budget[0] + (len(candidates) * 0) >= MAX_API_CALLS:
            # Still allow harvest — only Users API lookups consume core quota
            pass
        if len(candidates) >= 40:
            break
        harvest_repo(full, candidates, seen_emails, api_budget)
        time.sleep(1.2)

    print(f"\n{'='*60}")
    print(f"HARVEST COMPLETE")
    print(f"  Repos targeted: {len(all_repos)}")
    print(f"  API calls used: {api_budget[0]}/{MAX_API_CALLS}")
    print(f"  Candidates: {len(candidates)}")
    print(f"  Output: {OUT_JSON}")
    print(f"  Next: python3 {SCRIPT_DIR}/drain_netnew_reserves.py {OUT_JSON} 12")
    print(f"{'='*60}")


def search_repos_api(query, api_budget, per_page=10, max_pages=2):
    repos = []
    for page in range(1, max_pages + 1):
        if api_budget[0] >= MAX_API_CALLS:
            break
        url = f"https://api.github.com/search/repositories?q={quote_plus(query)}&sort=stars&order=desc&per_page={per_page}&page={page}"
        data = gh_api_get(url)
        api_budget[0] += 1
        if not isinstance(data, dict) or 'items' not in data:
            break
        items = data.get('items', [])
        if not items:
            break
        for it in items:
            full = it.get('full_name', '')
            if full:
                stars = it.get('stargazers_count', 0)
                updated = it.get('updated_at', '')[:10]
                if stars >= 5 or updated >= '2026-08-15':
                    repos.append(full)
        if len(repos) >= 20:
            break
        time.sleep(7)
    return repos


if __name__ == "__main__":
    main()
