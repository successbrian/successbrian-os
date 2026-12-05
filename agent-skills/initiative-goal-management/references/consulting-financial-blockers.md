# Consulting Financial Blockers — Initiative 29

**Created:** Sep 13, 2026
**Initiative:** 29 (Fractional AI Consulting)

## 3 Financial Blockers ($6,500 total)

| Blocker ID | Name | Category | Cost | Checkbook | Priority | Status |
|------------|------|----------|------|-----------|----------|--------|
| 20 | Consulting setup: legal entity, insurance, contracts | business | $2,000 | hardware_ecosystem | high | unfunded |
| 21 | Consulting marketing: website, portfolio, case studies | marketing | $1,500 | content_audience | medium | unfunded |
| 22 | Travel budget for client onsites (3 trips) | travel | $3,000 | hardware_ecosystem | medium | unfunded |

## Schema

```sql
INSERT INTO public.financial_blockers (name, category, estimated_cost, funded, priority, funding_source, linked_initiative_id, notes)
VALUES 
  ('Consulting setup: legal entity, insurance, contracts', 'business', 2000, false, 'high', 'hardware_ecosystem', 29, 'LLC formation, professional liability insurance, MSA/contract templates'),
  ('Consulting marketing: website, portfolio, case studies', 'marketing', 1500, false, 'medium', 'content_audience', 29, 'Site build, portfolio design, case study production'),
  ('Travel budget for client onsites (3 trips)', 'travel', 3000, false, 'medium', 'hardware_ecosystem', 29, 'Client discovery/onsite workshops - 3 trips at $1K each');
```

## Checkbook Mapping

| Checkbook | Streams | Budget Available |
|-----------|---------|------------------|
| hardware_ecosystem | hw_sourcing $3K, hw_processing $2K, hw_disposition $1K | $5,000 total (blockers #20 + #22 = $5,000) |
| content_audience | ca_platform_ads $500, ca_sponsorships $2K, ca_seo_affiliate $1K | $3,500 total (blocker #21 = $1,500) |

## Funding Strategy

1. **DealsDesk flips** → fund hardware_ecosystem checkbook → covers legal + travel ($5K)
2. **Affiliate/content revenue** → fund content_audience checkbook → covers marketing ($1.5K)
3. **Pilot revenue** (Month 1-3) → replenish checkbooks + fund ongoing operations

## Prerequisites & Dependencies

- Blocker #20 (legal) must be funded FIRST — contracts needed for pilot clients
- Blocker #21 (marketing) can start in parallel — portfolio building while legal processes
- Blocker #22 (travel) only needed AFTER first discovery calls convert to onsites

## Calendar Sync

Each blocker linked to calendar events in `ecosystem_central.life_calendar.events`:
- Legal setup: Target completion by Month 1
- Marketing: Ongoing through Month 3
- Travel: As-needed based on client conversion

## Decision Point

**Month 3 Review:** If 0 pilots signed → reassess blocker funding. If 1+ pilots → blockers justified, continue.

**Month 12 Decision:** Financial model (Goal 1695) compares:
- Path A: Scale consulting (revenue trajectory)
- Path B: Double-down SBOS (organic revenue)
- Path C: FDE employee (salary + equity)