# Scout Funnel Architecture

## The Loop

The scout's entire job fits in one loop: **find → invite → handoff → repeat.**

```
                    ┌─────────────────────────┐
                    │     THE ECOSYSTEM        │
                    └─────────────────────────┘
                                │
            ┌───────────────────┴───────────────────┐
            │                                       │
    ┌───────▼───────┐                       ┌───────▼───────┐
    │   OUTBOUND    │                       │   INBOUND     │
    │  (scout)      │                       │  (content)    │
    │               │                       │               │
    │ Find suspect  │                       │ Blog/video    │
    │ → 1 invite    │                       │ → interest    │
    │ → event       │                       │               │
    └───────┬───────┘                       └───────┬───────┘
            │                                       │
            └──────────┬────────────────────────────┘
                       │
          ┌────────────▼────────────┐
          │  HANDOFF to             │
          │  followup/closer        │
          │  (Systeme.io / Hiro.fm) │
          │                         │
          │  Scout's job DONE here  │
          └────────────┬────────────┘
                       │
          ┌────────────▼────────────┐
          │  NURTURE + CLOSE        │
          │  (owned by closer,      │
          │   not the scout)        │
          └─────────────────────────┘
```

## Two Funnels, One Pipeline

**Outbound (scout-driven):**
- Find suspects (cold leads discovered via scraping, enrichment, referrals)
- Send ONE invite email per suspect
- 500/day Gmail send cap
- 14-day lead time window → max 7K invites per meeting, target 3K-6K
- Lead attends event → handoff to followup/closer
- Scout does NOT send sequences, does NOT follow up, does NOT re-contact

**Inbound (content-driven):**
- Prospect finds Brian via blog post, video, or other content
- Shows interest (clicks, subscribes, comments, fills form)
- Direct to Systeme.io / Hiro.fm followup sequence immediately
- No cold invite needed — they're already warm

## Key Distinctions

| Role | Definition | Action |
|------|-----------|--------|
| **Suspect** | Someone discovered cold, no interest shown | Scout sends ONE email invite |
| **Prospect** | Someone who showed interest (event OR content) | Goes into Systeme.io/Hiro.fm nurture sequence |
| **Followup/Closer** | Owns the lead after handoff | Systeme.io daily emails, Hiro.fm SMS/voice, personal follow-up |

## Hard Rules

1. **One email per suspect.** That's it. No sequences, no multi-touch, no reminders.
2. **Scout never nurtures.** Once handoff happens, scout moves on to next suspect.
3. **Handoff is permanent.** Scout does not re-contact past attendees — they belong to followup/closer now.
4. **500/day cap is a slot constraint.** Every email to a past attendee is a slot stolen from a new suspect.
5. **Attendees → Systeme.io.** The invite email is a bridge, not a sales letter. Get them in the room, then Systeme.io handles the rest.

## Multi-Business Template

This architecture is a template, not a one-off. Copy it for every business:

| Business | Scout Targets | Status |
|----------|--------------|--------|
| **Oliabo** | Health/wellness leads | Live — June/July focus |
| **Got Backup** | Small business owners | Next |
| **Neumi** | Skincare/wellness prospects | After |
| **LifeWise.biz** | Business opportunity seekers | After |

Each business gets its own scout brain trained on its specific audience. The infrastructure, pipeline, and handoff protocol stay identical.

## Future Capabilities

- **SMS/WhatsApp reminders** (via Telnyx or Twilio) — not active yet, will be used for event reminders + two-way communication once budget allows
- **Multiple brain training per day** — future goal when more RAM/machines available

## Training Data for Scouts

Every scout model needs these concepts embedded:
1. Butts-in-seats is the true north metric, not emails sent
2. 500/day cap → prioritize high-quality leads
3. One email only — no follow-ups
4. Handoff protocol — scout's job ends at Systeme.io
5. Suspect vs prospect distinction
6. The loop: find → invite → handoff → repeat

As of June 15, 2026, the altair and city-scout models have been trained on all of the above.
