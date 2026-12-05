# Trading Tower — Bill of Materials

Purpose-built standalone machine for financial trading operations. Isolated from K11 cluster. Zero API costs, all local models.

## Build Options

### Option A: Efficiency-First (60W idle)
| Component | Model | Price |
|-----------|-------|-------|
| CPU | Intel Xeon E5-2630L v2 (6C/12T, 2.4GHz, **60W**) | $8 |
| Board | Supermicro X9SRL-F (LGA2011, C602, IPMI) | $65 |
| RAM | 8× Samsung 16GB DDR3L-1600 ECC (128GB, 1.35V) | $72 |
| GPU | Nvidia Quadro K620 (2GB, DP+DVI) | $22 |
| NVMe | Samsung 970 Evo 500GB + PCIe x4 adapter | $43 |
| SSD | Samsung 870 Evo 1TB SATA | $50 |
| HDD | WD Red 4TB SATA | $40 |
| PSU | EVGA 500W 80+ Bronze | $40 |
| Case | Used Fractal Design ATX | $45 |
| Cooler | Noctua NH-U12DX i4 (2011 narrow ILM) | $30 |
| **Total** | | **$415** |

### Option B: Performance (95W idle)
| Component | Model | Price |
|-----------|-------|-------|
| CPU | Intel Xeon E5-2650 v2 (8C/16T, 2.6GHz, 95W) | $12.50 |
| Board | Supermicro X9SRL-F | $65 |
| RAM | 8× Samsung 16GB DDR3-1600 ECC (128GB) | $68 |
| GPU | Nvidia Quadro K620 (2GB) | $22 |
| Storage | Same as Option A | $133 |
| Other | Same as Option A | $115 |
| **Total** | | **$415.50** |

## Software Stack
- OS: Ubuntu 24.04 LTS or Debian 12
- DB: PostgreSQL 16 (trade_journal, signals, market_data)
- Trading: Python 3.12 + ccxt, yfinance, oandapyV20, pandas, backtrader
- Dashboard: Grafana (free, PostgreSQL source)
- Alerts: Python → Telegram Bot API
- Model: Penny Lite (qwen2.5:1.5b on Ollama) for signal extraction
- Heavy analysis: Offloaded to Epyc inference nodes via API

## Network Isolation
- Gigabit #1: Internet (broker APIs, data feeds)
- Gigabit #2: Cluster (Morpheus jobs → Epyc, results back)
- Credentials NEVER shared with cluster

## Why DDR3/2011 Not DDR4/2011-3
- Trading is I/O-bound, not compute-bound
- DDR3 ECC 128GB = ~$72 vs DDR4 ECC 128GB = ~$160
- 20W idle difference = ~$21/year in electricity
- $250+ savings on build, recoups 12 years of power delta
- NVMe via PCIe adapter works fine for PostgreSQL
- IPMI on X9 boards gives full remote KVM
