# Event Search Exhaustion — Detection & Response

When a city scout's web search returns zero new Oliabo-specific or relevant third-party events for 10+ consecutive cycles, the search source has **exhausted**. This is a normal phase in a city's prospecting lifecycle — not a failure.

## Detection

Track `consecutive_cycles_no_new_events` across cycles. Thresholds:

| Cycles | Label | Action |
|--------|-------|--------|
| 0-3 | Fresh | Normal search, query rotation optional |
| 4-7 | Soft exhaustion | Rotate queries, try different angles |
| 8-12 | Hard exhaustion | Stop searching, consolidate known events |
| 13+ | Critical exhaustion | Escalate to orchestrator for directive |

### Soft Exhaustion (4-7 cycles)

Rotate search queries. If you've been searching for "Oliabo Atlanta event", try:

- **Broader frame:** `Atlanta health wellness expo 2026`
- **Community frame:** `Atlanta fitness networking July`
- **Professional frame:** `Atlanta healthcare professional mixer`
- **Direct-selling frame:** `Atlanta network marketing opportunity event`
- **Venue frame:** `Grand Hyatt Buckhead events July 2026` (known event venue)

### Hard Exhaustion (8-12 cycles)

Stop querying for Oliabo-specific events. The city either:
- Has no Oliabo-hosted events in the near term (no dedicated brand presence)
- Has exhausted the web index's relevant third-party event listings

**Response:** Accept that third-party health/wellness/community events are the realistic pipeline. Flag the exhaustion in the cycle report's `event_discovery` section so orchestrators can decide whether to seed a new event.

### Critical Exhaustion (13+ cycles)

Include a clear escalation signal in the report payload:

```python
"event_exhaustion": {
    "consecutive_dry_cycles": 14,
    "level": "critical",
    "recommendation": "No Oliabo/third-party events found. Consider: (a) coordinating a new Oliabo-hosted event, (b) pivoting scout to alternate target city, or (c) switching to followup/influencer sweep."
}
```

## Why Exhaustion Happens

1. **Oliabo has no hosted events in that city** — The company only entered the US market in early 2026; most cities have zero dedicated events.
2. **Web search index limited** — DuckDuckGo/SearXNG/Google may not index every local Meetup or Eventbrite listing, especially for small events.
3. **Event window has passed** — After ~Jul 15, most August events haven't been posted yet. There's a natural lull period.
4. **Search queries hit a local optimum** — The same queries returning the same (stale) results because the search engine has cached them.

## What NOT to Do

- **Don't re-query the same pattern every cycle** — You'll get the same results and waste the web search budget. Cache known results.
- **Don't flag exhaustion as an error** — It's normal pipeline maturation. The scout should report it factually, not as a crisis.
- **Don't spam the orchestrator with identical "no new events" reports** — Distill to one line per cycle. Use `[SILENT]` if literally nothing changed.
- **Don't invent phantom events** — If the search returned nothing, report nothing. Never fabricate event listings.

## Relationship to Pipeline Phase

| Pipeline Phase | Event Search Behavior | Expectation |
|----------------|----------------------|-------------|
| **Discovery ramp** (bulk seeding, 0 → 100K+) | Aggressive — every cycle, multiple queries | Finding events is secondary to pipeline construction |
| **Enrichment phase** (email verification, scoring) | Moderate — every 3-5 cycles | Events being discovered confirm pipeline is viable |
| **Send phase** (email campaign active) | Low — every 5-7 cycles | Events are a nice-to-have; send engine is the primary action |
| **Mature pipeline** (420K+ leads, 100K+ sent) | Minimal — flag exhaustion | Pipeline has enough inventory; new events are extensions, not necessities |

Atlanta (as of Jul 13, 2026) is in **Send Phase** with **Mature Pipeline** characteristics:
- 420K+ leads seeded
- 146K sent (~27K in 11 hours)
- 41K email-verified (9.8%)
- 20 tracked events in DB
- Event search exhausted at 10+ dry cycles

The scout's primary value at this stage is **pipeline health monitoring** (send rates, email quality, score distribution shifts), not event discovery.

## Cross-City Reference

| City | Pipeline Status | Event Search Status | Notable |
|------|----------------|-------------------|---------|
| Atlanta | 420K leads, send phase | Exhausted (10+ cycles) | SCW MANIA Jul 31 is the next marquee |
| Chicago | 360K leads, send phase | May differ | Check city-specific logs |
| Nashville | 416K leads, pre-send | May differ | Wellness Summit Jul 27-30 |
| Edina | 1.3K leads, active | Small city, different event landscape | Joe M&G Jul 9 |

Each city should log its exhaustion count in its cycle reports so orchestrators can track fleet-wide patterns.
