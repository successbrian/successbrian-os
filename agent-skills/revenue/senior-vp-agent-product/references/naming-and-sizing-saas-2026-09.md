# Naming convention + sizing-engine SaaS (2026-09-16)

Two late-session decisions to fold into SKILL.md when next edited.

## Naming convention (ship-safe names)

- **Altair + Lyra = FIXED shippable brand names.** Every user's daily talking agent is named
  Altair; Lyra is the headless OS operator. Like Alexa/Siri — the names ship with the product,
  so docs/tutorials/community share one language.
- **CEO = user-named.** Brian's CEO agent is "Meghan" (his daughter); users name their own —
  one act of personalization on top of a branded foundation.
- **Model fleet (Chuck/Penny/Morpheus/Shakespeare/Prometheus) = fixed brand.**
- **NEVER use "brian" in public code/tables/scripts — use "user"/"owner".** Internal tables,
  scripts, features must be generic (`user_daily_log`, not `brian_daily_log`) so they ship to
  GitHub with zero personal leakage. "Altair" (agent brand) stays; "brian" (the person) never
  appears in anything public. Applied this session: `brian_daily_log`/`brian_log.py` renamed to
  `user_daily_log`/`user_log.py`.

## Sizing-engine SaaS (first SCALABLE product — software, not time-for-money)

A system that figures out a user's ACTUAL need: how many Chuck/Penny/Morpheus instances their
workload requires + the exact hardware/build. This is the first non-time-for-money product
(unlike coaching + custom builds which cap at Brian's hours).

**Two-step moat split (the key insight — "never sell arithmetic"):**
- RESTAURANT = the WORKLOAD→FLEET mapping: leads/day, peak concurrency, latency SLA,
  retry/failure tolerance, queue depth → instance count. This is judgment + telemetry data,
  defensible, only Brian has it.
- RECIPE = the FLEET→HARDWARE arithmetic: public model RAM sizes (Chuck Q8 ≈ 2.7GB, Penny ≈
  5.4GB, Morpheus ≈ 13GB) summed + headroom. Trivially derivable by anyone — do NOT try to
  sell this.

**Never sell arithmetic — sell the judgment + data that make it correct.**
- Free calc = model-RAM table + addition (top-of-funnel, builds trust, costs nothing because
  it's derivable anyway).
- Paid SaaS = workload → sized fleet + recurring re-size as workload shifts (recurring value).
- Then ladder up: "build it for me" (custom) → coaching.
- Requires token telemetry (task 15264) to be evidence-based (measured tokens/throughput per
  job class), not a guess. The telemetry is the data moat that turns the sizing from opinion
  into measurement.

## Related: token usage is a PUBLIC metric, not a secret

Already in SKILL.md body — "know exactly what your AI consumes" is a selling point. Lyra
actively optimizing token spend = crisp measurable self-improvement win (tasks 15264/15265).
