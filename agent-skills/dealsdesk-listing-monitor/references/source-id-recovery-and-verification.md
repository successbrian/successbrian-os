# Source-ID Recovery and Verification

## Why this exists

The Sep 11, 2026 listing monitor run found 10 `bad_source_id` errors in the active `discount_pct >= 50` eBay slice. The affected rows had valid listing URLs but unusable `source_id` values:

- 32-character hashes
- the short placeholder `2`
- typo-sniper labels with a trailing `-verified` suffix
- one legacy alphanumeric `/itm/` identifier

The original parser only handled pipe-separated and trailing numeric forms. It therefore treated recoverable rows as unmonitorable and inflated the error count.

## Durable parser contract

`extract_item_id(source_id, url="")` should:

1. Reject empty IDs and `manual_*` IDs before URL fallback.
2. Split on `|` and accept a 10–12 digit segment.
3. Search the entire source-ID string for an embedded 10–12 digit ID; do not require the ID to be at the end.
4. If source-ID parsing fails, parse the listing URL path after `/itm/`.
5. Accept a numeric URL identifier or a legacy alphanumeric URL identifier.
6. Reject short numeric placeholders such as `2` when no URL fallback is available.
7. Return `None` for genuinely unmonitorable rows so the caller logs `bad_source_id` rather than converting a malformed-ID 404 into `ended`.

The monitor must pass the row's URL into the re-check call:

```python
result = recheck_ebay_listing(item["source_id"], token, item["url"])
```

## Reproduction cases

```text
ebay_typo_sniper-h12dsi_nt-377469326805-verified
  -> 377469326805

af8d7a27a4ad4422ea74e8e9a68285ef
  + https://www.ebay.com/itm/306905686698?_skw=test
  -> 306905686698

2
  + https://www.ebay.com/itm/318812749384
  -> 318812749384

bad-source
  + https://www.ebay.com/itm/UCS-MR-X32G2RT-H
  -> UCS-MR-X32G2RT-H

manual_i5_6500_lot12_1786666406842
  + https://www.ebay.com/itm/1786666406842
  -> None
```

## Verification pattern

Use a focused ad-hoc script rather than claiming a full suite is green when no canonical suite exists:

- `python3 -m py_compile /home/dealsdesk/listing_activity_monitor.py`
- Assert embedded typo-sniper ID recovery.
- Assert hash-to-URL and placeholder-to-URL fallback.
- Assert legacy alphanumeric URL IDs are accepted.
- Assert `manual_*` remains non-monitorable.
- Mock `fetch_ebay_item_detail` and assert `recheck_ebay_listing` passes the recovered ID and token to it.
- Assert the normalized result is active with the expected price.

A passing focused run in this session covered 7 checks. The first verification attempt had an incorrect mock-call assertion (the function signature is `fetch_ebay_item_detail(token, item_id)`); the corrected test passed. Capture the corrected signature in future tests.

## Operational guardrail

HTTP 404 means `ended` only after a valid item ID was extracted and the Browse API request was made. A malformed source ID must remain `bad_source_id`. After any mass 404 wave, still run the endpoint-health and spot-check procedure documented in the main skill before reporting the ended count as genuine.
