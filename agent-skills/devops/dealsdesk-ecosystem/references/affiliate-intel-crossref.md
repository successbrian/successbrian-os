# Affiliate Launch Intelligence → DealsDesk Cross-Reference (Jul 18, 2026)

## Cron Delivery Fix Required

The `affiliate-launch-intelligence` skill's daily launch_intel.py job (ID: `f5a70a01bf8a`) suffers from the same **cron delivery dead-end** documented in this skill's `references/cron-delivery-audit.md`.

### Job Config (needs patch)
```json
{
  "id": "f5a70a01bf8a",
  "schedule": "0 6 * * 1-5",
  "script": "scripts/launch_intel.py",
  "deliver": "origin",
  "origin": null
}
```

### Fix (same pattern as DealsDesk jobs)
Change to:
```json
"deliver": "telegram:1116052367",
```

This routes 6:30am vetted affiliate briefs directly to Brian, bypassing the offline Blog Specialist.

---

## Grading Engine Reuse: DealsDesk Buy Score → Affiliate Launch Score

**DealsDesk proven formula:** `Buy Score = eBay Median Sold × Condition × Liquidity`
- Validated across 15,705 graded hardware listings
- Programmatic via `batch_notes.py` (no LLM, deterministic)
- Fast-path grading for snipe alerts (<90s p95 target)

**Adapt for affiliate launches:**
```
Launch Score = Price × Commission_Pct × Vendor_Trust × Tool_Bonus × Recurring_Bonus
```

| Factor | DealsDesk Equivalent | Affiliate Value |
|--------|---------------------|-----------------|
| Price | eBay Median Sold | Product price ($17-900) |
| Commission_Pct | Condition multiplier | 50% = 0.5, 100% = 1.0 |
| Vendor_Trust | Liquidity | 1.0 (trusted) / 0.5 (review) / 0.1 (skip) |
| Tool_Bonus | — | 1.5 if tool keywords (AI, CRM, funnel, automation) |
| Recurring_Bonus | — | 2.0 if recurring commission mentioned |

**Implementation:** Add `launch_score` column to `affiliate_intel.launches`, compute via SQL function or Python equivalent of `batch_notes.py` pattern.

---

## Pipeline Status Summary (for Meghan Gamma)

| Component | Status | Blocked By |
|-----------|--------|------------|
| MunchEye scrape (615 launches) | ✅ Running 6am daily | — |
| Vendor vetting (92 vendors) | ✅ Auto + manual | — |
| Launch scoring | ✅ Heuristic in launch_intel.py | — |
| Cron delivery to consumer | ❌ BROKEN (origin=null) | Patch cron/jobs.json |
| Blog Specialist consumer | ❌ OFFLINE (Gamma→Alpha migration) | Deploy blog-specialist profile |
| Content production | ❌ 0 pieces/week (target 28) | Blog Specialist online |
| Systeme.io attribution | ❌ NONE (rule: never for MunchEye) | Build UTM tagging per launch |
| Affiliate revenue tracking | ❌ $0 attributed | Attribution + content |

---

## Related Files

- `affiliate-launch-intelligence/references/cron-delivery-and-handoff-issues.md` — detailed issue doc
- `dealsdesk-ecosystem/references/cron-delivery-audit.md` — root cause analysis
- `dealsdesk-ecosystem/references/batch_notes.py` — programmatic grading pattern to reuse