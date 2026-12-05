# Cron Delivery & Blog Specialist Handoff Issues (Jul 18, 2026)

## Cron Delivery Broken — Systemic Issue

**All Hermes cron jobs** in this profile use `deliver: "origin"` with `origin: null`. Output vanishes into a delivery dead-end.

### Root Cause (from dealsdesk-ecosystem skill)
See `dealsdesk-ecosystem` → `references/cron-delivery-audit.md`:
- Jobs created programmatically/API have `origin: null`
- Scheduler logs: `WARNING cron.scheduler: Job 'XXXXXXXXXXXX': no delivery target resolved for deliver=origin`
- Free-tier model rate limits (429) compound the issue — stream fails mid-delivery

### Affected Job
- **Job ID:** `f5a70a01bf8a` (Daily launch intel, 0 6 * * 1-5)
- **Script:** `scripts/launch_intel.py`
- **Current config:** `"deliver": "origin", "origin": null`

### Immediate Fix
Patch `cron/jobs.json` for job `f5a70a01bf8a`:
```json
"deliver": "telegram:1116052367",
```
Routes daily vetted briefs directly to Brian's Telegram (chat ID 1116052367), bypassing offline Blog Specialist.

### Verification
After fix, check `last_delivery_error` on next run — should be null. Brian should receive 6:30am brief.

---

## Blog Specialist Handoff Blocked

### Pipeline Design (per skill)
```
MunchEye (2am scan) → vet (3am) → write briefs (4am) → handoff to Blog Specialist via altair.agent_dreams
Blog Specialist (4am shift) reads briefs → writes content
```

### Current State (Jul 18, 2026)
- **Blog Specialist profile:** `blog-specialist` (migrating from Gamma to Alpha)
- **Status:** OFFLINE — not running night shifts
- **Content-funnel skill confirms:** "Blog Specialist: offline (migrating from Gamma to Alpha)"
- **Result:** 4am briefs written to `altair.agent_dreams` but **no consumer reads them**

### Impact
- 615 MunchEye launches + 104 evergreens vetted daily
- 0 content pieces produced from affiliate pipeline
- 5 revenue streams have $0 affiliate attribution

### Workaround (until Blog Specialist online)
1. Fix cron delivery → briefs go to Brian via Telegram
2. Brian reviews/approves manually during evening check-in
3. Brian writes or delegates content creation
4. Track attribution manually in Systeme.io (see below)

---

## Systeme.io Affiliate Attribution Gap

### Current Rule (content-funnel skill)
> **Systeme.io CRITICAL:** Affiliate tracking is ONLY for Brian's own products. NEVER for MunchEye launches — those use vendor platforms (ClickBank, JVZoo).

### Problem
- **Zero attribution infrastructure** for MunchEye/WarriorPlus/JVZoo/ClickBank launches
- 5 revenue streams (Systeme.io affiliate, other affiliates, Oliabo leads, Playbook sales, coaching) have no affiliate tracking
- Cannot measure: which launch → which content → which commission

### Required Fix (Week 2 per Meghan Gamma deliberation)
Build UTM tagging per launch:
```
utm_source=muncheye&utm_medium=affiliate&utm_campaign={product_slug}&utm_content={content_piece_id}
```
Store in `affiliate_intel.launches` + pass to content-funnel → Blog Specialist → content pieces → Systeme.io contact tags.

---

## DealsDesk Grading Engine Reuse Opportunity

DealsDesk has proven grading engine: **Buy Score = eBay Median Sold × Condition × Liquidity**

Adapt for affiliate launches:
```
Launch Score = Price × Commission_Pct × Vendor_Trust × Tool_Bonus × Recurring_Bonus
```
Where:
- `Vendor_Trust` = 1.0 (trusted) / 0.5 (review) / 0.1 (skip)
- `Tool_Bonus` = 1.5 if tool keywords detected (AI, automation, CRM, funnel, etc.)
- `Recurring_Bonus` = 2.0 if recurring commission mentioned

Reuse `batch_notes.py` pattern (programmatic, no LLM) for consistent scoring.

---

## Action Priority

| Priority | Action | Owner | Target |
|----------|--------|-------|--------|
| P0 | Patch cron job `f5a70a01bf8a` deliver → telegram:1116052367 | Altair/Meghan | Day 1 |
| P0 | Verify 6:30am brief reaches Brian | Meghan | Day 1 |
| P1 | Deploy Blog Specialist agent on Alpha profile | Altair | Week 1 |
| P1 | Build Systeme.io UTM tagging for affiliate launches | Meghan/Altair | Week 2 |
| P2 | Adapt DealsDesk Buy Score → Launch Score engine | DealsDesk | Week 3 |
| P3 | First attributed affiliate commission tracked | Meghan | Week 4 |