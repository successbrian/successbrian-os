# Scout Outreach Correction (Jun 15-16, 2026)

## The Correction

Brian corrected my understanding of the outreach funnel multiple times in one session. These corrections are the highest-signal training data and should be embedded in altair + city-scout models.

## Original (Wrong) Assumptions
- Email sequences with multiple touches
- $5 deposit to reduce no-shows
- Multi-touch followup sequences for cold leads
- Deposit-based commitment strategy

## Corrected Model

### One Email Per Lead
Each suspect gets ONE invite email. Not a sequence, not follow-ups. The 500/day Gmail cap is the hard constraint. With 14-day lead time, max capacity is 7,000 invites per meeting (500 × 14). Target: 3,000-6,000 people per meeting.

### Outbound vs Inbound
- **Outbound (scout):** Find suspect → one invite email → event → Systeme.io handoff
- **Inbound (content):** Blog/video → interest → Systeme.io nurture sequence

### Suspect vs Prospect
- **Suspect:** Someone we identify cold — gets one invite email
- **Prospect:** Someone who showed interest (attended event OR engaged with content) — goes into Systeme.io followup sequence

### Scout Handoff
Scout's job: find → invite → handoff → repeat. Scout NEVER nurtures, follows up, or closes. Once a suspect attends an event or a prospect goes to Systeme.io, the scout's job is done. The followup/closer (Systeme.io pipeline) owns them from there.

### Handoff Destination
- **Systeme.io** — $99/mo paid plan. API available: `POST /api/v2/contacts` + `POST /api/v2/automation/{id}/contacts`
- **Hiro.fm** — Also available for followup sequences
- Once in either system, the lead is owned by followup/closer, not the scout

### Future: SMS/WhatsApp
Not yet available. When more money comes in, Telnyx or Twilio for:
- Event reminders
- Two-way communication (leads can text Brian)
- NOT for cold sending — only engaged prospects

### Multi-Business Template
This pipeline copies for every business:
1. **Oliabo** (current — June/July)
2. **Got Backup** (next)
3. **Neumi** (after)
4. **LifeWise.biz** (after)

Each gets its own scout brain with different targeting criteria. Infrastructure stays the same.

## Why This Matters for Training

- The scout model needs to understand: one email only, 500/day cap, handoff is mandatory, never nurture
- The altair model needs to understand: this is a template for multiple businesses, not an Oliabo-specific system
- Corrections are the highest-value training signal — embed them immediately, not batched
