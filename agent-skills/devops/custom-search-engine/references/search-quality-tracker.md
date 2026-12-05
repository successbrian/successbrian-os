# Search Quality Tracker Integration

This document describes how the custom search engine integrates with the search quality tracker system to continuously improve result quality over time.

## Integration Points

### 1. Pre-Search Gate Enhancement
Before executing any search, the engine checks:
- `trusted_domains` table for known high-quality sources
- Boosts URLs from domains with score >= 4.0
- Deprioritizes or filters URLs from domains with score <= 2.0

### 2. Post-Processing Feedback Loop
After fetching and processing results:
- If a URL is clicked/viewed in downstream workflows, record implicit feedback (rating >= 3)
- If a user/agent explicitly rates a result, record that feedback
- Feedback goes into `public.search_feedback` table

### 3. Domain Authority Scoring Enhancement
The engine's existing domain authority scoring is supplemented by:
- Quarterly recalibration using aggregated feedback scores
- New domains start with neutral score (0.0) and earn trust through feedback
- Established domains with poor feedback scores get automatically deprioritized

## Usage in Search Engine Code

### Pre-Search Check (Python pseudocode)
```python
def should_boost_url(url):
    domain = extract_domain(url)
    score = get_trusted_domain_score(domain)  # FROM trusted_domains table
    if score >= 4.0:
        return BOOST_PRIORITY_HIGH
    elif score >= 3.0:
        return BOOST_PRIORITY_MEDIUM
    elif score <= 2.0:
        return DEPRIORITIZE
    else:
        return NEUTRAL  # Unknown domain, treat normally
```

### Feedback Recording (After result interaction)
```python
def record_result_interaction(query, url, rating, notes=None):
    # This calls the search_quality.py record_search_feedback function
    # or directly inserts into search_feedback table
    pass
```

## Trusted Domain Score Interpretation

- **5.0**: Exceptionally valuable, rarely wrong (e.g., SEC.gov for financial filings)
- **4.0-4.9**: Highly valuable, trustworthy (e.g., LinkedIn for professional profiles)
- **3.0-3.9**: Generally useful, but verify (e.g., Crunchbase for company info)
- **2.0-2.9**: Mixed quality, use with caution (e.g., some blogs, forums)
- **1.0-1.9**: Low value, likely spam or irrelevant
- **0.0**: Unknown/new domain (starts neutral)

## Example Trusted Domains Over Time

As the system learns from feedback, we expect to see:

### High Trust (4.0+)
- `sec.gov` - SEC filings (consistently accurate)
- `linkedin.com` - Professional profiles (high signal for lead gen)
- `stackoverflow.com` - Technical answers (community validated)
- `github.com` - Code repositories (direct source)
- `bloomberg.com` - Financial news (established authority)
- `reuters.com` - News (fact-checking standard)

### Medium Trust (3.0-3.9)
- `crunchbase.com` - Company info (good but needs verification)
- `angel.co` - Startup info (valuable but incomplete)
- `zoominfo.com` - Business contacts (accurate but privacy concerns)
- `arxiv.org` - Academic papers (authoritative but pre-print)
- `yelp.com` - Local business (useful but review-biased)

### Low Trust (<2.0) - Auto-filtered unless specifically requested
- `wikipedia.org` - Unless query wants encyclopedia info
- `pinterest.com` - Primarily images, low professional signal
- `facebook.com` - Personal profiles, high noise for professional searches
- `instagram.com` - Visual focus, low signal for lead gen
- Various affiliate/link farms - High noise, low signal

## Maintenance

The search-quality-aggregator cron (runs 02:00 CT daily) keeps the trusted_domains table fresh by:
1. Aggregating feedback from the last 7 days
2. Calculating average rating per domain (minimum 3 feedback items)
3. Upserting into trusted_domains table
4. The search-quality-report cron (08:00 CT) provides visibility into trends

## Bootstrapping

New domains start with score 0.0 (neutral). They need:
- 3+ feedback items to enter trusted_domains table
- Consistent ratings to move away from neutral
- Time to build reputation through repeated positive interactions

This creates a virtuous cycle: better search results → more useful findings → more positive feedback → higher trusted scores → even better search results.