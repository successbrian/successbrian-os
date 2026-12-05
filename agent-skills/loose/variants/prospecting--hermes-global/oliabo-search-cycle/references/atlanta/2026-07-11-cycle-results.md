# Atlanta Scout Cycle Results — 2026-07-11 20:36 UTC

## A2A Hub
| Metric | Value |
|--------|-------|
| Agent status | `active` (no re-registration needed) |
| Hub uptime | 48.9h (stable) |
| Agents on hub | 10 known, 10 active |
| Pending queue | 791 messages |
| Inbox for oliabo-atlanta | 0 pending |
| `meghan-alpha` | ✅ On hub — report sent |
| `altair` | ❌ Not on hub — skipped |

- No name variant threats detected
- 5 Oliabo fleet agents on hub

## Pipeline Audit — `oliabo_atlanta`

### people.pipelines (send-engine source of truth)
- **Total leads:** 407,959 (10× increase from 40,068 on Jul 7)
- **Email coverage:** 41,211 (10.1%) — improved but 90% unverified
- **Emails sent:** 78,589
- **Score distribution:** Empty (raw seed — scores not computed; expected per pitfall #11)

### Enrichment Progress (people.people.status)
| Status | Count |
|--------|-------|
| (null/empty) | 163,152 |
| suspect | 145,054 |
| enriched | 43,574 |
| migrated_clean | 34,862 |
| discovered | 9,635 |
| verified_msv | 5,037 |
| no_contact_found | 3,803 |
| new | 2,642 |
| bad | 155 |
| hallucinated | 45 |

### Raw Discovery Inventory
- **ecosystem_central.lead_scraper.oliabo_leads (city=Atlanta):** 11,134 leads

## Upcoming Atlanta Events (18 active in DB)

### Next 30 Days
| Date | Event | Venue |
|------|-------|-------|
| Jul 15 | Healthcare & Business Networking — Midtown | The Whelan |
| Jul 16 | Black Health Connect Q3 Mixer | Retreat by TGS |
| Jul 17 | The Reset with Dr. Sherry | Station 11 |
| Jul 18 | Lee Haney Games 2026 | GA Int'l Convention Center |
| Jul 23 | Black in Wellness ATL Meet-Up | Dr. Scofflaw's at The Works |
| Jul 25 | Sweet 16th Atlanta Ice Cream & Wellness Festival | Piedmont Park |
| Jul 25 | SOULWAVE Music & Wellness Festival | Smith Family Ranch, Stockbridge |
| **Jul 31** 🏆 | **SCW Atlanta MANIA Fitness Pro Convention** | **Grand Hyatt Buckhead** |

### Full Calendar (through Nov 2026)
| Date | Event | Venue |
|------|-------|-------|
| Aug 5 | Healthcare & Business Networking — Ladybird Grove | Ladybird Grove & Mess Hall |
| Aug 15 | Women's Wellness & Wealth Expo & Retreat | Atlanta |
| Aug 29 | Longevity, Wellness & Biohacking Expo — Atlanta Edition | Atlanta |
| Sep 12 | Black Men Wellness Day Atlanta 2026 | Venue TBD |
| Sep 16 | Health Connect South 2026 Annual Gathering | Georgia Aquarium |
| Sep 18 | BioFest Atlanta | Evergreen Marriott, Stone Mountain |
| Sep 18 | Runningman Festival 2026 | Kingston Downs, Rome |
| Oct 10 | Community Wellness Day — Newnan | Courthouse Square |
| Oct 24 | 12th Annual Healthy Living Expo | Dunwoody |
| Nov 10 | Sandy Springs Senior Expo | Sandy Springs |

## ⭐ SCW Atlanta MANIA Intel (Jul 31 - Aug 2)
- **Venue:** Grand Hyatt Atlanta in Buckhead (3300 Peachtree Rd)
- **Organizer:** SCW Fitness Education (Deerfield, IL)
- **Type:** 3-day fitness professional convention with certifications
- **Credits:** Up to 20 CECs/CEUs (NASM, ACE, ACSM, AFAA, AEA, SCW)
- **Expected attendance:** 50,000
- **Flags in DB:** has_evoo=true, has_flex=true
- **SCW site:** Cloudflare-protected — use web_search for intel, not curl/browser
- **LinkedIn:** SCW promoted "new presenters" for this event recently
- **Sponsorship page:** scwfit.com/atlanta/discounts/ (live)

## Key Observations
1. Pipeline explosion from 40K to 408K between Jul 7-11 — bulk seeding completed
2. Email coverage at 10.1% — the primary bottleneck for sending capacity
3. 78,589 sent to date — send engine actively working this pipeline
4. 163K+ unenriched leads — Vera/MSV enrichment has a long tail ahead
5. Zero pending A2A directives — orchestrator has not issued new orders
6. Hub pending queue at 791 — elevated but stable
