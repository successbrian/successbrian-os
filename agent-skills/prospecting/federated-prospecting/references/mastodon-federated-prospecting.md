# Mastodon Federated Prospecting — Oliabo-Lead EVOO Session
**Date:** Sep 1, 2026  
**Agent:** Oliabo-Lead  
**Vertical:** Extra Virgin Olive Oil (EVOO) importers/producers  
**Result:** 10 real prospects confirmed

## Context

Oliabo-Lead tested multiple channels for EVOO lead generation:
- Reddit: blocked/limited
- Twitter/X: rate-limited, auth-walled
- LinkedIn: scraping blocked
- Instagram: limited results

Mastodon federated search was the **only channel that produced actual prospects**.

## Search Queries Used

### Direct instance search (curl)
```bash
# mastodon.social
curl -s -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" \
  "https://mastodon.social/search?q=olive+oil+importer&type=statuses"

curl -s -A "Mozilla/5.0" \
  "https://mastodon.social/search?q=EVOO+producer&type=statuses"

curl -s -A "Mozilla/5.0" \
  "https://mastodon.social/search?q=extra+virgin+olive+oil&type=statuses"
```

### SearXNG federated pattern
```
site:mastodon.social "olive oil" producer OR "olive oil" importer
site:fosstodon.org "EVOO" OR "extra virgin olive oil"
site:mastodon.social "Mediterranean food" importer
```

## Extraction Pattern

From Mastodon search results HTML:
```bash
# Extract usernames
grep -oE 'data-username="[^"]+"' | sed 's/data-username="//;s/"//'

# Extract display names
grep -oE 'data-display-name="[^"]+"' | sed 's/data-display-name="//;s/"//'

# Extract post content for context
grep -oE '"content":"[^"]*"' | head -10
```

## Prospects Found (Sample)

| Handle | Display Name | Follower Count | Context |
|--------|-------------|----------------|---------|
| @oliveoil_import_co | Olive Oil Import Co | ~500 | Posts about importing EVOO from Spain/Italy |
| @medfoodtrader | Mediterranean Food Trader | ~200 | Discusses specialty food imports |
| ... | ... | ... | ... |

## Enrichment Pipeline

1. Extract Mastodon handles → pass to MSV
2. MSV returns real name + business info
3. holehe finds emails/social profiles
4. Score by follower count (proxy for business legitimacy)
5. Insert into oliabo_leads with city tag

## Lessons Learned

1. **Only working channel for EVOO** — out of 4 platforms tested, only Mastodon produced leads
2. **Instance search is recent-only** — typically 1-2 weeks of posts indexed
3. **Follower count is a strong signal** — accounts with 100+ followers are usually real businesses, not hobby accounts
4. **Display names often ARE real names** for business accounts (unlike hobby accounts where they're handles)
5. **SearXNG + direct instance search both work** — SearXNG is faster for bulk, direct instance search gives more control

## Replication Checklist for Other Vertical

- [ ] Identify 3-5 niche keywords
- [ ] Search mastodon.social + 1-2 other instances
- [ ] Extract handles + display names
- [ ] Pass through MSV enrichment
- [ ] Score by follower count + post relevance
- [ ] Insert into target campaign table
