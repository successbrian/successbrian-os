# Session: 2026-09-04 Business Credit Scout Run

**Environment**: Reddit IP-blocked (403 across all subreddits), Twitter auth-required (401 without bearer token). HN Algolia primary working source.

**7 new prospects inserted** from HN comment phrase search:
- `chris@clientbiller.com` — phrase `"my business" "email me"` — name parsed from email local part
- `mynameisamodel@gmail.com` — generic handle, default "Tech" per name-derivation rules
- `anders@timeblock.com` — phrase `"my startup" "email me"`
- `josh@freeboxedwater.com` — phrase `"my startup" "reach me"`
- `ilona.mooney@gmail.com` — email localpart `firstname.lastname@` parse
- `jake@makenotion.com` — phrase `"my company" "reach me"`
- `tom@gameclosure.com` — phrase `"my company" "reach me"`

**Duplicate rate confirmed**: 7 new / ~38% already-in-DB ratio matches the historical 59/89 (38%) duplicate rate from Aug 29 phrase-calibration session. Always check `people.emails` and `people.people` before inserting.

**Quality filter refinement**: Of the 7 prospects, most are tech founders / already-funded startups (Comvex, L2 Labs, Raindrop, Neon Health pattern). Genuine business-credit fit targets first-time entrepreneurs, solopreneurs scaling to first employee, owner-operators of Main Street SMBs, and immigrant business owners shut out of personal credit. For real business-credit conversion, the GitHub bank runs (targeting SMB ERP/CRM/POS/HR/Fleet verticals) are higher-fit than HN founder self-promotion.

**Name derivation patterns observed**:
- `firstname.lastname@domain.com` → parse first/last from local part
- Generic/placeholder handles (`mynameisamodel`, `support`, `hello`, `me`) → default "Tech" per skill rules
- HN author handle + domain parts → e.g., `NTT_Prime@proton.me` → first="NTT", last="Prime"
- Avoid corporate role-based emails (`@company.com` seeking work) per SKIP_PATTERNS

**Source blocking confirmed**:
- Reddit: IP-level 403 on `smallbusiness`, `entrepreneur`, `startups`, `SmallBiz`, `BusinessCredit`, `business` — do not retry with different UAs
- Twitter v2: 401 without bearer token; SearXNG returns Wikipedia/generic results — no usable source in this environment
- Show HN + GitHub commit extraction available as higher-quality alternative (see `business-credit-scout-showhn-github` skill)