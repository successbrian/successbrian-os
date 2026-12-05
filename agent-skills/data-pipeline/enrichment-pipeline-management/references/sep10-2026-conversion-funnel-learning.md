# Sep 10 2026 Conversion-Funnel Learning

## Observed overnight cohort

The lead-enricher 8am dream measured the 00:00–08:00 CDT cohort as distinct people first, then contact rows:

- 8,378 raw people with first and last name.
- 721 people with any email or phone appended (8.61%).
- 703 people with contact plus occupation (8.39%).
- 117 people with email; 684 with phone.
- 0 defensibly qualified contacts: all 123 cohort email rows remained `validation_status=pending`, and the phone feed contained 802 rows but only 625 distinct numbers, with 269 duplicate rows and one number reused by as many as 14 people.

## Method interpretation

- MSV lookup resolved 2,092 of 2,116 tasks (98.9%) and landed 2,541 email rows plus 8,641 phone rows, but produced zero validated cohort emails. This is a finder metric, not a validation or revenue metric.
- Holehe batch tasks reported at least one platform hit on 670 of 717 tasks (93.4%), but 987 of 1,955 checked emails were rate-limited and the worker prioritizes already-valid addresses. Do not present 93.4% as a raw-email hit rate.
- Vera, Thatsthem, verified-MSV, and generic `enrich` had zero completions in the window. A running process or a large pending queue is not a working conversion path.
- Lifetime outreach evidence was 633,296 sends, 92 opens, 4 clicks, 3 replies, 539 bounces, zero overnight events, and zero measured customers; 132,742 invite rows remained unsent.

## Operating rule

Track one immutable cohort through:

`raw person → contact appended → validated contact → sent → delivered → open → reply → booking → revenue`

Always show distinct-person denominators beside row counts. Keep finder, validator, and sender hit rates as separate SLOs. Treat `preverified`, `pending`, and candidate append volume as intermediate states, never as qualified contacts. Retire or explicitly repair zero-completion paths instead of counting their pending backlog as progress.

## Related ingestion guardrails

- Default missing occupation to `unknown` at scout ingestion; never allow NULL to block routing.
- Reject placeholder/reused phone values before persistence.
- Preserve source URL, contact type, confidence, and identity keys (name + city + state, with zip when available).
- Do not use name-only matching for identity resolution.
