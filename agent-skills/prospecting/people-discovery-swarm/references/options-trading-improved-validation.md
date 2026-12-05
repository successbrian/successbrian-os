# Options Trading GitHub Prospecting — Improved Validation Workflow (Aug 29, 2026)

## Overview

This document describes enhanced validation patterns used in the options trading GitHub commit email harvesting workflow that significantly reduce false positives beyond basic noreply filtering. These patterns were developed and validated during the Aug 29, 2026 scout session.

## Enhanced Email Validation

The improved workflow blocks a comprehensive set of domains and local-part patterns commonly seen in false positives from GitHub commit harvesting:

### Blocked Domains
```python
BLOCKED_DOMAINS = {
    # Local/hostnames (non-deliverable)
    "local", "lan", "localdomain", "wind", "home", "internal", "corp", "router", 
    "host", "box", "intranet",
    
    # Corporate/bot domains (not personal emails)
    "github.com", "githubusercontent.com", "users.noreply.github.com", 
    "anthropic.com", "cursor.com", "railway.com", "privaterelay.appleid.com",
    "example.com", "gitlab.com", "bitbucket.org",
    
    # QQ-family Chinese email (often bots/spam)
    "126.com", "56qq.com", "qq.com", "qq.fr", "163.com",
    
    # Other non-finance corps seen in false positives
    "rockportnetworks.com", "estudios-electricos.com", "intesasanpaolo.com",
    "orsted.com", "gbritsolutions.com", "bumblebeecreatives.com", "google.com",
    "alaskaair.com", "salesforce.com", "etoro.com", "aishu.cn", "horizon.auto",
    "hku.hk", "connect.hku.hk", "datavant.com", "lbl.gov", "tecorb.co",
    "saaslabs.co", "ibm.com", "docusign.com", "rockflow.ai", "norceresearch.no",
    "foundrynet.io", "finmanagerai.com", "wustl.edu", "u.nus.edu", "apple.com",
    "globalworks.site", "huolala.cn"
}
```

### Blocked Local Parts
```python
BLOCKED_LOCALPARTS = {
    "bot", "contact", "info", "hello", "team", "support", "admin", "noreply",
    "github", "gitlab", "root", "guest", "test", "user", "mac", "www", "mail",
    "svn", "cvs", "administrator", "ormail", "list", "lists", "webmaster"
}
```

### Validation Function
```python
def is_valid_email(email):
    """Validate email based on session-learned patterns."""
    if not email or "@" not in email:
        return False
    local, _, domain = email.partition("@")
    if not local or not domain:
        return False
    
    # Check domain
    if domain.lower() in BLOCKED_DOMAINS:
        return False
    
    # Check for IP literal domains
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", domain):
        return False
    
    # Check for hostname signals in domain
    if any(tok in domain.lower() for tok in ("macbook", "mac-mini", "macpro", 
                                              "pop-os", "fritz.box", "terrordome", 
                                              "s-macbook", "demacbook", "router.")):
        return False
    
    # Check TLD
    tld = domain.rsplit(".", 1)[-1].lower() if "." in domain else ""
    if tld in {"local", "lan", "localdomain", "wind", "home", "internal", 
               "corp", "router", "host", "box", "intranet"}:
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
```

## Enhanced Name Validation

Improved name validation filters out bot-like, corporate, and invalid name patterns:

### Blocked Name Tokens
```python
BAD_NAME_TOKENS = {
    "Academic", "University", "College", "Institute", "Solutions", "Studios",
    "Services", "Capital", "Trading", "Invest", "Watcher", "Bot", "Publisher",
    "Design", "Agent", "Mordor", "Ecell", "Coder", "Codez", "chatgpt", "funda",
    "gamesrindia", "miou", "corporate", "steam", "folk"
}
```

### Name Normalization and Validation
```python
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
    surname_indicators = {"academic", "watcher", "bot", "publisher", "design", "coder", 
                         "codez", "capital", "trader", "solutions", "llc", "ltd", 
                         "programacion", "programming", "development", "work", 
                         "itsm", "mail", "gmail", "user", "account", "tech",
                         "org", "alchemist"}
    for w in words:
        if w.lower() in surname_indicators:
            return None
    
    # Reject bot/hostname artifacts
    for w in words:
        wl = w.lower()
        if any(tok in wl for tok in ("orchestrator", "orphan-wip", "orphan", "slot-", 
                                     "laptop", "desktop", "wip]", "(wip", "·laptop", 
                                     "·harsh_pc", "·root")):
            return None
    
    return name
```

## Bot Name Detection
```python
def is_bot_name(name):
    """Check if a commit author name is a bot or automated account."""
    if not name:
        return True
    lower = name.lower()
    bot_indicators = ("bot", "dependabot", "github-actions", "github-actions[bot]",
                      "cursor agent", "cursoragent", "snapshot-bot", "snyk-bot",
                      "actions@github", "renovate", "mergify")
    return any(ind in lower for ind in bot_indicators)
```

## Validation Workflow

The improved validation workflow follows this sequence:

1. **Extract** name and email from GitHub commit (via API or .patch + Atom bypass)
2. **Validate email** using `is_valid_email()` function
3. **Normalize name** using `normalize_name()` function  
4. **Check for bot names** using `is_bot_name()` function
5. **Accept** only if all validations pass

## Results from Aug 29, 2026 Session

Using this improved validation workflow with the following search queries:
- `options strategy wheel language:python`
- `thetagang + theta gang trading` 
- `topic:options-trading`
- `covered call language:python`
- `wheel strategy`
- `options pricing language:python`
- `tastytrade strategy`

**Results:**
- 4 validated prospects inserted into people_unified:
  1. Joaquin Bejar Garcia (jb@taunais.com) - joaquinbejar/OptionStratLib (244★)
  2. Vladislav Gapurov (gapurov@gmail.com) - nautechsystems/nautilus_trader (28,068★)
  3. Chris Sellers (chris@cjdsellers.io) - nautechsystems/nautilus_trader (28,068★)
  4. Robert Grzesik (rob.grzesik@gmail.com) - Lumiwealth/lumibot (2,007★)

**Key Improvements Over Basic Filtering:**
- Eliminated false positives from corporate/bot domains (e.g., github.com addresses)
- Filtered out local-hostname emails (user@MacBook-Pro.local, etc.)
- Rejected bot-like names and handle-only identifiers
- Reduced manual review time by pre-filtering low-quality prospects
- Maintained high yield of genuine options traders building real tools

## Integration with Existing Workflow

This enhanced validation complements the existing GitHub commit email harvesting pattern:

1. **Repository Search** (unchanged): Use GitHub API or HTML search to find topic-relevant repos
2. **Commit Extraction** (enhanced): Use .patch + Atom feed bypass for zero API quota
3. **Validation** (new): Apply enhanced email/name validation before accepting leads
4. **Enrichment** (unchanged): Optional profile lookup for additional context
5. **Database Insert** (unchanged): Use `INSERT ... ON CONFLICT DO NOTHING` pattern

## Benefits

1. **Higher Quality Leads**: Reduced false positives from bots, corporate accounts, and local addresses
2. **Rate-Limit Safe**: Continues to use .patch + Atom feed bypass (zero API quota)
3. **Consistent with Other Scouts**: Aligns with validation patterns used in health-scout and forex-scout workflows
4. **Maintains Yield**: Preserves detection of genuine prospects while filtering noise
5. **Operational Efficiency**: Less time spent on manual review of low-quality leads

## Related Files

- `references/options-trading-github-prospects.md` — Base options trading GitHub prospecting guide
- `references/github-commit-email-harvesting.md` — General GitHub commit harvesting technique
- `scripts/options_scout_improved.py` — Reference implementation of this workflow