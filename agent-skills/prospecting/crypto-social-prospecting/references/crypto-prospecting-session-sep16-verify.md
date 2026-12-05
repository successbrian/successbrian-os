# Crypto Scout Verification — Sep 16, 2026

## Session Results
8 net-new prospects inserted via git clone approach. Verification confirmed 9/9 checks passed.

## Verification Method
Direct psql queries against people.people and people.emails (NOT shell script output).

## Insert Pattern Issue
Shell script with ON CONFLICT DO NOTHING RETURNING id captured in shell variable:
- Person INSERT succeeded for all 8
- Email INSERT reported "SKIP" (empty variable from RETURNING)
- Direct psql INSERT then succeeded for all 8
- Always verify DB state independently after batch inserts

## Inserted Prospects
| ID | Name | Email | Final Status |
|----|------|-------|-------------|
| 290631324 | Anton A | anton@antonphp.com | new |
| 290631325 | Angus P | angus@toaster.cc | processing |
| 290631326 | Craig Raw | craigraw@gmail.com | processing |
| 290631327 | Marco Fleon | marleo23@proton.me | processing |
| 290631328 | Fumin | awawfumin@gmail.com | new |
| 290631329 | Marco Agner | marco@agner.io | enriched |
| 290631330 | Justin VforVendetta | justinvforvendetta@gmail.com | new |
| 290631331 | Murch | murch@murch.one | new |
