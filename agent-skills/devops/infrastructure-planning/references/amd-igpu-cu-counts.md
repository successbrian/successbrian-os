# AMD iGPU CU Counts & the RDNA Dual-Issue TFLOPS Trap

Verified 2026-08-26 against Wikipedia RDNA 2 / RDNA 3 architecture tables
(which cite AMD's published specs). Rule of thumb: **never trust memory or
marketing TFLOPS for iGPU specs — verify CU count via shader count. Each CU =
64 shaders, so shaders ÷ 64 = CUs.**

## Verified specs

| iGPU | Arch | CUs | Shaders | Boost | Real FP32 | Note |
|------|------|-----|---------|-------|-----------|------|
| Radeon 890M | RDNA 3.5 | 16 | 1024 | 2.7 GHz | ~5.2 TFLOPS | Strix Point (EVO-X1) |
| Radeon 8060S | RDNA 3.5 | 40 | 2560 | 2.6 GHz | ~13.3 TFLOPS | Strix Halo (EVO-X2) |
| Radeon 780M | RDNA 3 | 12 | 768 | 2.8 GHz | ~4.3 TFLOPS | target |
| Radeon 680M | RDNA 2 | 12 | 768 | 2.2 GHz | ~3.4 TFLOPS | ~25% faster than 760M |
| Radeon 8700G iGPU | RDNA 3 | 12 | 768 | 2.8 GHz | ~4.3 TFLOPS | Same as 780M, 8700G uses 780M iGPU |
| Radeon 760M | RDNA 3 | 8  | 512 | 2.6 GHz | ~2.7 TFLOPS | weakest acceptable |
| Radeon 660M | RDNA 2 | 6  | 384 | 1.9 GHz | ~1.5 TFLOPS | never, for inference |

Correct GPU power order: **8060S > 890M > 780M > 680M > 760M > 660M.**

⚠️ **Ryzen 7 8700G uses the same Radeon 780M iGPU as Ryzen 7 8845HS/8945HS.** The 8700G is a socketed desktop APU (AM5), while 8845HS/8945HS are mobile BGA APUs. Performance is nearly identical for inference workloads, but 8700G offers:
- Socketed DDR5 DIMMs (up to 192GB) vs. soldered memory on mini-PCs
- PCIe 4.0/5.0 expansion slots for 10GbE networking
- Better BIOS control over UMA/GTT allocation
- Higher sustained power budgets (up to 105W vs 65W mobile)

The 680M is the second-best of the four, not third. It has the same 12 CUs as
the 780M; only the older RDNA 2 architecture (lower clock, no dual-issue)
holds it back.

## The trap: RDNA 3 "dual-issue" marketing TFLOPS

AMD quotes RDNA 3 parts (760M/780M/890M/8060S) with a dual-issue 2× FP32
figure — the 760M is spec'd at ~5.3 TFLOPS, the 780M at ~8.6 TFLOPS, the
890M at ~10.5 TFLOPS, and the 8060S at ~26.6 TFLOPS. RDNA 2 parts (680M/660M)
get no such bump (680M ≈ 3.4 TFLOPS). Comparing raw spec-sheet numbers
directly makes the 760M LOOK faster than the 680M. It is not — real FP32
(shaders × 2 × clock) is 680M 3.4 vs 760M 2.7. The dual-issue peak rarely
materializes in real workloads.

## Why it barely matters for Brian's fleet today

Ollama on these nodes runs CPU-bound (the iGPU sits idle), so the GPU tier is
near-academic. What actually matters is the CPU + memory pairing the iGPU ships
with:

- 780M → Ryzen 7 8845HS / 8945HS / 8700G (8C/16T Zen 4, LPDDR5-6400 / DDR5-5600)
- 680M → Ryzen 7 7735HS (8C/16T Zen 3+, LPDDR5-6400 / DDR5-4800)
- 760M → Ryzen 5 7640HS (6C/12T Zen 4, LPDDR5x-7500 / DDR5-5600)

For CPU inference these are roughly a wash (8C Zen 3+ ≈ 6C Zen 4 in
multithreaded throughput). Buy on total system price, not on the GPU badge.

## 8700G for Large-Model Planner Nodes

When planning dedicated "work-breaker" nodes (external to the penny worker fleet)
that run larger models (13B-34B quantized) with large context windows, the
AMD Ryzen 7 8700G socketed desktop APU is a compelling option because it offers:

| Feature | 8700G Advantage | Penny Worker (Aoostar 24) |
|---------|-----------------|---------------------------|
| **RAM Capacity** | Socketed DDR5 DIMMs (up to 192GB) | Soldered 24GB (16GB UMA max) |
| **RAM Upgradability** | 4x DIMM slots | None (soldered) |
| **PCIe Expansion** | PCIe 4.0/5.0 slots for 10GbE NICs, NVMe expansion | Limited/no expansion |
| **BIOS Control** | Granular UMA/GTT tuning options | Limited BIOS UI |
| **Power Budget** | Up to 105W sustained | 65W TDP constrained |
| **Use Case Fit** | Planner/work-breaker (larger models, complex reasoning) | Penny worker (simple, high-volume tasks) |

**Recommendation:** Use Aoostar24 nodes for high-volume penny workers (Qwen 7B),
and deploy 8700G-based systems ONLY as specialized planner nodes when you need to run
models requiring >16GB VRAM or >25GB GTT allocation. Do NOT use 8700G systems for
penny worker roles - the cost/performance ratio is unfavorable compared to Aoostar nodes.

## History of the error (lesson for future fixes)

The skills originally recorded "680M = 8 CUs, too weak" — a conflation of the
760M's 8 CUs onto the 680M (the 680M is 12 CU RDNA 2). Correcting the CU count
was NOT enough: the tier ORDERING (760M ranked above 680M) was also stale, and
a first-pass fix even introduced a new wrong claim ("680M ≈ 760M throughput").

**Lesson:** when you correct a wrong hardware spec, re-examine every downstream
conclusion that depended on it — rankings, "never buy" rules, price guidance —
and verify the corrected value against an authoritative source before writing. A
partial fix leaves internal contradictions.