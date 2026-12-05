# Cycle #216 — Psychology Today Page 13 Rate-Limit Recovery + FL Expansion

**Date:** 2026-08-08 | **Heartbeat:** #216 | **Deployed:** 10 (#2193-#2202) | **Total:** 594 → 604

## PT Page 13 — Rate-Limit Recovered

Pages 13-16 were deferred in #214-#215 after 2 consecutive HTTP 429 responses. In #216, the listing page for page 13 loaded successfully with 10 above-carousel therapists.

**Above-carousel (10 cards):**
| Name | Credentials | Status |
|------|------------|--------|
| Lucinda Moody | MSW, LICSW | Already deployed |
| Anna Weiland | LICSW, 1 Endorsed | **FRESH → #2193** |
| Ruth Grambush | MA, LMFT, 2 Endorsed | Already deployed |
| Sarah Krohn | LICSW | Already deployed |
| Brenda Hightshoe | LPCC, 15+ years | **FRESH → #2194** |
| Sonja Benson | PhD, LP, 1 Endorsed | Already deployed |
| Elliott Manago-Lawler | LICSW, PMH-C | Already deployed |
| Larry Suess | MA, LP (Online Only) | Already deployed |
| Julia Hutchinson | MSW, LICSW, 2 Endorsed | **FRESH → #2195** |
| Mo Laschen | MA, LPCC | Already deployed |

**Below-carousel:** Mollie B. Jonart (MA, LPCC, Verified, 5 Endorsed) → #2196, Steve Peterson → #2197

**Cross-reference technique used:** `search_files(pattern, output_mode='count')` for each name individually. Count=0 = fresh. Used `search_files(pattern='First.*Last', output_mode='count')` for compound name fallback.

## Rate-Limit Asymmetry Discovery

**Critical finding:** Psychology Today rate-limiting is ASYMMETRIC:
- **Listing pages** (e.g., `?page=13`): Recovered after 2-cycle cooldown. Loaded successfully in #216.
- **Profile pages** (individual therapist URLs): Still return HTTP 429 even when listing pages work.

**Implication:** After a rate-limit event, listing pages recover first. Profile pages require additional cooldown. When a therapist's phone number is only available on their profile page (below-carousel image-only entries), phone extraction must be deferred or done via alternative methods.

## FL Real Estate — City Discovery Technique

**City pool depth problem:** With 72 cities already deployed, many top-30 cities by agent count are exhausted. The technique from #215 (pick 5 from city-count query, cross-reference all 5, replace deployed ones) needed multiple rounds:
- Round 1: 6 cities checked → all already deployed (Aventura, Coral Gables, Winter Garden, Homestead, Plantation, Pembroke Pines)
- Round 2: Checked medium-pool cities (20-24 agents) → found 5 fresh: Davie (24), Windermere (23), Spring Hill (23), Stuart (21), Lakes (20)

**Lesson:** As penetration exceeds 10%, standard top-30 cities are mostly deployed. Shift to medium-pool cities (20-25 agents) and use `search_files` output_mode=content to distinguish deployed entries from cycle-summary mentions.

## Oliabo Q65-75 Pool Discovery

A query for remaining oliabo_leads prospects revealed **15 undeployed candidates at Q65-75** — previously thought consumed:
```sql
SELECT id, full_name, email, phone, location_city, location_state, quality_score, notes
FROM oliabo_leads
WHERE id NOT IN (deployed_ids) AND quality_score >= 50
ORDER BY quality_score DESC;
```

Key prospects include Hy-Vee corporate RDs (Asplin Q75, Burnison Q75 — verified emails), private practice dietitians (Dewall Q75, Whitesell Q75, Kling Q70), and a chiropractic physician (Dr. Frega Q70). This pool is HIGHER quality than the Q50 sweep from #215 and was missed because prior queries used a narrower deployed_id exclusion list that didn't account for all deployed wellness leads.

## n8n Enrichment Pipeline Intel

- **n8n Community Edition: FREE** (self-hosted, open-source) — includes all 400+ integrations, unlimited users/workflows
- **Starter:** $20/mo (2.5k executions, hosted)
- **Pro:** $50/mo (10k executions)
- **Community Edition can be deployed on K11** and wired to Apollo.io free tier for email enrichment
- **87 FL leads now pending enrichment** — the n8n CE path is the $0 solution

## Insertion Script — Proven Pattern (Cycle #216)

The `write_file` + `terminal("python3 /tmp/gb_insert_cycleNNN.py")` pattern worked correctly:
1. `cp leads-found.md leads-found.md.bak.cycle216` — backup first
2. Reverse-scan for last `|||||| ` line to find insertion point
3. Walk forward past blanks/separators to find old_content_start
4. Build: `lines[:insertion] + new_lead_lines + cycle_summary + lines[old_content_start:] + generator`
5. Verify: 6-pipe count = expected, 7-pipe count = 0, first entry unchanged
6. `patch` the header lines 3-4 for cycle number, count, description

**All-ASCII in Python strings is MANDATORY** — no em dashes, curly quotes, or Unicode punctuation.
