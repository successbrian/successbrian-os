#!/usr/bin/env python3
"""
Options Trading Scout — GitHub Commit Email Harvester
Optimized technique for harvesting options trader emails from GitHub commits
using Atom feeds + .patch files to bypass API rate limits.

This script implements the refined technique discovered during Cycle 2026-08-29:
- Uses GitHub Atom feeds (github.com/OWNER/REPO/commits.atom) to get commit SHAs
- Fetches individual commits via .patch (github.com/OWNER/REPO/commit/SHA.patch)
- Extracts name and email from "From: Name <email>" lines in patch files
- Applies strict email validation to filter bots, role accounts, and invalid domains
- Deduplicates prospects across repositories

Based on successful harvest from tastytrade ecosystem and options strategy repositories.
"""

import re
import subprocess
import json
from pathlib import Path
from typing import Dict, List, Set, Optional, Tuple

# High-yield target repositories for options trading prospecting
OPTIONS_TRADING_REPOS = [
    # Tastytrade ecosystem (proven 42% yield)
    "tastyware/tastytrade",
    "boyan-soubachov/tastyworks_api", 
    "tastytrade/tastytrade-sdk-python",
    "ferdousbhai/tasty-agent",
    "tastyware/tastytrade-cli",
    "peter-oroszvari/tastytrade-api",
    "LordKaT/tastytrade_api_thing",
    "quantgalore/quant-super-system",
    "avion23/tastyworksTaxes",
    "bostrovsky/tastytrade_MCP_Server",
    
    # Options strategy / wheel / theta gang
    "PyPatel/Options-Trading-Strategies-in-Python",
    "goldspanlabs/optopsy",
    "rgaveiga/optionlab",
    "OptionsnPython/Option-strategies-backtesting-in-Python",
    "Talha-Tariq/poptions",
    "sbauwow/schwagent",
    "engineeringsean/Diagonal-Spread-Options-Scanner",
    "Lumiwealth/lumibot",
    "alpacahq/alpaca-py",
    "mcf-long-short/ibkr-options-volatility-trading",
    "sirnfs/OptionSuite",
    "yugedata/Options_Data_Science",
    "srikar-kodakandla/fully-automated-nifty-options-trading",
    "jasonstrimpel/volatility-trading",
    "jmfernandes/robin_stocks",
    "alexgolec/tda-api",
    "philipodonnell/paperbroker",
]

# Email validation regex - matches standard email format
EMAIL_FROM_PATCH_RE = re.compile(
    r"^From:\s*([^<]+?)\s*<([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})>\s*$", 
    re.MULTILINE
)

# Domains/patterns to reject (bots, role accounts, invalid domains)
INVALID_EMAIL_PATTERNS = [
    # Role-based accounts
    r"^admin@", r"^info@", r"^support@", r"^webmaster@", r"^postmaster@", 
    r"^hostmaster@", r"^abuse@", r"^noc@", r"^security@", r"^sales@", 
    r"^marketing@", r"^dev@", r"^mail@", r"^root@", r"^www@",
    
    # No-reply / noreply patterns  
    r"^no.?reply@", r"^noreply@", 
    
    # GitHub bot / no-reply
    r"@users\.noreply\.github\.com$",
    
    # Invalid / local domains
    r"\.(lan|local|internal|corp|intranet)$",
    
    # Known bulk / disposable / low-value domains
    r"@88\.com$", r"@foxmail\.com$", r"@qq\.com$", r"@163\.com$", r"@126\.com$",
    r"@gmail\." + r"(?!com)" + r"[a-z]{2,}$",  # Non-gmail TLDs after @gmail. (basic check)
]

def is_valid_email(email: str) -> bool:
    """
    Validate email address - reject bots, role accounts, and invalid domains.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if email appears to be a valid personal/professional address
    """
    email = email.lower().strip()
    
    # Basic format check
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        return False
        
    # Reject invalid patterns
    for pattern in INVALID_EMAIL_PATTERNS:
        if re.match(pattern, email):
            return False
            
    # Additional sanity checks
    if len(email) > 254:  # RFC 5321 limit
        return False
    if email.count("@") != 1:
        return False
        
    return True

def extract_name_email_from_patch(patch_text: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Extract name and email from a GitHub commit .patch file.
    
    Args:
        patch_text: Content of a .patch file from github.com/OWNER/REPO/commit/SHA.patch
        
    Returns:
        Tuple of (name, email) or (None, None) if not found or invalid
    """
    match = EMAIL_FROM_PATCH_RE.search(patch_text)
    if not match:
        return None, None
        
    name = match.group(1).strip()
    email = match.group(2).strip().lower()
    
    if not is_valid_email(email):
        return None, None
        
    return name, email

def fetch_atom_feed(repo: str) -> List[Tuple[str, str]]:
    """
    Fetch commit SHAs and author names from a repository's Atom feed.
    
    Args:
        repo: Repository in format "OWNER/REPO"
        
    Returns:
        List of tuples (sha, author_github_name)
    """
    url = f"https://github.com/{repo}/commits.atom"
    try:
        result = subprocess.run(
            ["curl", "-s", "-L", "--max-time", "15", url],
            capture_output=True, text=True, timeout=20
        )
        if result.returncode != 0:
            return []
            
        xml = result.stdout
        commits = []
        
        # Extract all <entry> blocks
        entries = re.findall(r"<entry>(.*?)</entry>", xml, re.DOTALL)
        for entry in entries:
            # Extract SHA
            sha_match = re.search(
                r'<id>tag:github\.com,\d+:Grit::Commit/([a-f0-9]+)</id>', 
                entry
            )
            # Extract author name
            name_match = re.search(r'<name>([^<]+)</name>', entry)
            
            if sha_match and name_match:
                commits.append((sha_match.group(1), name_match.group(1)))
                
        return commits
    except Exception:
        return []

def fetch_commit_patch(repo: str, sha: str) -> Optional[str]:
    """
    Fetch a single commit's .patch file.
    
    Args:
        repo: Repository in format "OWNER/REPO"  
        sha: Commit SHA
        
    Returns:
        Patch file content or None if failed
    """
    url = f"https://github.com/{repo}/commit/{sha}.patch"
    try:
        result = subprocess.run(
            ["curl", "-s", "-L", "--max-time", "10", url],
            capture_output=True, text=True, timeout=15
        )
        return result.stdout if result.returncode == 0 else None
    except Exception:
        return None

def harvest_options_trading_prospects(
    max_commits_per_repo: int = 25,
    min_shas_per_email: int = 1
) -> List[Dict]:
    """
    Harvest options trading prospect emails from GitHub commits.
    
    Args:
        max_commits_per_repo: Maximum commits to process per repository
        min_shas_per_email: Minimum number of commits required to include prospect
        
    Returns:
        List of prospect dictionaries with keys:
        - name: Display name
        - gh_name: GitHub username  
        - email: Email address
        - repos: List of repositories where email was found
        - sha_count: Number of commits associated with this email
    """
    prospects = {}  # email -> prospect data
    
    for repo in OPTIONS_TRADING_REPOS:
        print(f"[*] Harvesting {repo}...")
        commits = fetch_atom_feed(repo)
        print(f"    Found {len(commits)} commits in Atom feed")
        
        # Process commits (limit to avoid excessive requests)
        for sha, gh_name in commits[:max_commits_per_repo]:
            patch_content = fetch_commit_patch(repo, sha)
            if not patch_content:
                continue
                
            name, email = extract_name_email_from_patch(patch_content)
            if not email:
                continue
                
            # Initialize or update prospect record
            if email not in prospects:
                prospects[email] = {
                    "name": name or gh_name,
                    "gh_name": gh_name,
                    "email": email,
                    "repos": {repo},
                    "shas": [sha],
                }
            else:
                prospect = prospects[email]
                prospect["repos"].add(repo)
                prospect["shas"].append(sha)
                
        # Be gentle with rate limiting - small delay between repos
        # subprocess.run(["sleep", "0.5"])  # Uncomment if needed
    
    # Convert sets to lists for JSON serialization and filter by minimum shas
    results = []
    for email, prospect in prospects.items():
        if len(prospect["shas"]) >= min_shas_per_email:
            prospect["repos"] = sorted(list(prospect["repos"]))
            prospect["sha_count"] = len(prospect["shas"])
            # Keep only the most useful fields for output
            results.append({
                "name": prospect["name"],
                "email": prospect["email"],
                "repos": prospect["repos"],
                "sha_count": prospect["sha_count"]
            })
    
    # Sort by sha_count descending (most active contributors first)
    results.sort(key=lambda x: x["sha_count"], reverse=True)
    return results

def save_prospects_to_json(prospects: List[Dict], filepath: Path) -> None:
    """Save prospects to JSON file."""
    filepath.write_text(json.dumps(prospects, indent=2))

def load_prospects_from_json(filepath: Path) -> List[Dict]:
    """Load prospects from JSON file."""
    if filepath.exists():
        return json.loads(filepath.read_text())
    return []

def main():
    """Example usage - harvest and display prospects."""
    print("[*] Starting options trading prospect harvest via GitHub commits...")
    print(f"[*] Targeting {len(OPTIONS_TRADING_REPOS)} repositories\n")
    
    prospects = harvest_options_trading_prospects(
        max_commits_per_repo=30,
        min_shas_per_email=1
    )
    
    print(f"\n[*] Results: {len(prospects)} unique personal emails found\n")
    
    # Display top prospects
    for i, prospect in enumerate(prospects[:20], 1):
        repos_str = ", ".join(prospect["repos"][:2])
        if len(prospect["repos"]) > 2:
            repos_str += f" (+{len(prospect['repos'])-2} more)"
        print(
            f"{i:2d}. {prospect['name']:<25} "
            f"{prospect['email']:<35} "
            f"shas={prospect['sha_count']:2d} "
            f"repos={repos_str}"
        )
    
    # Save results
    output_path = Path("/tmp/options_trading_prospects.json")
    save_prospects_to_json(prospects, output_path)
    print(f"\n[*] Full results saved to: {output_path}")

if __name__ == "__main__":
    main()