# Fleet Health Trend Analysis

Tracking the A2A hub fleet's active agent count over time. All city scouts and pipeline agents share this hub, so fleet health is a shared signal.

## Nashville-Centric View (C100–C107)

| Cycle | Date (UTC) | Active | Known | % Active | Delta | Notes |
|:-----:|:-----------:|:-----:|:-----:|:--------:|:----:|-------|
| C100 | Jul 12 ~19:35 | 12 | 12 | 100% | — | Peak — hub recently restarted |
| C101 | Jul 12 ~23:09 | 11 | 12 | 92% | −1 | First drop |
| C102 | Jul 13 ~? | 8 | 11 | 73% | −3 | Sharp decline |
| C103 | Jul 13 ~08:09 | 7 | 11 | 64% | −1 | Trough (first) |
| C104 | Jul 13 ~13:00 | 11 | 11 | 100% | +4 | Full rebound |
| C105 | Jul 13 ~09:32 | 8 | 11 | 73% | −3 | Second decline |
| C106 | Jul 13 ~15:05 | 7 | 11 | 64% | −1 | Return to trough |
| C107 | Jul 13 ~11:31 | 9 | 11 | 82% | +2 | Partial rebound |
| C108 | Jul 13 17:05 | 10 | 11 | 91% | +1 | Back above 80% |
| C109 | Jul 13 20:31 | 9 | 11 | 82% | −1 | One agent dropped; 68th+ cycle with zero directives |

> **Note:** The cycles are numbered sequentially but elapsed time varies between cycles due to cron scheduling.

## Observed Pattern

```\nC100 ████████████ 12/12  ← Peak (post-restart)\nC101 ██████████▌  11/12  ← −1\nC102 ███████▌     8/11   ← −3, sharp drop\nC103 ███████      7/11   ← Trough\nC104 ███████████  11/11  ← Full rebound (+4)\nC105 ████████     8/11   ← −3, second decline\nC106 ███████      7/11   ← Back to trough\nC107 █████████    9/11   ← Partial rebound (+2)\n```

## Key Insights

1. **The fleet has NOT sustained peak health since C100.** The C104 rebound was temporary — the fleet returned to trough within 2 cycles each time.

2. **Two distinct decline periods:** C101→C103 (lost 5 agents over 3 cycles) and C104→C106 (lost 4 agents over 2 cycles). Both follow a C100/C104 "peak" that was likely hub-restart-related.

3. **Active agents rarely stay active.** The maximum sustained active count is ~8 (seen in C102 and C105). Peak counts (11–12) are transient and followed by decline.

4. **Known agent count dropped from 12→11.** One agent (identity unknown) was removed from the roster between C101 and C102 and never returned. The 11 known agents are now stable.

## Implications for City Scouts

- **Do not rely on other agents being present.** The hub may show 7/11 active at any given time. Orchestrators may come and go.
- **Always re-register on every cycle** (Scenario D in a2a-communication pitfall #12 is the normal state for infrequent cron schedules — TTL is 120s but cycles are hours apart).
- **Report to all configured orchestrators every cycle.** One may be reachable when another is not.
- **Watch for sustained drops below 6 active** — that would indicate a systemic hub or network issue, not normal variance.
- **Cross-check orchestrator reachability via `rpc.discover`** before sending reports. Agents absent from `agents_known` cannot receive messages regardless of `message/send` return value.

## Fleet Members (11 Known as of C106)

| Agent | Role | Observed Status Pattern |
|-------|------|------------------------|
| instagram-scraper | Scraper | Intermittent |
| mavity-zero | Unknown | Intermittent |
| meghan-alpha | Orchestrator | ✅ Always reachable |
| oliabo-drjerry-zoom | Scout | Intermittent |
| oliabo-edina | Scout | Intermittent |
| oliabo-nashville | Scout (self) | Active when cycle runs |
| watchdog-node-zero | Watchdog | Intermittent |
| lyra | SBOS-level | Intermittent |
| oliabo-atlanta | Scout | Intermittent |
| oliabo-chicago | Scout | Intermittent |
| real-estate-lead | Pipeline | Intermittent |

Only **meghan-alpha** has been consistently reachable across all cycles.
