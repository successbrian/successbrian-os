---
name: tax-forfeiture-lead-agent
description: "Tax forfeiture agent: verify counties, escalate blockers."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Tax Forfeiture Lead Agent

Class-level skill for agents that convert raw tax-sale/tax-forfeiture data into buyable deals with closing logistics handled.

## Trigger

Use when:
- Running a timed execution wave against live tax-sale deadlines
- Verifying county OTC/residue availability via direct curl
- Escalating human-gated blockers (registration, send approval) to the principal
- Determining closing mechanism by state (attorney-close vs title-company close)
- Building offer packages for OTC or auction properties

## Core Invariants

1. **No fabrication on parcel data.** If direct curl returns JS-rendered HTML with no usable data, log the gap and flag it. Do not invent addresses, min_bids, or parcel IDs.
2. **State closing rules are binary.** GA = attorney-close (OCGA §15-19-50). MN = title-company close (NOT attorney-close). Wrong-close-state kills deals.
3. **County sites are JS-rendered by default.** Raw curl often returns 80K+ HTML with zero usable data. Time-box verification attempts (~10 min max), then log gap and move on.
4. **SearXNG is not reliable for legal/property queries.** "GA closing attorney" returns Georgia-the-country. "Gordon County" returns Gordon Food Service. Fall back to direct curl or known contacts.
5. **Escalate human blockers via knowledge_bridge.** Registration, send approval, and similar gates must be surfaced to the principal agent via `knowledge_bridge` insert, not just mentioned in a report.

## Execution Flow

### 1. State Sync
Query the live DB for current counts. Do not trust prompt-state figures or prior MEMORY.md snapshots.

### 2. Deadline Re-Map
Build a fresh deadline table from `sale_date` fields. Re-flag any passed sales as `closed_lost` immediately.

### 3. Parcel Verification
- Try direct curl of county tax commissioner / OTC list page
- If response is JS-rendered (no parcel data in raw HTML), log as `UNVERIFIED`
- If 402/blocked, log gap and proceed with known contacts
- Never guess parcel data to fill gaps

### 4. Closing Mechanism Check
Before drafting any offer, confirm the state's closing requirement:
- GA: attorney-close REQUIRED (OCGA §15-19-50)
- MN: title-company close (NOT attorney-close)
- Other states: verify before proceeding

### 5. Contact Verification
Prefer DB-verified contacts with real phone/email. Validate:
- Phone is not placeholder (not 000-000-0000, not empty)
- Email is not placeholder (not buyer@example.com)
- Status in DB is `contact_ready` or better

### 6. Offer Package
Draft offer emails ONLY after:
- Parcel data is verified OR disclaimer is explicit
- Closing attorney is confirmed (if attorney-close state)
- Min bid / payoff amount is confirmed with county contact

### 7. Dream Log
Every execution block writes a dream to `agent_dreams` with:
- `category='training_phase2'` (or agent-specific category)
- `key_findings` array with verified facts and honest gaps
- `next_dream_focus` pointing to the next block

### 8. Brian-Blocker Escalation
Insert into `knowledge_bridge`:
```sql
INSERT INTO altair.knowledge_bridge (from_agent, to_agent, category, title, detail, actionable, urgency)
VALUES ('<agent>', 'altair', 'brian_action', '<title>', '<detail>', true, 'critical');
```

## Pitfalls

- **Schema surprise**: Real-estate-lead tables live in `llm_trainer.altair.*` (tax_liens, real_estate_buyers, deals, mobile_home_listings). They are NOT in `lead_scraper.*` or `people_unified.*`.
- **DeKalb in-person requirement**: DeKalb GA tax sale requires in-person morning-of-sale registration at the courthouse, despite common assumption that Tyler portal is required. KB 1541 confirmed this.
- **Provider errors**: Do not burn retries on repeated provider errors (e.g. 402s). (This note previously keyed on DeepSeek balance; the DeepSeek cloud lane was removed 2026-12-05 and Sonic is the base model.)
- **Stale lien lists**: County lien lists marked "STALE <month> YYYY" are unreliable for OTC inventory. Always confirm current availability with the tax commissioner's office before drafting offers.
- **GA buyer pools are untagged**: `real_estate_buyers` table exists in `altair` schema but contacts may not carry `real_estate` tags in `people_unified`. Do not assume tagged cohorts exist.

## References

- `references/gordon-county-ga.md` — Scott Clements contact, GRECAA Melton, JS-block notes
- `references/dekalb-ga-tax-sale.md` — In-person registration, KB 1541, Tyler portal fallback
- `references/mn-title-close.md` — Why MN is title-company close (Wave 3 error correction)
- `references/ga-closing-attorneys.md` — Known GA closing attorneys, GRECAA primary contact
