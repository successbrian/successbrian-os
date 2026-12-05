# Thermal Calculations — 11U HPC Pod

**Source:** Gemini review + standard thermal engineering formulas
**Date:** 2026-09-18

---

## Zone 2 Compute Block Thermal Load

| Component | Qty | TDP Each | Total |
|-----------|-----|----------|-------|
| MINISFORUM MS-A2 | 1 | 240W | 240W |
| AOOSTAR MACO | 8 | ~120W | 960W |
| 2.5GbE Switch | 1 | ~30W | 30W |
| Mean Well DC Dist | 1 | ~50W | 50W |
| **Total Zone 2** | | | **~1,280W** |

---

## Airflow Requirement (CFM)

**Formula:** CFM = (Watts × 3.16) / ΔT(°F)

- Target ΔT: 10°C = 18°F
- Watts: 1,280W
- CFM = (1,280 × 3.16) / 18 ≈ **225 CFM minimum**

**Safety factor 1.7x** for filter resistance, duct losses, non-uniform flow:
- **Required: ~380 CFM actual throughput**

---

## Fan Selection

### Option A: 3× 120mm High-Static-Pressure
| Model | Size | CFM (max) | Static Pressure | Power | Qty for 380 CFM |
|-------|------|-----------|-----------------|-------|-----------------|
| **Delta AFB1212GHE-CF00** | 120mm | 240 | 1.05 inH2O | 12V/1.6A | **3** (720 CFM max) |
| Delta AFB1212VHE-CF00 | 120mm | 190 | 0.85 inH2O | 12V/1.0A | 3 (570 CFM) |

**Recommendation:** **3× Delta AFB1212GHE-CF00** — exceeds requirement at ~60% PWM, lower noise.

### Option B: 6× 80mm Server Fans (Push-Pull)
| Model | Size | CFM (max) | Static Pressure | Power | Qty for 380 CFM |
|-------|------|-----------|-----------------|-------|-----------------|
| **Delta PFR0812XHE** | 80mm | 85 | 1.2 inH2O | 12V/0.8A | **6** (510 CFM max) |
| Delta GFB0812EHE | 80mm | 65 | 0.9 inH2O | 12V/0.5A | 6 (390 CFM) |

**Recommendation:** **6× Delta PFR0812XHE** in 3× push-pull pairs — higher static pressure for restrictive 3U chassis.

---

## Zone 1 & 3 GPU Dock Exhaust

| GPU Class | Qty per Zone | TDP Each | Zone Heat |
|-----------|--------------|----------|-----------|
| RTX 4090 | 4 | 450W | 1,800W |
| RTX 6000 Ada | 4 | 300W | 1,200W |
| H100 NVL | 4 | 400W | 1,600W |

**Each zone needs dedicated exhaust:** 500-600 CFM per zone for RTX 4090 class.
- Built-in dock fans + rear rack exhaust fans
- **Critical:** Blanking panels between zones to prevent recirculation

---

## Temperature Targets

| Location | Warning | Critical | Shutdown |
|----------|---------|----------|----------|
| MS-A2 CPU | 75°C | 85°C | 95°C |
| MACO CPU | 80°C | 90°C | 95°C |
| GPU Core | 80°C | 85°C | 90°C |
| Zone 2 Ambient | 40°C | 45°C | 50°C |
| Zone 1/3 Exhaust | 55°C | 60°C | 65°C |

---

## Monitoring (Prometheus)

```promql
# Node temps
node_hwmon_temp_celsius{node=~"maco-.*|ms-a2"}

# GPU temps (DCGM exporter)
DCGM_FI_DEV_GPU_TEMP

# Fan speeds
node_hwmon_fan_rpm

# Thermal alerts
ALERT thermal_warning
  IF node_hwmon_temp_celsius > 75
  FOR 2m
  LABELS { severity="warning" }
  ANNOTATIONS { summary="Thermal warning on {{ $labels.node }}" }

ALERT thermal_critical
  IF node_hwmon_temp_celsius > 85
  FOR 30s
  LABELS { severity="critical" }
  ANNOTATIONS { summary="Thermal CRITICAL on {{ $labels.node }} — auto-throttle" }
```