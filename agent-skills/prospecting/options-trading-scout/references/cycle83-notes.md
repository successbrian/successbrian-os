# Cycle 83 Notes — Aug 26, 2026

## Result
- **6 clean net-new** (DB people 1776 → 1787 raw +11, emails 1758 → 1769; 5 invalidated post-review → net +6).
  Clean IDs: 269041733, 735, 738, 740, 741, 742. All have primary_email + emails row (6/6 verified).

## Method
Clone harvest (`--filter=blob:none --no-checkout --depth 60`) on cycle-82 "Next cycle" angles:
`options mcp` / `mcp options server` / `gex mcp` / `trading mcp` / `dealer gamma` / `options flow` / `vix options`
→ 40 repos cloned → 36 candidates after email dedup → 11 inserted → **6 clean after post-review** (5 rejected).

## Clean net-new (6)
| Name | Email | Repo |
|------|-------|------|
| Youngjin Cho | youngjincho02@gmail.com | HKUDS/Vibe-Trading |
| Pham Van Ngoan | ngoanpham1196@gmail.com | HKUDS/Vibe-Trading |
| Hongi Nagaputra | hongi.putra11@gmail.com | HKUDS/Vibe-Trading |
| Matteo Ferrara | ferrara.matteo@outlook.com | Matteo-Ferrara/gex-tracker (GEX tracker) |
| Yongkai Wang | yongkai_wang@foxmail.com | YoungCan-Wang/WyckoffTradingAgent |
| Mark Zhang | sofuncheung16@gmail.com | alpacahq/alpaca-mcp-server |

## Post-review rejected (5)
- **Sykuang Tw** (269041734) — surname "Tw" parsed from `sykuang.tw@gmail.com` (`.tw` = Taiwan TLD, NOT surname). Neutralized `::invalid`.
- **Zhu Jinsong** (269041736) — `@aishu.cn` corp work email (AISHU = Chinese data-storage co, non-finance). `::invalid`.
- **Ofek Shaked** (269041737) — `@etoro.com` broker corp employee. `::invalid`.
- **Yinghao Zhang** (269041739) — `@horizon.auto` (Horizon Robotics, non-finance). `::invalid`.
- **Devid HW** (269041743) — surname "HW" = initials, not a real surname. `::invalid`.

## Key findings / pitfalls (NEW)
- **Bare `mcp`/`stock` whitelist tokens are TOO BROAD.** Adding `mcp`+`stock` to REPO_WHITELIST (to catch MCP-server repos) let generic non-trading MCP repos flood in: `zigbee2mqtt-mcp`, `dappros/ethora`, `ioannisa/KSafe`, `joaoh82/rustunnel`, `moremeds/argon`, `osauer/canary`, `phuetz/code-buddy`, `robbyczgw-cla/hermes-web-search-plus`, `stevereiner/flexible-graphrag`, `volomydyr/design-canvas`, `emerzon/mtdata-mcp`. The MCP angle is fine, but the whitelist must NOT contain bare `mcp` — rely on the options/trading/gex tokens already present in real options-MCP repo names (`mcp-optionsflow`, `quantdata-mcp`, `unusual-whales-mcp`, `alpaca-mcp-server`). `stock` also pulled non-options repos.
- **`HKUDS/Vibe-Trading` is a research repo (56 authors), not a retail pool.** Surfaced via `trading mcp`. Most authors are HKU researchers with edu/corp emails (`@hku.hk`, `@etoro.com`, `@aishu.cn`, `@horizon.auto`) — only the personal-email contributors are real prospects. Don't over-weight single mega-repo author lists.
- **`.tw`/`.cn`/`.us`-style country-TLD email local-parts get mis-parsed as surnames** (`sykuang.tw` → "Sykuang Tw"). Add country-TLD surname rejection (tw/cn/us/uk/de/fr/jp/in/au/it/es/nl etc. as 2-letter last-name tokens).
- **Initials as surname** (`Devid HW`) — reject 2-letter ALL-CAPS surname tokens that are initials (HW, JH, MK …). Same class as cycle-82 "Jpp" given-name rejection.
- **New corp/edu domains to block:** `@etoro.com`, `@aishu.cn`, `@horizon.auto`, `@hku.hk`, `@connect.hku.hk`, `@foxmail.com`(borderline — kept as personal for now).
- **DB connection dies during long clone phase.** The cycle-83 harvest script held ONE psycopg2 connection across the ~5 min search+clone phase; by insert time the server had closed it (`psycopg2.OperationalError: server closed the connection unexpectedly`), losing all 22 in-memory candidates with 0 inserted. **FIX: either reconnect right before the insert loop, or (better) save candidates to a JSON file after extraction and run insert as a separate phase.** The recovery script `opt83_insert.py` re-extracts authors from the already-cloned dirs (git log is local + fast) and reconnects before insert — zero re-clone cost.

## Next cycle
MCP angle still fresh but MUST pair with options/trading token (not bare `mcp`): `option chain mcp`, `unusual options mcp`, `broker mcp`. Continue clone harvest: `dealer gamma` p2, `options flow` p2, `vix options` p2, `gamma exposure` p3, `unusual options activity` p3, `option chain` p3, `max pain` p2, `0dte` p2, `vanna charm` p2. Re-sweep `awesome-quant`. Add country-TLD + initials-surname filters before next run.
