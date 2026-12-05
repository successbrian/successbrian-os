# SEC EDGAR — free insider + material-event tracking (verified Sep 2026)

Machine-readable corporate filings for public companies. Used to catch insider
selling (Form 4) and material distress events (Form 8-K) before the news hits
HN/Bloomberg. No API key.

## Endpoints

1. Ticker -> CIK map (cache it; ~800 KB, one fetch):
   `https://www.sec.gov/files/company_tickers.json`
   -> `{"<idx>": {"cik_str": "1769628", "ticker": "CRWV", "title": "CoreWeave, Inc."}, ...}`

2. Recent filings for a company:
   `https://data.sec.gov/submissions/CIK{10-digit-zero-padded}.json`
   -> `filings.recent` holds PARALLEL arrays: `form[]`, `filingDate[]`,
      `accessionNumber[]`, `primaryDocument[]`, `reportDate[]`.

## Gotchas (each one cost a debug cycle)

- **CIK must be zero-padded to 10 digits.** `cik_str` "1769628" -> `"0001769628"`.
  Unpadded -> HTTP 404 on the submissions endpoint. This is the #1 failure.
- **`User-Agent` header is mandatory.** SEC returns 403 for a default urllib UA.
  Use a real identifier, e.g. `"Altair Research admin@successbrian.com"`.
- **Request plain JSON, not gzip.** Do NOT send `Accept-Encoding: gzip` — urllib
  won't auto-decompress and `json.load` fails on binary. (curl decompresses
  transparently, which is why a curl probe "works" but urllib "breaks".)
- Accession number has dashes (`0001213900-26-000123`); strip them for the URL.

## Form types to watch

- `4`  -> insider transaction (director/officer buys/sells). Classify as insider selling.
- `8-K` -> material event. Item 2.04 = "Triggering Events That Accelerate or
  Increase a Direct Financial Obligation" (the debt signal).
- (Optional) `SC 13D/G` -> activist/ownership stakes.

## Filing URL construction

`https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_no_dashes}/{primaryDocument}`
where `int(cik)` drops leading zeros (SEC data paths use the unpadded numeric CIK).

## Known CIKs (Sep 2026)

- CRWV = CoreWeave, Inc. = `0001769628`
- NBIS = Nebius Group N.V. = `0001513845`

## Rate etiquette

~3 req/sec max; sleep 0.3s between companies. Cache `company_tickers.json` to disk
so repeated cron runs don't re-download it.

## Complementary (not yet wired)

- **FINRA TRACE** — corporate bond prices by ticker (watch CRWV bonds drop below
  $60 par = default pricing).
- **Google Alerts** — `site:fitchratings.com "CoreWeave"` / `site:moodys.com "Nebius"`
  for free pre-paywall rating headlines.
