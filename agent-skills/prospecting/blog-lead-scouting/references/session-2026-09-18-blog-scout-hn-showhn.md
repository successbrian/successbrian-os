# Blog Scout Session — Sep 18, 2026 (HN Show HN + Story-Page Method)

## Source State
- Reddit API: BLOCKED (403)
- Mastodon: ALL instances DEAD (403)
- Twitter/X: LOGIN-WALLED
- WordPress.org forums: broken (404/CSS-only)
- Web search: INEFFECTIVE (dictionary/corporate results)
- GitHub API: rate-limited in cron (blocked from execute_code subprocess)
- HN Algolia via Python urllib: WORKING
- HN Algolia browser_navigate: DEAD END (empty form)

## Methods Validated
1. HN Show HN broad query sweep: 16 queries x 8 hits = 110 unique authors. HN profile email check: 4/110 (3.6%) had personal emails in about fields.
2. HN story-page mailto scraping: Fetched external blog URLs from HN stories, extracted mailto links. Yielded 2 of 5 prospects.
3. About-page extraction: Tested 4 known high-yield sites. ALL already in DB (13,166 entries). Scott Chow has NO email — contact form only.

## Results
5 new prospects inserted (IDs 290664722-290664726):
- Mandar Wagh <mandarwagh90@gmail.com> — HN Show HN blog validation
- Milan Cermak <milan.cermak@gmail.com> — HN karma 2887
- Anastasia Belyh <anastasia.belyh@gmail.com> — HN story blog monetization
- Hipreetam <hipreetam93@gmail.com> — HN story Shopify SaaS (MARGINAL)
- Zack <zackster@gmail.com> — HN karma 59

## Key Findings
- HN profile email yield is WORSE than Sep 17 documented: actual 3.6% from Show HN authors
- HN story-page scraping found prospects that HN profile checking alone missed (2 of 5)
- Scott Chow / The Blog Starter: NO email anywhere on site — contact form only
- Medium about pages blocked by Cloudflare
- HN Algolia returns HTTP 500 for some valid usernames