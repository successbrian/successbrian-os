---
name: sec-edgar-monitoring
description: "Use when monitoring public companies via SEC EDGAR filings."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [sec, edgar, filings, insider-selling, monitoring, financial-data]
    related_skills: [ecosystem-db-integration, liquidation-signal-monitoring]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SEC EDGAR Monitoring — free public-company distress signals

SEC's EDGAR system has a free, machine-readable JSON API (no key, no auth). Use it to
watch public companies for insider selling (Form 4) and material events (Form 8-K) —
leading indicators of distress that surface BEFORE news coverage.

## Endpoints

- Ticker -> CIK map: `https://www.sec.gov/files/company_tickers.json`
  (one big JSON: `{idx: {cik_str, ticker, title}}` — cache it to disk).
- Recent filings: `https://data.sec.gov/submissions/CIK{10-digit-zero-padded}.json`
  -> `filings.recent` holds parallel arrays: `form[]`, `filingDate[]`,
  `accessionNumber[]`, `primaryDocument[]` — index them together.
- Filing URL: `https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_no_dashes}/{primaryDocument}`

## Gotchas (each one cost a failed request)

1. **CIK MUST be zero-padded to 10 digits.** `cik_str` from company_tickers.json is
   unpadded (e.g. CoreWeave = `1769628`); the submissions endpoint 404s on the unpadded
   form. Pad: `str(cik_str).zfill(10)` -> `0001769628`.
2. **Send a User-Agent header.** SEC returns 403 to default urllib/requests UAs. Use a
   descriptive one, e.g. `Altair Research admin@successbrian.com`.
3. **Do NOT send `Accept-Encoding: gzip`** unless you also decompress — urllib does not
   auto-decompress, so `json.load()` fails on gzip bytes. Send only `User-Agent`.
4. **Be polite.** SEC fair-access asks <=10 req/sec; sleep ~0.3s between companies.

## Signal mapping

- `form == "4"` -> insider transaction (sale/buy) -> `insider_selling_talent_flight`.
- `form == "8-K"` -> material event; `Item 2.04` = triggering event / technical default
  -> `debt_servicing_wall`. (The submissions JSON does not carry the item number — fetch
  the 8-K doc to confirm which item if you need to distinguish.)
- Recent filings are listed newest-first; apply a recency cutoff before ingesting.

## Integration

Implemented in `/home/dealsdesk/scripts/liquidation_radar.py` (`collect_sec_signals()`):
fetches `company_tickers.json` once (cached), resolves CIK per ticker, pulls Form 4 +
Form 8-K for public neoclouds (`SEC_TICKERS = ["CRWV", "NBIS"]`), and feeds
`dealsdesk.liquidation_signals`. This is what surfaced CoreWeave's ongoing insider selling
(Form 4, Sep 2026) that HN Algolia never indexes. Extend `SEC_TICKERS` to monitor other
public companies the same way.
