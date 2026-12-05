# Email Intel Scour Prompt — Full Template

Use this prompt with Gemini to extract actionable intelligence from email content.

## Base Prompt

```
Analyze this email for actionable intelligence. Extract everything of value.

Email:
From: {from}
Subject: {subject}
Body: {body}

Extract and return as JSON with these fields:
- pricing_intel: any prices, deals, costs, or financial data
- vendor_intel: companies, products, services, vendor names
- opportunity_intel: business opportunities, launches, events, promotions
- lead_intel: people, contacts, prospects, organizations
- content_intel: topics, angles, trends, audience signals
- revenue_intel: revenue opportunities, payouts, commissions, sales
- infra_intel: hardware, systems, network, infrastructure changes
- decision_intel: things requiring a decision or action
- alert_intel: urgent items, deadlines, problems, warnings
- overall_value: high/medium/low — how valuable is this email to the ecosystem?
- recommended_action: what should be done with this email?

Format: valid JSON only. No commentary.
```

## Variations by Email Type

### Vendor/Supplier Email
Add: `- warranty_info: any warranty, RMA, or return policy details`
Add: `- delivery_timeline: expected delivery or shipping dates mentioned`

### Affiliate/Partner Email
Add: `- commission_rate: any commission or payout percentage mentioned`
Add: `- promo_code: any promotional codes or tracking links`

### Customer/Prospect Email
Add: `- intent_signal: strong/medium/weak — how likely is this person to buy?`
Add: `- pain_point: what problem are they describing?`

### Internal/Team Email
Add: `- action_required: what does Brian need to do?`
Add: `- deadline: any dates or time-sensitive items`

## Post-Processing Rules

1. If `overall_value` is "high", flag for immediate routing
2. If `alert_intel` has any items, broadcast to Telegram immediately
3. If `decision_intel` has items, send to Meghan via knowledge_bridge
4. If `pricing_intel` has items, insert into DealsDesk pricing_snapshots
5. If `lead_intel` has items, insert into Oliabo prospects pipeline
6. If `content_intel` has items, insert into altair.content_ideas
7. If `revenue_intel` has items, insert into revenue-vp pipeline
8. If `infra_intel` has items, insert into Altair inventory/alerts
9. If nothing actionable found, mark as `classification='noise'` and archive

## Red Flags

- Prices that seem too good to be true (counterfeit risk)
- Unbranded products without specs (quality risk)
- Requests for personal information (phishing risk)
- Attachments from unknown senders (security risk)
- Links to unfamiliar domains (malware risk)
