# Hub Restart Observations — Atlanta Scout

The same A2A hub serves all city scouts. When the hub restarts or is
reconfigured, agent counts and fleet composition change dramatically.

## Observed: 2026-07-07 Hub Restart

During the 13:08 UTC cycle, hub/status showed:

| Metric | 09:34 UTC (pre-restart) | 13:08 UTC (post-restart) |
|--------|------------------------|--------------------------|
| Total agents | 66 | 16 |
| Active agents | 6 | 7 |
| Pending messages | 12,023 | 4 |
| Expired | 2,096 | 28 |

The hub went from 66 registered agents to 16 — a clear restart or DB reset.
Scenarios B/C recovery applied: agent oliabo-atlanta was stale, re-registration
was required, heartbeat worked after re-register. The near-miss variant
`olliabo-atlanta` also required re-claiming.

## Observed: 2026-07-12 Hub Restart (Cycles 124→125)

A double restart occurred between Cycle 124 (20:04 UTC, 71.4h uptime) and
Cycle 125 (20:34 UTC, ~36min uptime). By Cycle 126 (21:31 UTC, ~1.6h uptime)
the hub had recovered past the 3600s threshold.

| Metric | C124 (20:04, pre-restart) | C125 (20:34, post-restart) | C126 (21:31, recovered) |
|--------|--------------------------|----------------------------|-------------------------|
| Uptime | 257,000s (71.4h) | ~2,171s (36min) | 5,586s (1.6h) |
| Known agents | 12 | 12 → 12 | 12 |
| Active agents | 11 | 12 | 11 |
| Pending msgs | ~1,500 | 1,881 | 1,989 |
| Agent status | active | re-registered | active (no re-reg needed) |

**Key difference from Jul 7 restart:** The agent survived without re-registration
by C126 because the hub had already recovered past 3600s. This is a new data
point — hub restarts do NOT always require re-registration if enough time
passes before the next cycle runs. The `uptime < 3600s` check in the cycle
script correctly prevented a stale re-registration attempt.

**Pending message queue spike:** The queue jumped from ~1,500 to 1,989 (+489)
over the restart window — a ~33% increase. This is consistent with delivery
backlog accumulating while agents re-register and agents that never came back
leave stranded broadcast noise in the queue.

**Automated pipeline continued during restart:** The scraper leads count grew
+97 (11,447→11,544) between 21:27 and 21:31 UTC, demonstrating that the
lead-scraper pipeline (running on separate infrastructure) is unaffected by
hub outages.

## Implications for Atlanta Scout

- **Every cycle must re-check hub uptime.** If hub/status shows < 3600s uptime,
  all agents are potentially stale-registered — force re-registration regardless
  of rpc.discover appearance. If hub uptime is > 3600s but was recently below
  that threshold, the agent may have survived without re-registration — verify
  via agents/list status rather than re-registering unconditionally.
- **Orchestrator reachability changes.** Pre-restart, all 3 orchestrators were
  reachable (altair, meghan-alpha, oliabo-lead). Post-restart, only meghan-alpha
  remained. Orchestrators not on the new hub instance should be pruned from the
  report list without error-spamming.
- **Pipeline data is unaffected** — it lives in people_unified (Postgres), not
  on the A2A hub.
- **State file survives** — if the state file lives on local disk (not the hub),
  prior pipeline counts and consecutive-zero tracking persist through hub
  restarts. Verify this by checking `.pipeline_state.json` after a restart.
