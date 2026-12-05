# Forex Scout Session — Sep 19 2026 (Late Cycle, IDs 290738277+)

## Results
- **3 NEW prospects**: DB 3,593 → 3,596 people, 3,518 → 3,519 emails
- 8 GitHub repo clones (depth 50) + HN broad search (4 queries, 57 founders) + HN about-field (29 profiles)
- 3 inserts, 0 errors, 0 duplicates

## New Prospects
| Name | Email | Source | ID | Origin |
|------|-------|--------|----|--------|
| Philippe Matray | phmatray@gmail.com | TaLibStandard git author | 290738277 | Repo clone |
| Paulo Carvalho | paulo@avantsoft.com.br | HN pacarvalho about-field | 290738278 | HN about-field |
| Kaiwei Lin | kaiwei.lin@gmail.com | TA-Lib git author | 290738279 | Repo clone |

## Source Yields
| Source | Results |
|--------|---------|
| Reddit r/Forex | DEAD (Cloudflare 403) |
| Twitter/X | DEAD (301 -> 401) |
| YouTube | DEAD (JS-walled) |
| HN Algolia broad search | 4 queries -> 57 founders (0 GitHub repos found) |
| HN about-field | 29 profiles checked -> 2 emails, 0 net-new |
| GitHub direct clone | 8 repos -> 14 candidates -> 3 net-new (21.4% clone->insert) |
| GitHub API search | RATE-LIMITED (0/60 after single search/repositories call) |

## Key Findings

### GitHub API Depletion Pattern (Updated)
Single `search/repositories` query depleted rate to 0/60. Reset timestamp was in the future but count was already 0 — reset propagation delay confirmed. Practical rate budget per session is now lower than 60. Recommendation: Always check rate BEFORE any API call; if 0, go straight to direct clone (zero API cost).

### HN Founders -> GitHub Pipeline COLLAPSED at Mature Scale
This session checked 57 HN founders across 4 broad search queries (forex, trading, scalping, crypto). ALL 57 had 0 public GitHub repos (verified via /users/{handle} API). The HN GitHub Profiles method that yielded 4-7% conversion in Sep 18 appears to have hit a hard ceiling at DB 3,500+. Implication: For mature forex niche, HN broad search is now NAME-DISCOVERY ONLY — do NOT follow up with GitHub checks unless a founder happens to have repos (increasingly rare). Go straight to GitHub topic mining + direct clone.

### Mature-Niche Benchmark Reconfirmed
3 inserts from 8 clones + HN data = consistent with 1.8-1.9% raw-to-insert rate. GitHub commit email extraction remains the sole productive channel for individual trader contacts.

### Git Author Name Quality Issues
- Kevin|kaiwei.lin@gmail.com (TA-Lib) — git config name Kevin is nickname; email local-part kaiwei.lin is reliable name source → Kaiwei Lin
- Ritchie (CTO)|ritchie@atypical-consulting.com — non-standard git config (includes role); corporate email → SKIPPED
- Single-word git names (NulvexN, syngyn, logiccrafterdz) — email local-part could not be reliably split → SKIPPED

## Repo Clones Attempted (8 successful)
TaLibStandard, Paldo-ALM, MuhammadZeshan382/CurrencyArchiveAPI, GeneralTradingSarl/Smart-Money-Concepts, GeneralTradingSarl/expert-mt5, wolfjkd/tradex-hub, phmatray/TaLibStandard, ejtraderLabs/ejtraderCT