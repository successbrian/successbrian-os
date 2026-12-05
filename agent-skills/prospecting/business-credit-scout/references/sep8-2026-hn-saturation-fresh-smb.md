# HN Saturation & Fresh SMB Mining — September 8, 2026

## HN Algolia Fully Saturated

As of this session (2026-09-08), HN Algolia comment search and Show HN + GitHub commit extraction are fully saturated as a prospecting source. All 30+ phrase variations tested yielded 0 new prospects after standard filtering (job posts, duplicates, corporate domains, bad names).

**Session Summary:**
- **Phrases tested**: 30+ variations across founder/owner targeted, business targeted, and prior phrase sets
- **Total hits processed**: ~1,300+ across all phrase variations
- **New prospects inserted**: 1 (Franco Zanolin <franco@traction.la> from `"revenue" "email me"`)
- **Duplicate rate**: ~38% historical alignment confirmed
- **Job post filter**: 237+ hits filtered as job-seeking/contractor language
- **Corp domain filter**: STARTUP_TLDS (.ai, .io, .dev, .app, .tech, .co) + CORP_DOMAINS active
- **Name derivation**: derive_name() function exercised extensively

**Only working prospect this session:**
| Name | Email | Source Phrase | DB Status |
|------|-------|--------------|-----------|
| Franco Zanolin | franco@traction.la | `"revenue" "email me"` | enriched |

**Source saturation confirmation:**
- HN Algolia comment search: Saturated — no new prospects viable via this source
- HN Show HN + GitHub: Rate-limited at 10 req/min; 24-author cap enforced; 0 finds in this session
- Reddit: IP-blocked (403 across all business/startup subreddits)
- Twitter v2: 401 without bearer token; SearXNG returns generic results only

**Recommended pivot:** Fresh SMB repo mining via clone scripts (scout_credit_clone*.py), not HN Algolia search.

## Fresh SMB Repo Mining — Sep 8, 2026 Results

**Bank #47** (credit_scout_github_fresh_bizcredit.py) mined 103 unique SMB repositories from GitHub Search API.

**Yield:**
- **Total unique valid emails**: 84 (after validation filtering)
- **Founder-grade candidates (grade>=2)**: 22
- **Successfully inserted**: 19 prospects (after filtering 3 low-quality)

**Quality breakdown:**
- Grade 2: 7 prospects (personal email provider + name match)
- Grade 1: 12 prospects (valid non-corporate/non-academic email)

**Top sectors:**
- Clinic management
- Salon booking
- Tutoring systems
- POS/invoicing
- Appointment booking

**Sample high-quality prospects:**
| ID | Name | Email | Source Repo | Grade |
|----|------|-------|-------------|-------|
| 288602138 | Akshit Agarwal | a.04agarwal@gmail.com | akshit397a/ClinicFlow | 2 |
| 288602139 | Kevin Ronn | kevin.ronn@outlook.com | Kevin-Ronn/open-salon | 2 |
| 288602140 | Mauricio Prym | mauricio.prym@gmail.com | mauricioprym-source/all-day-financial-builders | 2 |
| 288602141 | Pabasara Nisha | pabasara.nisha@gmail.com | nishadiyapage/Sunrise_Dental_Clinic | 2 |
| 288602142 | Sabudin Gusani | sabudin_gusani@hotmail.com | sabindingusani-prog/salon-booking-app | 2 |
| 288602143 | Sridevi Dhas | sridevi.dhas@gmail.com | roshinsthomas/clinic-management-system | 2 |
| 288602144 | Travas Vanja | travas.vanja@gmail.com | TravasVanja/BookingApp | 2 |
| 288602145 | Abdul Ahmad | abdulmoueedahmad@gmail.com | abdul15x/clinic-management-system | 1 |
| 288602146 | Abhishek Jadli | abhishekjadli5@gmail.com | abhijadli/In-house-POS-small-business | 1 |
| 288602147 | Alishba Naeem | alishbanaeem185@gmail.com | lishay7890/Events-Booking-System | 1 |

**Recommendations:**
1. **Run frequency**: Weekly for fresh prospect discovery (repos don't recycle quickly enough for daily)
2. **Query rotation**: Maintain list of 10-15 fresh SMB vertical queries, rotate to avoid re-mining same repos
3. **Validation monitoring**: Track rejection reasons to tune filters (academic vs corporate vs bot)
4. **Vertical expansion**: Add emerging service verticals (AI agent booking, automation services, etc.)
5. **Hybrid approach**: Combine with monthly GitHub bank runs for deeper historical coverage

## Two-Layer Cron Bug (Fleet-Wide Confirmation)

Confirmed fleet-wide across all agents: Two-layer cron bug pattern where:
- **Layer 1**: Scheduler appears healthy but produces no output despite valid keys (last_run_at stale since Jun 15 in dead-mlm)
- **Layer 2**: Followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking)

Any agent with "healthy but silent" cron must check BOTH layers before escalating.