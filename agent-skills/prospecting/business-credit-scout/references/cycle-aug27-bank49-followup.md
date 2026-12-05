# Cycle Aug 27 — Follow-up harvest from cached clones (banks #45/#48/#49)

**Context:** Business Credit Scout cron. DB saturated at ~7,948 credit-scout rows;
HN Algolia + Dev.to near-zero yield. Chose the zero-cost path: follow-up harvest of
the founder-grade tail left un-inserted by the MAX_INSERT caps in banks #45/#48/#49.

## Method

One follow-up script (`/tmp/bizcredit_followup48_49.py`) reusing the CACHED clone
dirs (zero re-clone) across:
- bank #48: trytond (8,736 author lines), opencats (1,162), sentrifugo (54)
- bank #49: medusajs/medusa (29,600)
- bank #45: ajenti/checkmk/cockpit/iTop/fogproject/openvas/hestiacp/netdata/portainer/wazuh/webmin

Filter chain = bank46.py hardened chain (is_bot_email / is_university_email /
company_first_guard / name_from_email_local / split_name / founder_grade gate >=2),
iterating the FULL sorted candidate list and breaking only after net-new cap (insert()
email-dedup skips the already-inserted top-N).

2,730 unique valid emails → 468 founder-grade candidates → 10 inserts (1 dup), 54 skipped-as-existing.

## Result: 9 clean unique grade-3 leads

| id | name | email |
|----|------|-------|
| 269959338 | Nikolay Samokhvalov | github2@samokhvalov.com |
| 269959371 | Håkon Harnes | hakon@harnes.co |
| 269959417 | Hendrik Hofstadt | hendrik@die-hofstadts.de |
| 269959530 | Ilia Rostovtsev | ilia@rostovtsev.io (+ ilia@rostovtsev.ru) |
| 269959578 | Georg Sieber | it@georg-sieber.de |
| 269959628 | Jamie Stevens | jamie@jamiestevens.co.uk |
| 269959630 | Jeff Henson | jeff@henson.io |
| 269959648 | Jelle Waa | jelle@vdwaa.nl |
| 269959678 | Jeremiah Foster | jeremiah@jeremiahfoster.com |

All grade-3 (surname-in-personal-domain = strongest owner/founder signal):
independent consultants / agency owners / indie devs with their own domains.

## Post-insert correction

- **Ilia Rostovtsev** same-person two-email duplicate (`ilia@rostovtsev.io` +
  `ilia@rostovtsev.ru`). `insert()` only email-dedups, so both personal-domain
  emails landed as separate person rows (ids 269959530 + 269959541). Consolidated:
  re-pointed the `.ru` email to 269959530, marked 269959541 `status='rejected'`.

## Notes for future cycles

- The bank #48/#49 tail (~458 founder-grade candidates) was NOT fully exhausted —
  another follow-up pass can harvest more with zero re-clone cost. But the grade-3
  top-of-tail is now mostly taken; remaining candidates skew grade-2.
- Cache dirs are reusable indefinitely (`/tmp/bizcredit_repos45|48|49`). The
  follow-up pattern (reuse `.git`, iterate full list, break on net-new) is the
  cheapest cycle available while these dirs persist.
