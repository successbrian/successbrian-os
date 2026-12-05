# Financial Forensic Search — AI Debt Bubble Pattern

## Purpose

Use this reference when adapting the Scout-to-Miner forensic-search pipeline to fast-moving financial narratives (AI infrastructure debt, hyperscaler CAPEX, credit spreads, semiconductor corrections, data-center REITs, or similar).

## Validated operating pattern

1. Keep the existing forensic-search pipeline as the base.
2. Use a financial query profile rather than changing the global technical-search behavior.
3. Seed the profile with verified financial/news domains from the live `intel_sources` or `domain_reputation` tables. Do not treat a domain as verified merely because it sounds reputable.
4. Search for financial mechanics, not generic AI news: CAPEX, debt issuance, covenant breach, spread widening, earnings guidance, inventory buildup, cancellation rates, refinancing risk, maturity walls, and FFO/dividend coverage.
5. Run SearXNG with explicit engines and inspect a sample of raw results before accepting a batch. General engines often return corporate homepages, glossary pages, and consumer AI content; that is noise for this profile.
6. Score and label results only after checking title, snippet, URL domain, and query relevance. Do not promote a result to HIGH merely because it contains a keyword.
7. Apply the convergence gate honestly: `HIGH-confidence items / total unique items × 100`. A 0% result is a valid finding, not a failure to hide or "fix" by arbitrarily lowering the gate.
8. Store one deduplicated daily brief, not one brief per query. Record query coverage, unique URL count, high-confidence count, convergence, discarded items, and the reason for a below-gate run.
9. Write a failure trajectory entry when the gate is not met. Include timestamp, query set, raw result count, unique result count, gate result, and the next controlled experiment (for example, a different engine or a verified-domain-restricted query).
10. Deliver only the refined brief and the actual gate result to Brian. Do not claim "production ready" when the run produced no HIGH-confidence findings.

## Financial source profile

Prefer primary or high-credibility financial sources, then specialized technical/industry sources. Seed from the live database when available:

- Primary financial/news: Bloomberg, Reuters, Financial Times, Wall Street Journal, SEC, Federal Reserve, Treasury, BIS, IMF, ECB, Bank of England.
- Credit/rating/risk: Moody's, S&P, Fitch, Risk.net, The Banker, Finextra.
- Market/industry: Morningstar, Seeking Alpha, The Block, Investing.com, CoinDesk, Decrypt, Cointelegraph.
- AI infrastructure/semiconductor: company IR/SEC filings, hyperscaler earnings releases, NVIDIA/TSMC/SK Hynix/Samsung disclosures, data-center REIT filings, and specialized credit/infrastructure research.

## Query taxonomy

Use several compact query families rather than a huge undifferentiated list:

- CAPEX: `hyperscaler capital expenditure AI data center guidance cut`
- Debt: `hyperscaler debt issuance bond yield maturity wall`
- Credit: `cloud infrastructure credit spread covenant breach private credit`
- Supply chain: `GPU delivery delay semiconductor inventory margin compression`
- Regional correction: `South Korea semiconductor inventory tech market correction`
- Infrastructure finance: `data center REIT FFO dividend coverage interest coverage`
- Startup stress: `AI startup bankruptcy down round venture funding`
- Financing: `GPU leasing financing default rate collateral deterioration`

For each family, keep one broad discovery query and one verified-domain-restricted mining query. Do not rely on quoted Boolean strings alone; general search engines may ignore or mishandle them.

## Scoring guardrails

- Keep technical and financial scoring profiles separate. A financial marker should not make a generic homepage HIGH confidence.
- Use domain authority as a prior, not proof. Require source quality plus relevant financial mechanics and a meaningful score.
- Do not globally change `forensic_search_agent_v2.py` confidence thresholds to make a financial run pass. Put financial configuration in a profile/adapter or a separate entrypoint.
- Treat keyword hits as candidate signals only. Verify the claim against the source page or a primary filing before calling it a fact.
- Deduplicate by canonical URL and track source-domain outcomes separately.

## Output contract

A daily brief should contain:

- Date and query profile
- Raw results, unique results, HIGH/MEDIUM/LOW counts
- Convergence percentage and 85% gate status
- Verified hard facts with source URLs
- Discarded candidates and the reason for rejection
- Failure trajectory / next experiment when below gate
- Storage path and database record ID/status

## Pitfalls observed in the AI debt bubble build

- A broad SearXNG query returned generic AI/company pages; the correct response was to reject the batch and refine the source/query strategy, not to inflate confidence.
- Repeatedly rewriting the same entrypoint created import errors and duplicate briefs. Use one canonical entrypoint and test imports before scheduling it.
- A cron job that merely prints output is not an end-to-end pipeline. Verify the database row, output file, deduplication, and failure log after the first run.
- Do not put credentials or environment-specific host assumptions into shared code. Use environment variables and profile-specific configuration.
- Do not report a 0% convergence run as a successful discovery pipeline; report the run as executed with a below-gate result.

## Verification checklist

- [ ] SearXNG health and raw-result sample checked
- [ ] Query profile is financial-mechanics focused
- [ ] Source domains are live/verified
- [ ] Results are deduplicated by URL
- [ ] Confidence is based on source + relevance, not keyword presence alone
- [ ] Convergence is calculated from unique results
- [ ] Daily brief and DB row are written once
- [ ] Below-gate run writes `failure_trajectory.log`
- [ ] Cron output is inspected after the first scheduled run
