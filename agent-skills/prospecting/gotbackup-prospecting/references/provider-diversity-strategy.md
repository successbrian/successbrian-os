# Provider Diversity Strategy (Cycle #365+)

## Tenure-Based Targeting

As of Cycle #365, the Got Backup pipeline has shifted from profession-based targeting to **tenure-based targeting** — using email provider age as a proxy for personal network depth.

### The Insight

Someone who has kept the same email address for 20-25+ years has a network of relationships that has survived job changes, moves, marriages, and life transitions. That network is qualitatively different from someone who got a Gmail address last year. In network marketing, relationship capital IS the business — and provider tenure is the best available proxy for relationship capital depth.

### Provider Tenure Tiers

| Tier | Providers | Tenure | Network Quality | Pipeline Priority |
|------|-----------|--------|-----------------|-------------------|
| **Diamond** | MSN (@email.msn.com) | 25+ years | Original internet adopters, pre-social-media networks | 🔴 RAREST — deploy immediately when found |
| **Platinum** | AOL (@aol.com) | 25+ years | Pre-Google identity, chat-room-era community builders | 🟡 High priority |
| **Gold** | Hotmail (@hotmail.com) | 20-25 years | Microsoft-era OGs, early web adopters | 🟢 Strong priority |
| **Silver** | Yahoo (@yahoo.com) | 15-20 years | Established professional networks | 🟢 Good priority |
| **Bronze** | ATT (@att.net), Live (@live.com) | 10-15 years | ISP-tied identity, regional networks | 🟡 Underexploited |
| **Standard** | Gmail (@gmail.com) | 0-15 years | Modern professional, digitally literate | 🟢 Default pool |

### Cycle #365: The Zero-Gmail Pivot

Cycle #365 deliberately deployed ZERO Gmail leads. Provider mix: MSN(1) + AOL(2) + Hotmail(5) + Yahoo(2). Every lead has 15-25+ years of network depth.

### MSN Provider Discovery

Weston Bryan (Cycle #365, #3452): `westonbryan@email.msn.com` — the `@email.msn.com` domain is the rarest provider type discovered in the entire pipeline. Original MSN Internet Access subscribers from the mid-1990s. These are the OGs of online community building.

### Faith Signal Mining (Cycle #365+)

David Salisbury (#3451, `worriorofgod@hotmail.com`) opened faith signal mining as a sub-strategy:
- Search patterns: `god`, `faith`, `bless`, `grace`, `amen`, `cross`, `church`, `pray`, `jesus`, `christ`, `spirit`, `holy`, `saint`, `lord`
- Faith-based network marketing is a massive subculture (Christian health/financial freedom circles)
- Got Backup's income protection message resonates with faith audiences: stewardship and preparation

### Known Depletions

| Surname/Pattern | Status | Confirmed |
|-----------------|--------|-----------|
| Park (Korean) | 🔴 0 email-bearing | Cycle #363 |
| Lee (Korean, Korean ethnicity) | 🔴 0 Korean email-bearing | Cycle #363 |
| Kang | 🔴 0 email-bearing | Cycle #365 |
| Han | 🔴 0 email-bearing | Cycle #365 |
| Song | 🔴 0 email-bearing | Cycle #365 |
| Oh | 🔴 0 email-bearing | Cycle #365 |
| Yoon | 🔴 0 email-bearing | Cycle #365 |
| Hwang | 🔴 0 email-bearing | Cycle #365 |
| Shin | 🔴 0 email-bearing | Cycle #365 |
| Arbonne/Herbalife/Amway in notes | 🔴 0 matches | Cycle #365 |

### Active Clusters

| Cluster | Total | Deployed | Remaining |
|---------|-------|----------|-----------|
| Kim (Korean) | 18 | 3 (16.7%) | 15 |
| Chang (Korean) | 16 | 4 (25%) | 12 |
| Choi (Korean) | ~3 | 2 (66%) | ~1 |
| Jung (Korean) | ~6 | 2 (33%) | ~4 |
| Cho (Korean) | ~2 | 1 (50%) | ~1 |

### people_unified Issue

Despite VACUUM ANALYZE completing on people_unified.people (204M rows, 335K dead tuples cleared), queries for nurse/teacher/health/education pipelines return 0 rows. Root cause unknown — needs schema audit. The `public.lead` table may not contain the expected pipeline tags, or the data may be in a different table/schema.
