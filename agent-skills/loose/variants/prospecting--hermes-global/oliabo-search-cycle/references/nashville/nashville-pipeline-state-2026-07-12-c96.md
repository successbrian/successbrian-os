# Nashville Pipeline State — Jul 12, 2026 (C96)

Captured from A2A cycle runner on 2026-07-12T07:03:53Z.

## Core Metrics

| Metric | Value | vs C93 |
|--------|-------|--------|
| **Pipeline Total** | **396,370** contacts | No change |
| **Status Breakdown** | 100% `suspect` (396,370) | Unchanged |
| **Missing City** | 378,038 / 396,370 (95.4%) | Unchanged |
| **Missing State** | 378,038 / 396,370 (95.4%) | Unchanged |

## Scoring Snapshot

### Front 5K (rows 0–4999)
| Metric | Value |
|--------|-------|
| Avg lead_score | **68.4** (changed from null in C93 — LIMIT non-determinism) |
| Total sampled | 5,000 |
| Unscored (NULL) | **4,338 (86.8%)** |

### Deep 5K (offset 300,000 — rows 300K–304,999)
| Metric | Value |
|--------|-------|
| Avg lead_score | **55.0** |
| Total sampled | 5,000 |
| Unscored (NULL) | **4,792 (95.8%)** |

## Enrichment Signal (people.people.status)

| Status | Count | % of Pipeline |
|--------|-------|:-------------:|
| verified_msv | 108,210 | 27.3% |
| (null) | 93,062 | 23.5% |
| suspect | 76,894 | 19.4% |
| discovered | 50,821 | 12.8% |
| migrated_clean | 29,360 | 7.4% |
| new | 28,903 | 7.3% |
| enriched | 6,320 | 1.6% |
| no_contact_found | 2,478 | 0.6% |
| bad | 322 | 0.1% |

**Total enriched+verified+migrated:** **143,890 (36.3%)** — consistent with prior cycles.

## Top Sources (sample of 1000)

| Source | Count |
|--------|-------|
| `migrated_clean:nashville_tennessean` | 951 |
| `migrated_clean:pipeline_leads|nashville_scout` | 30 |
| `migrated_clean:echovita` | 6 |
| `migrated_clean:nashville_obituary` | 6 |
| `migrated_clean:nutrition_hot_list` | 5 |

Note: This sample slice shows multiple sources unlike C93's msv_verified-only slice — LIMIT non-determinism in un-ordered table.
