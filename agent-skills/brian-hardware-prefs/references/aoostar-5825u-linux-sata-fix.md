# AOOSTAR 5825U NAS — Linux SATA CRC Caveat + Fix

The AOOSTAR 5825U NAS line (R7 2-bay, WTR Pro 4-bay) carries a documented Linux
SATA caveat. The WTR Pro Amazon listing discloses it verbatim:

> "Under sustained heavy-load in Linux, SATA link power management may cause speed
> reduction or CRC errors on certain drive bays. This is system-level
> power-management behavior, not hardware defect."

The R7 page does NOT carry this warning, but R7 and WTR Pro share the same 5825U
platform — absence on the R7 page is not evidence the issue is absent.

## What it actually is

ALPM (Aggressive Link Power Management). Linux parks idle SATA links into low-power
states by default; on the 5825U's controller the link wake is slow, so under
sustained load the link either re-negotiates down (speed drop) or returns CRC
errors (corrupted bytes). CRC = silent corruption — the worst failure mode for a
24/7 unattended node because nothing crashes, you just get bad data back.

## The fix — one udev rule

Create `/etc/udev/rules.d/99-sata-power.rules`:

```
ACTION=="add", SUBSYSTEM=="scsi_host", KERNEL=="host*", ATTR{link_power_management_policy}="max_performance"
```

Then:

```
sudo udevadm control --reload-rules && sudo udevadm trigger
```

Optional belt-and-suspenders kernel arg (grub): `ahci.mobile_lpm_policy=0`.

## Why this rarely matters for Brian's actual workload

Scraper nodes write to PostgreSQL over the network and keep DB/web/agent data on
NVMe — NOT on the local SATA bays. So the CRC risk only threatens OS/cache on the
SATA bays, worst case a reimage. Apply the udev rule as cheap insurance AND keep
critical data off SATA (NVMe + network only); then even if the fix were incomplete,
nothing valuable is at risk.

## Verified pricing ladder (Sep 2026, orderability-corrected)

| Machine | Bays | Price | Stock |
|---|---|---|---|
| AOOSTAR R7 5825U 2-bay | 2 SATA + 2 NVMe | $289 | EU-only — cart refused US order |
| AOOSTAR WTR Pro 4-bay | 4 SATA + 2 NVMe | $359 | Amazon US, Prime |
| WTR Pro (AliExpress US) | 4 SATA | $353.83 | China sail (US filter unchecked) |
| Topton N21 5825U ITX board | 8 SATA + 3 NVMe | $235 | board only, needs case+PSU+cooler |

Dual 2.5GbE + 2x NVMe + 5825U + 64GB has a hard market floor ~$289, and that floor
is EU-locked. US-orderable turnkey floor is $359 (Amazon WTR Pro). No $250
US-stocked box exists with this spec.
