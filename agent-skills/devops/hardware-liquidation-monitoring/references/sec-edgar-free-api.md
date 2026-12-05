# SEC EDGAR — free, machine-readable company filings

Used by `liquidation_radar.py` to track insider selling (Form 4) and material
events (Form 8-K) for public neoclouds. No API key, no auth beyond a User-Agent.

## Endpoints

- Ticker → CIK: `https://www.sec.gov/files/company_tickers.json` (~800KB JSON,
  maps ticker → `cik_str`).
- Recent filings: `https://data.sec.gov/submissions/CIK##########.json`
  (10-digit ZERO-PADDED CIK).
- Filing URL: `https://www.sec.gov/Archives/edgar/data/{cik_int}/{accession_no_dashes}/{primaryDocument}`

## Gotchas (all verified live 2026-09-14)

- **MUST zero-pad CIK to 10 digits.** `CIK1769628.json` → 404; `CIK0001769628.json` → 200.
  Use `str(cik_str).zfill(10)` for the endpoint, `int(cik)` for the filing URL path.
- **MUST send a User-Agent header** — SEC returns 403 to the default urllib UA.
  Use a real contact, e.g. `"Altair Research admin@successbrian.com"`.
- **Send NO `Accept-Encoding`** — plain JSON comes back uncompressed; advertising
  gzip means manual decompression you'd otherwise forget.
- **Be polite** — SEC fair-access asks ≤10 req/sec; sleep ~0.3s between calls and
  cache `company_tickers.json` to disk (it's ~800KB, don't refetch every run).

## Neocloud CIKs

- CoreWeave (CRWV) = 1769628  → padded `0001769628`
- Nebius Group (NBIS) = 1513845 → padded `0001513845`

## Filing types → signal_type

- **Form 4** = insider transactions (buys/sells) → `insider_selling_talent_flight`
- **Form 8-K** = material events → `debt_servicing_wall`. Item 2.04 = "Triggering
  Events That Accelerate or Increase a Direct Financial Obligation" (the debt signal).

## Probe result (2026-09-14)

CoreWeave: 439 recent Form 4 filings + 26 Form 8-K. Most recent Form 4 = 2026-09-10
(confirms the 2026-09-08 insider sale Gemini flagged). The radar added 110 signals on
first run (104 insider + 6 material-event). This is the stream HN Algolia cannot see.
