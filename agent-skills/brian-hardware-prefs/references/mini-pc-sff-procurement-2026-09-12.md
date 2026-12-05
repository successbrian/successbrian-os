# Mini-PC / SFF procurement session — 2026-09-12

Goal: cheapest DDR4 SODIMM machine (dual 2.5GbE, 2x NVMe, 2.5" SATA, 64GB)
for scrapers/automation/DB/web/agent hosting. What actually emerged after
live verification.

## The hard lesson: verify, don't trust Gemini on obscure Chinese box specs

Gemini hallucinated three things this session before being corrected:
1. Claimed the PELADN WO4 spec sheet "lists 64GB" — Peladn's actual page
   says 32GB (I read it directly).
2. Invented "BOSGAME P4 = Ryzen 7 5700U + dual 2.5GbE + SATA bay" — BOSGAME's
   real line is P3/P3 Plus/M4 Neo, all DDR5 7640HS/7840HS. No P4 5700U exists.
3. "AOOSTAR R7" with 5700U → actually the R7 is a 5825U 2-bay NAS.

Rule: treat LLM hardware recommendations as LEADS to verify on the
manufacturer's site + our own marketplace DB, never as answers. The one
correct signal Gemini gave was the *category* (industrial/NAS/router chassis
is where dual-2.5GbE + DDR4 + 64GB actually lives).

## Verified candidate ladder (prices from PicClick / manufacturer sites, Sep 2026)

| Box | CPU | RAM | NIC | NVMe | SATA | Price | Stock |
|---|---|---|---|---|---|---|---|
| Getorli 3501U | Zen+ 4C/8T | DDR4-2400, 32GB hard cap | 1x 1GbE | 1x | none | $278 | Amazon US |
| Getorli 6800H | 8C/16T | LPDDR5 soldered 32GB | dual LAN | 2x | none | $477 | Amazon US |
| PELADN WO4 5600H | Zen3 6C/12T | DDR4-3200, 32GB listed / 64GB silicon | 2.5G + 1G | 1x | 1x | $299 | peladn.us US 2-5d |
| AOOSTAR R7 5825U 2-bay | 8C/16T | DDR4-3200, 64GB | dual 2.5G | 2x | 2x | $289 | EU (order blocked) |
| AOOSTAR WTR Pro 4-bay | 8C/16T | DDR4-3200, 64GB | dual 2.5G | 2x | 4x | $359 | Amazon US |

## The 5825U SATA caveat (why Brian walked away)

AMD 5825U (Barcelo) SATA controller + Linux ALPM → CRC errors / speed drops on
"certain bays" under sustained load. Documented on the WTR Pro listing, absent
on the R7 2-bay listing. It follows the PLATFORM (any 5825U box with SATA),
not the vendor or warehouse. Fix = one udev rule:
`ACTION=="add", SUBSYSTEM=="scsi_host", KERNEL=="host*", ATTR{link_power_management_policy}="max_performance"`
plus keep critical data on NVMe + network, SATA as cache-only. Even so, Brian
declined: "unwilling to go here" — silent-corruption failure mode on unattended
infra is a legitimate walk-away. Do not re-push the 5825U NAS after this.

## Memory-controller ceilings (the real RAM-speed axis)

| Arch | Gen | DDR4 speed cap | Max RAM |
|---|---|---|---|
| Zen+ (Picasso) 3000U | 2019 | 2400 | 32GB hard |
| Zen2 (Renoir) 4000U | 2020 | 3200 | 64GB |
| Zen3 (Cezanne) 5000U/H | 2021 | 3200 | 64GB silicon |
| Zen3+ (Barcelo) 5825U | 2022 | 3200 | 64GB |

Key: "listed max" on Chinese OEM mini PCs is often conservative copy-paste of
32GB when the silicon does 64GB. Verify against CPU memory controller, not the
Amazon bullet. BGA (soldered) chips have zero PCIe slots regardless of chassis
size — no NIC/GPU/HBA upgrades ever. 4 DIMM slots on a desktop ≠ quad channel:
it's dual channel with 2 DIMMs/channel, so capacity up, bandwidth unchanged.

## Workload split (the answer Brian actually needed)

Brian conflated two different needs all session:
- **Inference** = memory-BANDWIDTH bound → 8-channel EPYC 7xx2 (204 GB/s) is
  the right call; his locked prefs already say EPYC 7402/7402P + H12SSL-i.
- **Scrapers/DB/web/agent** = core-count + RAM-capacity + I/O bound → cheap
  E5-2650 v4 (~$350) or a used HP ProDesk 400 G7 i5-10500 (6C/12T, DDR4-2666,
  128GB ceiling). NOT EPYC — don't pay the $800 board tax for a workload that
  doesn't need 8 channels.

Best value found: HP ProDesk 400 G7 i5-10500 turnkey 32GB @ $389.95 (PicClick)
beats buying an 8GB unit ($150) + 64GB RAM kit ($227-250) + labor. The 8GB
units Brian's inv_builds listed as "64GB" were aspirational, not actual —
inv_builds RAM fields are stale/untrusted for these boxes.

## ProDesk 400 G7 form-factor gotcha

SFF vs Mini changes everything: SFF = 4 UDIMM slots (desktop RAM, 128GB max);
Mini (1L) = 2 SODIMM slots (laptop RAM, 64GB max). Same i5-10500, different RAM
type + ceiling. Confirm physical size before speccing RAM. SODIMM DDR4-2666 was
actually CHEAPER than UDIMM ($91-102 vs $109-130 for 32GB, PicClick Sep 2026).
