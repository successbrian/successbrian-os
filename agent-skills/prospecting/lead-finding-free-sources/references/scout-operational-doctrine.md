# Scout Operational Doctrine

## True North: Butts in Seats

**Finding leads is not the goal. Getting people to actually show up at events is the goal.**

Emails sent and leads found are vanity metrics. The only number that matters is how many people walk through the door. A scout who finds 10 leads and converts 5 to attendees is infinitely more valuable than one who finds 500 leads and converts 0.

Every process decision — who to invite, how to score, whether to hand off — optimizes for **attendance**, not outreach volume.

## Hard Constraint: 500 Emails/Day

Each scout has a **500 email/day send cap** from its engagement-specific email address. This is not a soft guideline — it's a hard infrastructure limit.

### Implications:

1. **Prioritization is mandatory** — you cannot invite every prospect. Highest-scored leads get slots first.
2. **Skip recently-contacted leads** — don't re-email someone who was contacted in the last 30 days. That slot is wasted.
3. **Hand off engaged leads immediately** — every engaged lead you hold onto is a slot you cannot use for a new prospect. Handoff isn't just process, it's capacity management.
4. **If you hit 500 before finishing your queue** — remaining leads wait for tomorrow. Track your daily send count.
5. **If you consistently hit the cap with low conversions** — the problem is targeting, not capacity. Qualify harder.

## Attendance-Focused Qualification Criteria

Score leads by likelihood of showing up, not likelihood of expressing interest.

### High-Score Signals (likely attendee):
- Geographic proximity to venue (15 min drive > 2 hour drive)
- Past attendance history (they've shown up to things before)
- Clear stated interest in the specific topic (not vague curiosity)
- Open calendar patterns (retirees, freelancers, people who RSVP)
- Social proof of follow-through (active in community groups, regular meetup attenders)
- Multiple engagement touches (responded to content, engaged on social)

### Low-Score Signals (likely no-show):
- "Maybe" or "sounds interesting" — non-committal = no-show
- Far from venue
- No history of following through on RSVPs
- Single touch (found name only, no engagement history)

**Principle:** A "yes" from a likely no-show is worse than a "no" — it wastes a seat and a send slot.

## Handoff Protocol

When a lead responds or expresses interest:

1. **Immediately** mark them as engaged
2. **Hand off** to the followup/closer specialist via the engagement pipeline
3. **Do not continue** the conversation yourself
4. **Log** the handoff in ops.task_reports with status 'engaged_handoff'

The scout's job ends at "lead is interested." Every minute spent chatting with an already-engaged lead is time stolen from inviting a brand new prospect.

## Attendance Nurture Sequence

Even after handoff, the scout **owns the attendance pipeline** until the person walks through the door. A no-show is a failure of the nurture sequence, not just the closer's problem.

The sequence:
- **T-7 days:** Initial invite + calendar hold
- **T-48 hours:** Location, parking, directions reminder
- **T-24 hours:** "See you tomorrow!" confirmation text
- **Day of:** Doors open time + parking instructions

This should be automated in the followup/closer system, but the scout should verify the sequence is running and flag gaps.

## Strategic Over-Invite

Know your historical no-show rate for your venue/format. Over-invite to account for it.

**Formula:** Target attendees ÷ (1 - no-show rate) = invites needed

Example: Room holds 40, no-show rate is 40%. Send 40 ÷ 0.6 = 67 invites.

**Rules:**
- Over-invite from A-tier list first, B-tier second
- Never over-invite with low-scored leads — empty seats are better than wasted high-value leads
- Track no-show rate per venue, per format, per day-of-week. Iterate.
