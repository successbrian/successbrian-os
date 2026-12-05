# PicClick Seller Guard — eBay-mirror shared blacklist

## Why PicClick shares eBay's seller identity
PicClick is an eBay listing mirror. The seller shown on a PicClick detail page
is the SAME eBay username we already track, so a seller blocked on eBay must be
blocked on PicClick (and vice versa). One shared blacklist — no separate
PicClick list. Implementation: `/home/dealsdesk/scripts/picclick_seller_guard.py`.

## Canonical blacklist
- Table: `ecosystem_central.public.seller_blacklist`
- Columns: `id`, `seller` (UNIQUE), `seller_id`, `reason`, `blacklisted_at`,
  `blacklisted_by`, `is_active`, `notes`
- Idempotent upsert:
  `INSERT ... ON CONFLICT (seller) DO UPDATE SET reason=..., is_active=TRUE, ...`
- Write path works as `successbrian` via unix-socket peer auth (no TCP
  password needed). Verified `BEGIN; INSERT ... ROLLBACK;` succeeds.

## PicClick markup / URL facts
- Search page: `https://picclick.com/?q=<query>` → 100 listings, 200 OK.
- Detail URL format: `/<Title-Slug>-<eBayItemId>.html` — the trailing numeric
  token IS the eBay item id (extract it, don't guess).
- Seller anchor on detail page: `<a id="seller" href="/seller/{username}" ...>{username}</a>`
- Title in `<title>...</title>`; numeric item id also appears as `itemId:'<digits>'`.

## 403 on detail pages → session cookie requirement (KEY PITFALL)
PicClick serves the search page openly (200) but returns **403 on detail pages**
unless the request carries the `lasturl` cookie that the search page sets.
Fix: use a persistent cookie-jar opener
(`urllib.request.HTTPCookieProcessor(CookieJar())`), fetch the search page
FIRST (sets the cookie), then fetch detail pages with `Referer: <search_url>`.
A plain `curl`/`urlopen` to a detail page 403s even with a browser UA + Referer
alone — the `lasturl` cookie is the missing piece.

## Dropdown-scam detection parity (eBay vs PicClick) — the false-positive trap
- eBay Browse API `item_summary/search` returns `itemId` as `v1|<base>|<variant>`;
  `variant != 0` is the authoritative multi-variation (dropdown-scam) flag.
- PicClick exposes only the plain numeric item id — **no variation flag**.
- `daily_dropdown_scammer_hunt.py`'s `is_multi_config()` and `PREMIUM_PART`
  are designed to run AFTER the variation flag is confirmed. Applied title-only
  on PicClick they FALSE-POSITIVE: a lone "Tesla M40 24GB GPU" or
  "H11SSL-i EPYC 7452 combo" is a legit single-config listing, not bait.
- Title-only detection must be conservative — flag only:
  1. 3+ distinct capacities ("4GB 8GB 16GB 32GB"),
  2. 2+ explicit "E5-xxxx" CPU models ("E5-2690V2/2695V2"), or
  3. a slash-separated config list ("E5-2690V2/2695V2/2680V2").
  All gated on a compute/memory signal + no accessory noise.
- The subtle premium-part-at-cheap-variant scam is only detectable via the eBay
  variation flag (covered by the daily eBay hunt). Those sellers land in the
  shared `seller_blacklist`, so the PicClick guard then blocks them
  automatically — that is the "same sellers" behavior, delivered via the
  shared blacklist rather than re-detection on PicClick.

## Module behavior
- Enforcement: extract seller from `#seller` anchor, skip any listing whose
  seller is in `seller_blacklist` (`is_active`).
- Feedback: title-only conservative classification → idempotent blacklist upsert
  (`blacklisted_by='picclick-seller-guard'`).
- Dry-run by default; writes only with `--blacklist`. Flags: `--query`,
  `--queries-file`, `--max-detail`.
