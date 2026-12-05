---
name: oliabo-enrollment-tracking
description: Track Oliabo retail customer MRR via Affiliate commissions (25% L1, no purchase required).
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Oliabo Retail Customer MRR — Agent Operational Reference

## Model Definition (CORRECTED Aug 31, 2026; rank re-verified Sep 12, 2026)
The previous model (30 reps on $110/mo autoship) was based on an incorrect assumption. The confirmed model is:

- **Brian's position:** Free Affiliate, Rank **BRAVA** (on autoship ~100 PV), working toward **KAPPA**. NOT the "REP / 0 PV" floor — verify his current rank in the back office rather than assuming.
- **Downline reality (Sep 2026):** ~4-6 people, ~300 BV monthly group volume (some on autoship, some one-time). KAPPA needs 1,000 GQV, so he is ~30% of the way there.
- **No purchase required** from Brian to earn L1 commissions (but ranking up DOES require PV = personal autoship + GQV = group volume)
- **Commission:** 25% of CV on ALL orders from direct retail customers — first order AND every reorder, forever
- **Payout:** First orders paid WEEKLY (Sprint), reorders paid MONTHLY (Baseline, up to 8 levels deep for qualified ranks)
- **Risk event:** If a retail customer upgrades to Brand Rep, Brian's commission on their personal purchases drops from 25% → 5%
- **No recruiting required for L1** — but the deep 8-level residual + quarterly global bonus are gated by rank

## Oliabo Rank Ladder (PremioPay — from back office, NOT public)
| Rank | Requirement | Unlocks |
|------|-------------|---------|
| REP | 0 PV | L1 = 25% only |
| BRAVA | 100 PV | L1 25%, L2 2.5% |
| KAPPA | 100 PV / 1,000 GQV | L1 25%, L2 2.5%, L3 5% |
| … → PREMIO 50K | (top) | all 8 levels (L1 25%, L2 2.5%, L3 5%, L4–L8 2.5%) + quarterly global bonus |

- **PV** = Personal Volume = your own monthly autoship (~$110 bundle)
- **GQV** = Group Qualifying Volume = your downline's combined monthly volume
- Rank advancement requires BOTH: buy on autoship yourself AND recruit a buying downline.
- **Income is gated by rank → rank is gated by PV + GQV → GQV comes from new joins + autoship conversion.** This is the causal chain linking lead generation (the operation) to Oliabo revenue.

## Goal Definition
- **Target:** 30 active retail customers on recurring purchases per month
- **MRR calculation:** customers × avg_order_CV × 0.25
- **Tracking resets:** 1st of each month; goal is 30 active customers
- **Alternate goal framing:** $X MRR target (e.g., $825/mo at 100% CV, $660/mo at 80% CV)

## CV Unknown — Critical Blocker
The CV-to-retail ratio is NOT published in public comp docs. It lives in Oliabo's internal back office (Zendesk article: "Prima - Price, Commissionable and Qualifying Volume"). **Do not model MRR without confirming CV.**

| Product | Retail Price | CV (unknown) |
|---------|-------------|--------------|
| Prima | $110/mo | unknown |
| Flex | $55 | unknown |
| Viso Luxe | $27 | unknown |
| Premium EVOO | $39.99 | unknown |
| Prima + Flex bundle | varies | unknown |

## Database Schema

### `ecosystem_central.public.oliabo_pipelines` (extends existing)
Tracks retail customers and their commission relationship to Brian:

| Column | Purpose |
|--------|---------|
| `lead_id` | FK to `lead_scraper.oliabo_leads.id` |
| `customer_type` | 'retail_customer' / 'brand_rep' — determines commission rate |
| `sponsor_account_id` | Who referred them (Brian = his account_id) |
| `enrolled_by_user_id` | Who completed enrollment |
| `relationship_type` | 'personal_customer' (direct retail) / 'downline' / 'crossline' |
| `product_sku` | 'PRIMA-AUTOSHIP-110', 'FLEX-55', etc. |
| `monthly_price` | Retail price |
| `cv_amount` | Commissionable Volume (from internal price sheet) |
| `commission_rate` | 0.25 for retail_customer, 0.05 if upgraded to brand_rep |
| `autoship_status` | 'active' / 'paused' / 'cancelled' |
| `first_order_at` | Timestamp of first purchase (Sprint window start) |
| `last_order_at` | Timestamp of most recent order (drives MRR) |
| `enrolled_at` | Timestamp when customer account was created |
| `pipeline_stage` | 'new' → 'contacted' → 'presented' → 'first_order' → 'active_customer' → 'upgraded_rep' / 'churned' |

### `ecosystem_central.public.oliabo_commission_events` (new — for MRR tracking)
| Column | Purpose |
|--------|---------|
| `id` | SERIAL PK |
| `customer_id` | FK to oliabo_pipelines.id |
| `order_id` | External order reference from Oliabo back office |
| `order_type` | 'sprint' (first order) / 'baseline' (reorder) |
| `order_date` | Date of the order |
| `cv_amount` | CV on this order |
| `commission_earned` | cv_amount × commission_rate |
| `payout_bucket` | 'weekly_sprint' / 'monthly_baseline' |
| `paid_at` | When commission was disbursed (NULL until paid) |
| `created_at` | Record timestamp |

### MRR Calculation
```sql
SELECT
  date_trunc('month', last_order_at)::date AS month_start,
  COUNT(*) FILTER (WHERE autoship_status='active') AS active_customers,
  SUM(cv_amount * commission_rate) AS projected_monthly_commission
FROM oliabo_pipelines
WHERE customer_type = 'retail_customer'
  AND last_order_at >= date_trunc('month', CURRENT_DATE)
GROUP BY 1 ORDER BY 1 DESC;
```

## Production Tracking Integration
- Pipeline name: `oliabo_retail_mrr`
- Metrics: `active_customers` (target 30), `mrr_projected_usd` (target varies by CV)
- Goal ID: (update from 1601 after confirming new targets)
- Alert thresholds: warning <70% of customer target, critical <40%
- Auto-reaction: `check_oliabo_mrr()` with escalation at 30/60/120 min

## Lead Source
- `lead_scraper.oliabo_leads` — 633,650 leads with email available
- Repurposed for retail customer acquisition (different messaging than rep recruitment)
- Funnel: customer acquisition, not team building

## Geographic Markets (Confirmed)
Oliabo ships to 14 countries: US, CA, UK, AU, DE, IE, MX, NZ, PH, PT, SG, ZA, SE, BE. Leads should be filtered to these markets.

## Commission Rate Rules
| Customer Type | First Order | Reorders | PV Required |
|---------------|-------------|----------|-------------|
| Retail Customer (Affiliate L1) | 25% of CV (weekly) | 25% of CV (monthly) | 0 |
| Brand Rep (upgraded) | 25% of CV (weekly) | 5% of CV (monthly) | 0 for Rep rank |
| **Risk:** Customer upgrade to Rep cuts your reorder commission from 25% → 5%

## Key Commands
```bash
# Hourly collection (cron :05)
python3 /home/successbrian/.hermes/scripts/production_tracker.py

# Daily rollup (cron 1am)
python3 /home/successbrian/.hermes/scripts/production_tracker.py --daily --date today

# Check MRR status
python3 /home/successbrian/.hermes/scripts/production_status.py --alerts

# Run reaction engine (cron */15)
python3 /home/successbrian/.hermes/scripts/production_reactions.py --dry-run
```

## Still Unknown (Need Back Office Access)
- CV-to-retail ratio per SKU — the single number that determines actual MRR
- Cookie duration before signup (pre-registration attribution window)
- Minimum payout threshold (does $10 pay out or roll?)
- Back office dashboard UX (real-time vs nightly batch)
- Weekly Sprint payout cutoff day and deposit day

## Pitfalls
- Do NOT use the old "30 reps on autoship" model — it was based on a wrong assumption
- Do NOT count customers as "active" if their last_order_at is >60 days old
- Customer upgrade to Brand Rep cuts your commission — track this event
- CV ≠ retail price — never model MRR without confirming CV from internal price sheet
- Goal resets monthly; attainment % resets to 0 on 1st of month
- Brian's cfcrm_account: id=2, user_id=1, email=brian.lathe@outlook.com, system='oliabo'