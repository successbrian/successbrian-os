# K12 + Penny Cluster Architecture

## K12 Hardware Specs

| Spec | Value | Source |
|------|-------|--------|
| CPU | Ryzen 7 8845HS (slightly slower than K11's 8945HS) | Gemini report, Jul 26 |
| GPU | Radeon 780M (12 CUs, 16GB dedicated VRAM) | Gemini report, Jul 26 |
| RAM | **96GB max** (not 128GB — verify on actual hardware) | Spec sheet, ai_build_995_spec.md |
| Storage | 1TB NVMe Gen4 | Gemini report |
| Network | 2× 2.5GbE | Gemini report |
| Ports | Oculink, USB4 | Gemini report |
| Power | USB-C PD | Gemini report |
| Form factor | Similar to K11 | Gemini report |
| Price | TBD | Not yet verified |

⚠️ **K12 RAM spec discrepancy**: The model-routing skill previously listed 128GB, but the spec sheet and Gemini report indicate 96GB max. Brian claims 128GB is available — verify on actual hardware before relying on it.

## BIOS VRAM Configuration

The Radeon 780M supports UMA (Unified Memory Architecture) where system RAM can be allocated as shared VRAM via BIOS settings. However, the UMA frame buffer allocation is limited — configurable up to **16-32GB** depending on firmware version, NOT 80-96GB as previously assumed.

⚠️ **The 80GB/96GB UMA claim is unverified and likely incorrect.** The Gemini mini PC comparison report (Jul 26, 2026) shows UMA frame buffer options max out at 16GB or 32GB. Do not rely on 80GB+ UMA allocations for production deployment without BIOS verification on actual hardware.

**K11/K12 BIOS**: Allocate UMA frame buffer to 16-32GB (from 16GB default). This extends usable VRAM from 16GB to 32-48GB.

⚠️ **Verify BIOS settings on actual hardware** — UMA frame buffer allocation is a BIOS-level setting that varies by firmware version. Confirm the exact setting name and maximum value before relying on it for production deployment.

## Penny Density per Machine

| Machine | RAM | 780M VRAM | Penny Instances | Notes |
|---------|-----|-----------|-----------------|-------|
| K11 | 64GB | 16GB dedicated + ~16GB UMA | 2 | 2 comfortably |
| K11 | 96GB | 16GB dedicated + ~16GB UMA | 2-3 | 2 comfortably, 3rd marginal |
| K12 | 64GB | 16GB dedicated + ~16GB UMA | 2 | 2 comfortably |
| K12 | 96GB | 16GB dedicated + ~16GB UMA | 2-3 | 2 comfortably, 3rd marginal |

Each penny instance needs ~9GB VRAM at Q6. The 780M has 16GB dedicated + ~16GB UMA = ~32GB total usable VRAM. This supports 2 penny instances comfortably. A 3rd instance is marginal and depends on workload mixing.

**Strix Point (890M) machines** can support more instances due to higher UMA capacity and more compute units (16 CUs vs 12).

## RAM Optimization (Jul 26, 2026)

The 780M iGPU can only utilize ~32GB shared VRAM, so 64GB is the sweet spot for K11/K12. 96GB is overkill for 780M machines — save $100-200 per node. The 890M (Strix Point) can utilize more shared VRAM, justifying 96GB on those machines.

## Penny Cluster Architecture

When multiple K11/K12 machines are deployed, each runs its own Ollama instance with penny loaded. The A2A hub distributes grunt_work tasks across all penny instances.

### Scaling Math

- 5 K11s × 2 penny instances = 10 concurrent penny workers
- At ~30 t/s each = 300 tokens/sec aggregate for grunt_work
- 5 K11s at $479 = $2,395 total
- Running 10 penny instances 24/7 = $0 in cloud API fees

### Fault Tolerance

If a K11 goes down, the A2A hub reroutes its penny instances' work to remaining nodes. No single point of failure.