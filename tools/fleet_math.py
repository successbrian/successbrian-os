#!/usr/bin/env python3
"""fleet_math.py -- inference math for Brian's owned fleet.

Adapted 2026-12-19 from RitOnchain/llm-inference-engineering
calculators/inference_math.py (MIT; text CC BY 4.0), mined at Brian's
direction ("Mine it for my fleet math"). The frontier formulas are
kept; the seats, bandwidth classes, and cost model are Brian's:
owned hardware, llama.cpp/Colibri, Q6_K, single-household batch
sizes -- not rented H100/B200 clusters.

Seats (identity rulings, never lower quants):
  Sonic    Qwen3.6-35B-A3B Q6_K, 98k ctx, Q8 KV. 35B total, ~3B
           active/token, 40 layers of which 10 full-attention
           (2 KV heads, head_dim 256), 256 experts, 8+1 active.
  Morpheus Qwen2.5-14B Q6_K, 16GB seat class. Dense: 48 layers,
           8 KV heads, head_dim 128 (hidden 5120 / 40 heads).
  Penny    Qwen2.5-7B Q6_K. Dense: 28 layers, 4 KV heads,
           head_dim 128 (hidden 3584 / 28 heads).
  Einstein DeepSeek V4 Flash REAP 150B on Colibri: experts streamed
           from NVMe, LRU cache in RAM. Package 85GB on disk.

Live alpha state read 2026-12-19 06:29 CST (props + process table):
  Morpheus :11437 6 slots, ctx-size 32768 total, Q8 KV, CPU threads 6
  Penny    :11438 4 slots, ctx-size 32768, NO cache-type flags (F16 KV)
  Sonic    :11439 4 slots, kv-unified-per-slot 98304, Q8 KV
  Model files on alpha: Sonic 28G, Morpheus ~11.5G in 4 shards,
  Penny ~5.9G in 2 shards (ls -lh units, approximate).

Units: GB = 1e9 bytes in formulas; seat file sizes are approximate
record values, so ceilings are estimates, labeled as such. A ceiling
is a bandwidth upper bound, never a measured tok/s. Measured anchors
stay separate (Einstein gamma 0.07 tok/s cold / 37.4% hit 2026-11-04;
alpha REAP 0.66 tok/s on record; Sonic V100 ~65 tok/s/seat is a
planning estimate, unmeasured).

Usage:
  python3 fleet_math.py            # full fleet report
  python3 fleet_math.py --selftest # arithmetic checks, exit 0/1
"""

import math

GB = 1e9

# ---------------------------------------------------------------- formulas
# Kept from RitOnchain inference_math.py (MIT), renamed only where the
# fleet meaning differs.

def kv_cache_bytes(layers, n_kv, d_head, seq_len, batch=1, bytes_per_elem=2):
    """KV_Bytes = 2 * L * n_kv * d_head * S * B * bytes_per_elem."""
    return 2 * layers * n_kv * d_head * seq_len * batch * bytes_per_elem


def decode_ceiling_tok_s(bytes_read_per_token, bandwidth_gb_s, mbu=1.0):
    """Bandwidth ceiling: tok/s <= MBU * bandwidth / bytes read per token.

    RitOnchain decode_step_time inverted. mbu = memory bandwidth
    utilization actually achieved (0.8 is their worked-example value).
    """
    return mbu * bandwidth_gb_s * GB / bytes_read_per_token


def cost_per_million_tokens(hourly_cost_total, goodput_tok_per_s):
    """$ per 1M output tokens = (hourly cost / 3600) / (goodput / 1e6)."""
    return (hourly_cost_total / 3600) / (goodput_tok_per_s / 1e6)


def spec_expected_tokens(alpha, k):
    """E[tokens] = (1 - alpha^(K+1)) / (1 - alpha)."""
    return (1 - alpha ** (k + 1)) / (1 - alpha)


def spec_speedup(alpha, k, draft_cost_ratio, verify_ratio=1.0):
    """Speedup = E[tokens] / (K * c + T_verify_ratio).

    c = draft step cost as a fraction of a target step. Frontier
    worked example: alpha .80, K 5, c .04 -> 2.95x. A home dense
    draft (Penny 5.9G drafting for Morpheus 11.5G, c ~ 0.51) does
    not clear 1.1x at any plausible acceptance -- see report.
    """
    return spec_expected_tokens(alpha, k) / (k * draft_cost_ratio + verify_ratio)


def mg1_queue_wait(utilization, service_cv, mean_service):
    """Pollaczek-Khinchine: W_q = (rho/(1-rho)) * ((1+Cv^2)/2) * E[S]."""
    return (utilization / (1 - utilization)) * ((1 + service_cv ** 2) / 2) * mean_service


def prefill_flops(active_params, seq_len):
    """Prefill compute floor: ~2 * active_params * S FLOPs (attention
    quadratic term excluded; small next to weights at fleet contexts
    except Sonic at 98k, where it is stated separately in the report).
    """
    return 2 * active_params * seq_len


# ------------------------------------------------------------ fleet seats

SEATS = {
    "sonic": dict(
        name="Sonic Qwen3.6-35B-A3B Q6_K",
        total_params=35e9, active_params=3e9,
        file_gb=28.0,                      # alpha ls -lh, approx
        active_read_gb=3e9 * 0.82 / GB,   # Q6_K ~6.56 bits/param
        kv_layers=10, kv_heads=2, head_dim=256, kv_bytes_per_elem=1,  # Q8
        ctx=98304, slots=4, moe_experts=256, moe_active=8,
    ),
    "morpheus": dict(
        name="Morpheus Qwen2.5-14B Q6_K",
        total_params=14.7e9, active_params=14.7e9,   # dense
        file_gb=11.5,
        active_read_gb=12.0,               # whole file read per token, approx
        kv_layers=48, kv_heads=8, head_dim=128, kv_bytes_per_elem=1,  # Q8
        ctx=5632, slots=6,                 # live alpha: 32768 total / 6
        moe_experts=0, moe_active=0,
    ),
    "penny": dict(
        name="Penny Qwen2.5-7B Q6_K",
        total_params=7.6e9, active_params=7.6e9,     # dense
        file_gb=5.9,
        active_read_gb=6.3,
        kv_layers=28, kv_heads=4, head_dim=128, kv_bytes_per_elem=2,  # F16 live
        ctx=32768, slots=4,
        moe_experts=0, moe_active=0,
    ),
}

# Theoretical peak bandwidth, GB/s. MI25/P100 from Brian's seat record
# (2026-12-17 asking-price notes). RAM classes are arithmetic:
# DDR4-3200 dual = 2ch*8B*3200MT/s; DDR5-5600 dual SO-DIMM likewise.
# NVMe Gen3/Gen4 x4 from the Morpheus seat skill.
BANDWIDTH = {
    "DDR4-3200 dual-channel": 51.2,
    "DDR4-3200 quad-channel": 102.4,
    "DDR5-5600 dual SO-DIMM": 89.6,
    "MI25 16GB HBM": 484,
    "P100 16GB HBM": 732,
    "NVMe Gen3 x4 (1 drive)": 3.5,
    "NVMe Gen4 x4 (1 drive)": 7.0,
}


def kv_bytes_per_token(seat):
    return kv_cache_bytes(seat["kv_layers"], seat["kv_heads"],
                          seat["head_dim"], 1, 1, seat["kv_bytes_per_elem"])


def decode_read_gb(seat, context_tokens):
    """Bytes read per decode token: active weights + full KV re-read.

    Attention re-reads the KV cache every step, so a full context
    taxes every token. Sonic hybrid layers: only the 10 full-attention
    layers carry growing KV (Gated DeltaNet state is constant-size).
    """
    kv_gb = kv_bytes_per_token(seat) * context_tokens / GB
    return seat["active_read_gb"] + kv_gb


def moe_union_fraction(experts, active, batch):
    """Fraction of the expert pool a batch of B tokens touches, assuming
    independent routing: 1 - (1 - active/experts)^B. This is why MoE
    batching gains far less than dense batching: the weight read grows
    almost linearly with batch at fleet slot counts.
    """
    return 1 - (1 - active / experts) ** batch


def owned_cost_per_million(capex, years, utilization, watts,
                           price_per_kwh, aggregate_tok_s):
    """Owned-hardware $/1M tokens. The frontier formula rents by the
    hour and assumes the node is busy; owned cost divides capex by
    BUSY hours, so utilization is the whole game. Power is charged
    on busy hours only (idle draw excluded -- state it if it matters).
    """
    busy_hours = years * 365 * 24 * utilization
    hourly = capex / busy_hours + (watts / 1000) * price_per_kwh
    return cost_per_million_tokens(hourly, aggregate_tok_s)


def einstein_ceiling_tok_s(hit_rate, expert_bytes_per_token_gb,
                           nvme_gb_s, mbu=1.0):
    """Colibri streaming ceiling: missed expert bytes come off NVMe.
    expert_bytes_per_token is a required input, not a constant --
    it is not on record for REAP 150B, so no default is invented.
    """
    missed_gb = (1 - hit_rate) * expert_bytes_per_token_gb
    if missed_gb <= 0:
        return float("inf")
    return mbu * nvme_gb_s / missed_gb


def einstein_hit_rate_needed(target_tok_s, expert_bytes_per_token_gb,
                             nvme_gb_s, mbu=1.0):
    """Hit rate Einstein needs for a target tok/s on given storage."""
    return 1 - (mbu * nvme_gb_s / target_tok_s) / expert_bytes_per_token_gb


# ------------------------------------------------------------------ report

def report():
    out = []
    w = out.append
    w("FLEET MATH -- mined from RitOnchain/llm-inference-engineering")
    w("calculators (MIT), re-seated on Brian's owned fleet, 2026-12-19.")
    w("Ceilings are bandwidth upper bounds (estimates), not measured tok/s.")
    w("")
    w("1) KV CACHE PER TOKEN -- the seat difference nobody prices")
    for key in ("sonic", "morpheus", "penny"):
        s = SEATS[key]
        per = kv_bytes_per_token(s)
        full = per * s["ctx"] / GB
        w(f"   {s['name']}: {per/1024:.1f} KiB/token, "
          f"{full:.2f} GB at {s['ctx']:,} ctx (live alpha setting)")
    w("   Morpheus KV/token is 9.6x Sonic's: 48 dense layers x 8 KV heads")
    w("   vs Sonic's 10 full-attention layers x 2 KV heads. Sonic's 98k")
    w("   context costs about the KV of Morpheus at 10k.")
    w("   Penny runs F16 KV live (no cache-type flags): Q8 would halve")
    w("   her 1.88 GB pool to 0.94 GB. Proposal only -- not changed.")
    w("")
    w("2) DECODE CEILINGS, BATCH 1 (tok/s at 100% / 80% bandwidth use)")
    for key, contexts in (("sonic", (8192, 32768, 98304)),
                          ("morpheus", (5632, 32768)),
                          ("penny", (8192, 32768))):
        s = SEATS[key]
        for ctx in contexts:
            read = decode_read_gb(s, ctx)
            cells = []
            for bw_name in ("DDR4-3200 dual-channel", "DDR5-5600 dual SO-DIMM",
                            "MI25 16GB HBM", "P100 16GB HBM"):
                bw = BANDWIDTH[bw_name]
                cells.append(f"{bw_name.split()[0]} "
                             f"{decode_ceiling_tok_s(read*GB, bw):.1f}/"
                             f"{decode_ceiling_tok_s(read*GB, bw, 0.8):.1f}")
            w(f"   {key} ctx {ctx:>6,}: reads {read:.2f} GB/token | "
              + " | ".join(cells))
    w("   Full 98k context taxes every Sonic token ~1.0 GB of KV re-read")
    w("   on top of ~2.46 GB active weights: ceiling drops ~27% vs 8k.")
    w("")
    w("3) SLOTS / BATCHING -- dense slots are nearly free, MoE slots are not")
    s = SEATS["morpheus"]
    read = decode_read_gb(s, 5632)
    for bw_name in ("DDR4-3200 dual-channel", "DDR5-5600 dual SO-DIMM"):
        bw = BANDWIDTH[bw_name]
        one = decode_ceiling_tok_s(read * GB, bw, 0.8)
        w(f"   Morpheus on {bw_name}: batch-1 ceiling {one:.1f} tok/s; "
          f"6 slots share one weight read -> aggregate ceiling "
          f"{6*one:.1f} tok/s before compute binds")
    step_s = read / (89.6 * 0.8)
    w(f"   Compute to feed 6 Morpheus slots at that rate: "
      f"{2*s['active_params']*6/1e12:.2f} TFLOP per decode step, "
      f"~{2*s['active_params']*6/1e12/step_s:.1f} TFLOPS sustained.")
    sonic = SEATS["sonic"]
    for b in (1, 2, 4, 8):
        frac = moe_union_fraction(sonic["moe_experts"], sonic["moe_active"], b)
        w(f"   Sonic batch {b}: touches {frac*100:.1f}% of expert pool "
          f"({frac/(sonic['moe_active']/sonic['moe_experts']):.2f}x the "
          f"batch-1 expert read for {b}x tokens)")
    w("")
    w("4) SPECULATIVE DECODING -- draft must be tiny, Penny is not")
    for alpha in (0.6, 0.8):
        for c, label in ((0.04, "frontier draft c=0.04"),
                         (0.51, "Penny->Morpheus c~0.51")):
            w(f"   alpha {alpha}, K=5, {label}: "
              f"{spec_speedup(alpha, 5, c, 1.05):.2f}x")
    w("   Penny drafting for Morpheus gains ~1.0x at best acceptance and")
    w("   loses at alpha 0.6. Speculation needs a draft ~10x+ smaller")
    w("   than the target, same tokenizer. Chuck-class or MTP heads only.")
    w("")
    w("5) PREFILL FLOOR (compute, before any bandwidth limit)")
    for key, ctx in (("sonic", 98304), ("sonic", 8192),
                     ("morpheus", 5632), ("penny", 8192)):
        s = SEATS[key]
        tf = prefill_flops(s["active_params"], ctx) / 1e12
        w(f"   {key} {ctx:>6,} prompt tokens: {tf:.0f} TFLOP "
          f"({tf/2:.0f}s at 2 TFLOPS effective, {tf/10:.0f}s at 10)")
    w("   Giant prefills are Sonic's dominant cost -- packet size is a")
    w("   fleet decision, not a prompt-writing preference.")
    w("")
    w("6) QUEUE WAIT -- utilization past ~80% multiplies waiting")
    for rho in (0.5, 0.8, 0.9, 0.95):
        wait = mg1_queue_wait(rho, 1.0, 1.0)
        w(f"   utilization {rho:.0%}: mean queue wait {wait:.1f}x mean "
          f"service time (Cv=1)")
    w("   A seat kept 95% busy makes every job wait ~19 service times.")
    w("   Headroom is latency; saturation is a queue, not throughput.")
    w("")
    w("7) OWNED $/1M TOKENS -- utilization is the whole game")
    w("   Scenario only (replace with measured capex/power/rate):")
    w("   $600 node, 3-year life, 65W, $0.15/kWh assumed.")
    for util in (0.1, 0.5, 0.9):
        row = []
        for tok_s in (10, 40):
            row.append(f"{tok_s} tok/s agg: "
                       f"${owned_cost_per_million(600, 3, util, 65, 0.15, tok_s):.2f}/1M")
        w(f"   busy {util:.0%} of hours: " + " | ".join(row))
    w("   Frontier comparison from the repo: 8xB200 rented $48/hr at")
    w("   24,000 tok/s = $0.56/1M. Owned hardware beats that only when")
    w("   busy hours and aggregate tok/s are both real. Idle owned")
    w("   hardware is the most expensive inference there is.")
    w("")
    w("8) EINSTEIN / COLIBRI -- storage ceiling, hit rate is the lever")
    w("   Measured anchors: gamma 0.07 tok/s cold, 37.4% hit (2026-11-04);")
    w("   alpha REAP 0.66 tok/s on record. Expert bytes/token not on")
    w("   record, so the tool takes it as an input. Scenario table at")
    w("   an assumed 2.0 GB of expert bytes touched per token:")
    for hit in (0.374, 0.7, 0.9, 0.95):
        cells = []
        for bw_name in ("NVMe Gen3 x4 (1 drive)", "NVMe Gen4 x4 (1 drive)"):
            cells.append(f"{bw_name}: "
                         f"{einstein_ceiling_tok_s(hit, 2.0, BANDWIDTH[bw_name]):.2f} tok/s")
        w(f"   hit {hit:.1%}: " + " | ".join(cells))
    w("   Two striped drives double the storage term; cache RAM raises")
    w("   hit rate. Both levers enter through the same formula.")
    w("   DISCREPANCY, stated plainly: those ceilings sit far above the")
    w("   measured 0.66 tok/s. At 0.66 tok/s a saturated Gen4 x4 drive")
    w("   implies ~10.6 GB of missed bytes per token; a Gen3 x4 implies")
    w("   ~5.3 GB. Either REAP expert bytes/token is that large, or")
    w("   latency/dequant/compute binds before bandwidth does. The next")
    w("   Einstein bench must record hit rate + bytes read + tok/s")
    w("   together, or the formula cannot be calibrated. Not resolved")
    w("   by this tool -- flagged as the open measurement.")
    return "\n".join(out)


# --------------------------------------------------------------- selftest

def selftest():
    checks = []

    def check(name, got, want, tol=0.01):
        ok = abs(got - want) <= tol * abs(want)
        checks.append(ok)
        print(f" {'OK ' if ok else 'BAD'} {name}: {got:,.4g} (want {want:,.4g})")

    # RitOnchain worked examples, reproduced (proves the mine is faithful)
    check("repo KV 80L/8kv/128d/8192 FP8 GB",
          kv_cache_bytes(80, 8, 128, 8192, 1, 1) / GB, 1.34)
    check("repo spec speedup a.8 K5 c.04",
          spec_speedup(0.8, 5, 0.04, 1.05), 2.95)
    check("repo cost 8xB200 $48/hr 24k tok/s",
          cost_per_million_tokens(48, 24000), 0.556)
    # Brian's seats
    check("Sonic KV KiB/token", kv_bytes_per_token(SEATS["sonic"]) / 1024, 10.0)
    check("Sonic KV GB at 98304",
          kv_bytes_per_token(SEATS["sonic"]) * 98304 / GB, 1.007)
    check("Morpheus KV KiB/token",
          kv_bytes_per_token(SEATS["morpheus"]) / 1024, 96.0)
    check("Morpheus KV GB at 32768 pool",
          kv_bytes_per_token(SEATS["morpheus"]) * 32768 / GB, 3.22)
    check("Penny KV GB at 32768 F16",
          kv_bytes_per_token(SEATS["penny"]) * 32768 / GB, 1.88)
    check("Sonic read GB/token at 8k",
          decode_read_gb(SEATS["sonic"], 8192), 2.54, tol=0.02)
    check("Sonic read GB/token at 98k",
          decode_read_gb(SEATS["sonic"], 98304), 3.47, tol=0.02)
    check("Morpheus DDR5 ceiling batch1 80%",
          decode_ceiling_tok_s(decode_read_gb(SEATS["morpheus"], 5632) * GB,
                               89.6, 0.8), 5.7, tol=0.03)
    check("Penny->Morpheus spec a.8", spec_speedup(0.8, 5, 0.51, 1.05),
          1.02, tol=0.03)
    check("MoE union batch4 %",
          moe_union_fraction(256, 8, 4) * 100, 11.9, tol=0.02)
    check("queue wait rho.95 Cv1", mg1_queue_wait(0.95, 1.0, 1.0), 19.0)
    check("owned $/1M scenario util.5 10tok/s",
          owned_cost_per_million(600, 3, 0.5, 65, 0.15, 10), 1.54, tol=0.02)
    check("Einstein ceiling hit.9 2GB Gen4",
          einstein_ceiling_tok_s(0.9, 2.0, 7.0), 35.0)
    print(f"\n{sum(checks)} of {len(checks)} checks pass.")
    return all(checks)


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        raise SystemExit(0 if selftest() else 1)
    print(report())
