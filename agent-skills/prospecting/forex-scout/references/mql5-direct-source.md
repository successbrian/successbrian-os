# MQL5 Signals as a direct forex source

Use this when Reddit, X/Twitter, YouTube, or podcast pools are blocked or low-yield and the task requires free, contactable forex prospects.

## Verified workflow

1. Fetch the public signals listing: `https://www.mql5.com/en/signals`.
2. Parse signal-card author links. MQL5 commonly stores the profile target in an `onclick` such as `document.location.href='/en/users/<username>';return false;`; the author’s real name is in the avatar `alt`/`title` and the card author text.
3. Fetch each `https://www.mql5.com/en/users/<username>` profile and verify identity from `profile:first_name`, `profile:last_name`, and `.user-page__name`. Reject organization-only names and handle-only records.
4. Establish forex relevance from explicit evidence: a currency-pair/FX signal, MetaTrader/Expert Advisor product, trading-system description, or relevant profile/publication text. MQL5 membership alone is not enough.
5. Extract the public contact image from `/drawtext?q=<hash>` in the profile’s email-contact block. Fetch the image, OCR it with Tesseract (`--psm 7`), and retry with upscale/contrast variants when characters are ambiguous. Manually confirm the exact address before reporting.
6. Keep the profile URL as the primary direct-source URL and retain the `/drawtext` URL as supporting email evidence.

## Candidate gate

A prospect is reportable only when all four are present:

- verifiable real person name;
- explicit forex/trading relevance;
- publicly exposed email that has been read and checked;
- direct source URL.

Reject role/generic addresses (`info@`, `support@`, `contact@`, broker desks), handles-only identities, organization names, inferred emails, and OCR that cannot be confirmed. Do not convert a provisional OCR result into a qualified lead.

## Batch pattern

- Fetch profiles with a small worker pool (about 6–8), cache HTML, and stay within the site’s normal request cadence.
- Extract names, usernames, website links, email-image hashes, and profile text into a temporary candidate table.
- OCR every email image, then manually review ambiguous characters (`5` vs `S`, `l` vs `1`, `0` vs `O`).
- Verify the final 8–12 records before reporting; do not pad the list with unverified candidates.
- Do not write to a database unless the user explicitly requests it.

## Session example

The public MQL5 signals listing exposed 46 real-name profiles in one pass. Arkadii Zagorulko’s profile (`https://www.mql5.com/en/users/archigenius`) exposed an email image whose OCR repeatedly suggested `mql5developer@gmail.com`; because OCR variants disagreed on the middle characters, treat that address as provisional until manually confirmed. This example demonstrates the extraction path, not a qualified lead.
