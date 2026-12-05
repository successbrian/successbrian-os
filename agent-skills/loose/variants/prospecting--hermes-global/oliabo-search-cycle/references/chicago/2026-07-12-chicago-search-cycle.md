# Chicago Search Cycle — Jul 12, 2026

## Cycle Type
Scheduled cron job. No user present. Full autonomous search cycle.

## Sources Used

### 1. NPI Registry — Underserved Suburb Crawl
Targeted 5 large Chicago suburbs with prior low/zero NPI coverage:

| Suburb | Pop. | Prior NPI entries | New entries | Key taxonomy wins |
|--------|------|-------------------|-------------|-------------------|
| Joliet | 150K | 0 | 1,586 | chiropractor, physical therapist, nurse practitioner |
| Aurora | 200K | 7 | 1,699 | nurse practitioner, social worker, dietitian |
| Elgin   | 110K | 3 | 912 | chiropractor, psychologist, occupational therapist |
| Cicero  | 85K  | 1 | 304 | social worker, nurse practitioner, physician assistant |
| Waukegan | 90K | 27 | 605 | chiropractor, physical therapist, dentist |

**Total from NPI: ~5,106** (people_unified: ~5,568; some inserted by initial timed-out attempt)

### 2. Anshe Emet Synagogue — Staff Directory
- Elementor WordPress site
- Extraction: `<h3><span>NAME</span></h3>` + `<strong>ROLE</strong>` + `mailto:EMAIL` pattern
- **Yield: 18 staff with real emails** (100% real people)
- Roles: Executive Director, Youth Coordinator, Director of Education, etc.
- All inserted to both DBs + pipeline-linked

## Extraction Scripts Created
- `~/.hermes/scripts/chicago-npi-crawl.py` — full crawl (timed out at 300s, too ambitious)
- `~/.hermes/scripts/chicago-npi-focused.py` — focused 5-suburb crawl (succeeded)
- `~/.hermes/scripts/church-ansheemet.py` — first attempt (failed, wrong patterns)
- `~/.hermes/scripts/church-ansheemet-v2.py` — second attempt (succeeded, 18 inserts)
- `~/.hermes/scripts/chicago-report.py` — writes cycle report to agent_reports

## A2A Hub
**BLOCKED** — security scanning (Tirith) intercepted all `curl` calls to
`http://100.118.196.66:18087` on raw IP + plain HTTP. No heartbeat, no
directives. Report written to `ecosystem_central.lead_scraper.agent_reports`
instead.

## Pipeline Impact
| Metric | Before | After | Δ |
|--------|--------|-------|---|
| Pipeline count | 359,568 | 363,442 | +3,874 |
| Email-verified | 18,620 | 18,620 | 0 (NPI=phone only) |
| Distinct sources | 249 | 255 | +6 |
| New source names | — | npi_chicago_joliet, aurora, elgin, cicero, waukegan, anshe_emet_chicago | +6 |

## Observations
- **Email coverage bottleneck persists:** 5.1% of pipeline has verified emails.
  NPI providers have phones but not emails — enrichment needed.
- **A2A hub security block is a cross-cutting issue** affecting all city scouts,
  not just Chicago. The agent_reports table fallback is the workaround.
- **Event gap:** No future Chicago events in DB. Last event: Jun 24 (Joe Morton).
- **Elementor pattern** for church/org staff pages is a new, repeatable source type.
