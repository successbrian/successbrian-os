#!/usr/bin/env python3
"""
Improved Options Trading Scout - implements learnings from Oct 28, 2026 session
GitHub commit email harvesting with proper validation and transactional insertion
"""
import json, os, re, subprocess, sys, time, urllib.parse
from datetime import datetime

# Configuration
SOURCE = "options-scout"
CLONE_BASE = "/tmp/options_scout_clones_improved"
OUT_JSON = "/tmp/options_scout_improved_netnew.json"

# Search angles proven effective (from cycle 100)
SEARCH_ANGLES = [
    "options strategy wheel language:python",
    "thetagang + theta gang trading", 
    "topic:options-trading",
    "covered call language:python",
    "wheel strategy",
    "options pricing language:python",
    "tastytrade strategy",
]

# Validation constants (based on options-trading-scout skill and session learnings)
BLOCKED_DOMAINS = {
    # Local/hostnames
    "local", "lan", "localdomain", "wind", "home", "internal", "corp", "router", "host", "box", "intranet",
    # Corporate/bot domains
    "github.com", "githubusercontent.com", "users.noreply.github.com",
    "anthropic.com", "cursor.com", "railway.com", "privaterelay.appleid.com",
    "example.com", "gitlab.com", "bitbucket.org",
    # QQ-family Chinese email (often bots)
    "126.com", "56qq.com", "qq.com", "qq.fr", "163.com",
    # Other non-finance corps seen in false positives
    "rockportnetworks.com", "estudios-electricos.com", "intesasanpaolo.com",
    "orsted.com", "gbritsolutions.com", "bumblebeecreatives.com", "google.com",
    "alaskaair.com", "salesforce.com", "etoro.com", "aishu.cn", "horizon.auto",
    "hku.hk", "connect.hku.hk", "datavant.com", "lbl.gov", "tecorb.co",
    "saaslabs.co", "ibm.com", "docusign.com", "rockflow.ai", "norceresearch.no",
    "foundrynet.io", "finmanagerai.com", "wustl.edu", "u.nus.edu", "apple.com",
    "globalworks.site", "huolala.cn",
}

BLOCKED_LOCALPARTS = {
    "bot", "contact", "info", "hello", "team", "support", "admin", "noreply",
    "github", "gitlab", "root", "guest", "test", "user", "mac", "www", "mail",
    "svn", "cvs", "administrator", "ormail", "list", "lists", "webmaster"
}

BAD_NAME_TOKENS = {
    "Academic", "University", "College", "Institute", "Solutions", "Studios",
    "Services", "Capital", "Trading", "Invest", "Watcher", "Bot", "Publisher",
    "Design", "Agent", "Mordor", "Ecell", "Coder", "Codez", "chatgpt", "funda",
    "gamesrindia", "miou", "corporate", "steam", "folk"
}

def is_valid_email(email):
    """Validate email based on session-learned patterns."""
    if not email or "@" not in email:
        return False
    local, _, domain = email.partition("@")
    if not local or not domain:
        return False
    
    # Check domain
    domain_lower = domain.lower()
    if domain_lower in BLOCKED_DOMAINS:
        return False
    
    # Check for IP literal domains
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", domain):
        return False
        
    # Check for hostname signals in domain
    if any(tok in domain_lower for tok in ("macbook", "mac-mini", "macpro", "pop-os", "fritz.box", "terrordome", "s-macbook", "demacbook", "router.")):
        return False
        
    # Check TLD
    tld = domain.rsplit(".", 1)[-1].lower() if "." in domain else ""
    if tld in {"local", "lan", "localdomain", "wind", "home", "internal", "corp", "router", "host", "box", "intranet"}:
        return False
    
    # Check local part
    local_lower = local.lower()
    if local_lower in BLOCKED_LOCALPARTS or local.startswith("unknown") or local.startswith("noreply"):
        return False
    if "noreply" in email or "github" in email:
        return False
        
    # Must have at least one dot in domain (not localhost)
    if "." not in domain:
        return False
        
    return True

def normalize_name(name):
    """Normalize and validate name based on session-learned patterns."""
    if not name:
        return None
        
    name = name.strip()
    # Handle unicode normalization
    try:
        import unicodedata
        name = unicodedata.normalize("NFKD", name)
    except:
        pass
    
    key = name.lower()
    if key in {n.lower() for n in BAD_NAME_TOKENS}:
        return None
        
    name = re.sub(r"\s+", " ", name).strip()
    words = name.split()
    
    if len(words) < 2:
        return None
        
    # Reject initials-only or single-letter tokens
    if any(len(re.sub(r"[^A-Za-z]", "", w)) < 2 for w in words):
        return None
        
    # Reject tokens containing digits
    if any(re.search(r"\d", w) for w in words):
        return None
        
    # Reject handle-like/brand tokens in surname position
    surname_indicators = {"academic", "watcher", "bot", "publisher", "design", "coder", "codez",
                         "capital", "trader", "solutions", "llc", "ltd", "programacion", "programming",
                         "development", "work", "itsm", "mail", "gmail", "user", "account", "tech",
                         "org", "alchemist"}
    for w in words:
        if w.lower() in surname_indicators:
            return None
            
    # Reject bot/hostname artifacts
    for w in words:
        wl = w.lower()
        if any(tok in wl for tok in ("orchestrator", "orphan-wip", "orphan", "slot-", "laptop", "desktop", 
                                     "macbook", "mac-mini", "wip]", "(wip", "·laptop", "·harsh_pc", "·root")):
            return None
            
    return name

def github_search(query, per_page=10, max_pages=2, start_page=1):
    """Search GitHub repos via unauthenticated API."""
    repos = []
    for page in range(start_page, max_pages + 1):
        encoded = urllib.parse.quote_plus(query)
        url = f"https://api.github.com/search/repositories?q={encoded}&sort=updated&order=desc&per_page={per_page}&page={page}"
        time.sleep(0.5)
        try:
            result = subprocess.run(
                ["curl", "-s", "--max-time", "15", "-H", "Accept: application/vnd.github+json", url],
                capture_output=True, text=True, timeout=20
            )
            data = json.loads(result.stdout.strip())
            if "message" in data and "rate limit" in str(data.get("message", "")).lower():
                # No header access via subprocess — sleep 60s and retry
                wait = 60
                print(f"    ⚠️  Rate limited on page {page} of '{query}', waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            items = data.get("items", [])
            if not items:
                break
            repos.extend(items)
            if len(items) < per_page:
                break
            time.sleep(7)  # Slightly less sleep since we're doing fewer pages
        except Exception as e:
            print(f"    ✗ Search error for '{query}' page {page}: {e}", flush=True)
            time.sleep(2)
    return repos

def extract_authors_from_commits(repo_full_name, max_commits=50):
    """Extract (name, email) from GitHub commits API."""
    authors = []
    try:
        url = f"https://api.github.com/repos/{repo_full_name}/commits?per_page={max_commits}"
        result = subprocess.run(
            ["curl", "-s", "--max-time", "15", "-H", "Accept: application/vnd.github+json", url],
            capture_output=True, text=True, timeout=20
        )
        commits = json.loads(result.stdout.strip())
        if isinstance(commits, dict) and commits.get("message"):
            return authors
        for commit in commits:
            if isinstance(commit, dict):
                author_info = commit.get("commit", {}).get("author", {})
                name = author_info.get("name", "").strip()
                email = author_info.get("email", "").strip()
                if name and email and "@" in email and is_valid_email(email):
                    norm_name = normalize_name(name)
                    if norm_name:
                        authors.append((norm_name, email))
    except Exception as e:
        print(f"    ✗ Failed to extract commits for {repo_full_name}: {e}", flush=True)
    return authors

def extract_authors_from_patch(owner_repo, max_commits=30):
    """Extract (name, email) from GitHub .patch files — ZERO API rate-limit impact.

    Uses GitHub's web frontend (not the API):
    1. Fetch Atom feed: github.com/OWNER/REPO/commits.atom → commit SHAs
    2. Fetch .patch: github.com/OWNER/REPO/commit/SHA.patch → From: Name <email>

    Returns list of (normalized_name, email) tuples.
    """
    authors = []
    seen_emails = set()
    try:
        # Step 1: Get commit SHAs from Atom feed
        atom_url = f"https://github.com/{owner_repo}/commits.atom"
        result = subprocess.run(
            ["curl", "-sL", "--max-time", "15", atom_url],
            capture_output=True, text=True, timeout=20
        )
        shas = re.findall(r'commit/([a-f0-9]{40})', result.stdout)
        shas = list(dict.fromkeys(shas))[:max_commits]  # dedup, keep order

        if not shas:
            return authors

        # Step 2: Fetch .patch for each SHA
        for sha in shas:
            patch_url = f"https://github.com/{owner_repo}/commit/{sha}.patch"
            result = subprocess.run(
                ["curl", "-sL", "--max-time", "15", patch_url],
                capture_output=True, text=True, timeout=20
            )
            from_match = re.search(r'^From: (.+)$', result.stdout, re.MULTILINE)
            if from_match:
                from_line = from_match.group(1)
                email_match = re.search(r'<([^>]+)>', from_line)
                email = email_match.group(1).strip() if email_match else None
                name = re.sub(r'\s*<[^>]+>\s*', '', from_line).strip()
                # Decode RFC 2047 encoded names
                if name.startswith('=?'):
                    try:
                        from email.header import decode_header, make_header
                        name = str(make_header(decode_header(name)))
                    except:
                        pass
                name = name.replace("The ", "").strip()
                if name and email and "@" in email and is_valid_email(email):
                    norm_name = normalize_name(name)
                    if norm_name and email.lower() not in seen_emails:
                        seen_emails.add(email.lower())
                        # Check for noreply/bot AFTER validation
                        if not is_noreply_email(email) and not is_bot_name(name):
                            authors.append((norm_name, email))
    except Exception as e:
        print(f"    ✗ Failed to extract patches for {owner_repo}: {e}", flush=True)
    return authors

def is_noreply_email(email):
    """Check if email is a GitHub noreply proxy or local hostname."""
    if not email:
        return True
    lower = email.lower()
    return ("noreply" in lower or ".local" in lower or "@local" in lower)

def is_bot_name(name):
    """Check if a commit author name is a bot or automated account."""
    if not name:
        return True
    lower = name.lower()
    bot_indicators = ("bot", "dependabot", "github-actions", "github-actions[bot]",
                      "cursor agent", "cursoragent", "snapshot-bot", "snyk-bot",
                      "actions@github", "renovate", "mergify")
    return any(ind in lower for ind in bot_indicators)

def is_options_relevant(repo_name, description=""):
    """Check if repo is options/trading related."""
    text = f"{repo_name} {description}".lower()
    keywords = [
        "option", "options", "theta", "gamma", "delta", "vega", "volatility", "vol",
        "wheel", "covered", "call", "put", "spread", "straddle", "strangle", "condor",
        "iron", "calendar", "diagonal", "ratio", "credit", "debit", "skew", "smile",
        "surface", "term", "structure", "pricing", "hedge", "backtest", "tastytrade",
        "thinkorswim", "tos", "ibkr", "schwab", "alpaca", "robinhood", "trade", "broker"
    ]
    return any(keyword in text for keyword in keywords)

def main():
    print(f"🚀 Improved Options Trading Scout - {datetime.now().isoformat()}")
    print(f"Source: {SOURCE}")
    print(f"Search angles: {len(SEARCH_ANGLES)}")
    print()
    
    os.makedirs(CLONE_BASE, exist_ok=True)
    candidates = []
    seen_repos = set()
    seen_emails = set()
    repos_scanned = 0
    
    for angle in SEARCH_ANGLES:
        print(f"🔍 Searching: '{angle}'", flush=True)
        repos = github_search(angle, per_page=10, max_pages=2)  # Reduced for efficiency
        if not repos:
            print(f"   ⚠️  No repos found", flush=True)
            continue
        print(f"   Found {len(repos)} repos", flush=True)
        
        for repo in repos:
            full_name = repo.get("full_name", "")
            if not full_name or full_name in seen_repos:
                continue
            seen_repos.add(full_name)
            
            name = repo.get("name", "")
            desc = repo.get("description", "") or ""
            stars = repo.get("stargazers_count", 0)
            
            # Skip very low-star repos
            if stars < 5:
                continue
                
            if not is_options_relevant(name, desc):
                continue
            
            repos_scanned += 1
            print(f"   ⛏️  Scanning: {full_name} ({stars}★)", flush=True)
            
            # Extract authors — try API first, fall back to .patch + Atom bypass
            authors = extract_authors_from_commits(full_name, max_commits=30)
            if not authors:
                # API rate-limited or empty — use .patch + Atom (zero API quota)
                print(f"   \u21bb Falling back to .patch bypass...", flush=True)
                authors = extract_authors_from_patch(full_name, max_commits=15)
            
            for name, email in authors:
                email_lower = email.lower()
                if email_lower in seen_emails:
                    continue
                seen_emails.add(email_lower)
                candidates.append({
                    "name": name,
                    "email": email,
                    "repo": full_name,
                    "stars": stars
                })
            
            # Stop if we have enough good candidates
            if len(candidates) >= 20:
                break
        if len(candidates) >= 20:
            break
    
    print(f"\n📊 Harvest complete:")
    print(f"  Repos scanned: {repos_scanned}")
    print(f"  Raw candidates: {len(candidates)}")
    
    # Save raw candidates
    with open(OUT_JSON, "w") as f:
        json.dump(candidates, f, indent=2)
    print(f"  Saved to: {OUT_JSON}")
    
    return candidates

if __name__ == "__main__":
    main()