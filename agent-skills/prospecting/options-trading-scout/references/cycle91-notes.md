# Cycle 91 Notes — Aug 27, 2026

## Result
- **10 clean net-new** (DB people 2003 → 2015, emails 1980 → 1990, IDs 270045193–270045204,
  2 invalidated in-place).

## Method
Clone harvest (`--filter=blob:none --no-checkout`) + GitHub search, 9 angles (per cycle-90 "next"):
- `vanna charm options` p2 (0 — drained), `options greeks dashboard` p2 (30),
  `rho vega greeks options` p1 (30), `vega theta greeks dashboard` p1 (8),
  `option chain api` p3 (30), `wheel strategy options` p3 (30),
  `covered call screener` p1 (30), `cash secured put` p1 (30),
  `options profit calculator` p1 (30).
- 208 repos → 198 cloned → 210 raw candidates → 123 fresh → 12 inserted → 10 clean.

## Clean net-new (10)
Ram Sidhartha (ramsiddhartha71154@gmail.com, isidhartha/options-pricing-tool),
Tadeas Kubik (tadeas.kubik@yahoo.com, TadK99/vol-surface-builderfinal),
Dillon Snyman (dillon.j.snyman@gmail.com, dillonsnyman1/options-pricer-dashboard),
Vishu Kurrey (vishukurrey411@gmail.com, infeasibleVK/QuantPricer-Option-Pricing-),
Durgesh Yadav (durgesh240199@gmail.com, Durgesh060401/option-pricing-greeks),
Aditya Kumar (aditya.kumar.x9182@gmail.com, adivx/option-pricer),
Tanishq Tomar (tanishqtomar07@gmail.com, Clestialcosmos/Fino-Stock-Option-Market-Analyzer),
Joe Cochran (joetcochran@hotmail.com, josephcochran1/options-pricer),
Ted Wiseman (tedwiseman02@gmail.com, tedwiseman02/options-pricing-model),
Krish Jariwala (krishjariwala.work@gmail.com, krishjariwala11/European-Option-Pricing-Using-Black-Scholes;
  name fixed from "Krishjariwala Work").

## Invalidated (2) + fixes applied
- **Maanit Mehta <maanitmehta@192.168.1.102>** — IP-literal domain (machine hostname). The drain
  script's `is_valid_email` had NO IP-literal guard (they have dots, bypassed the `"." not in
  domain` check). **FIXED: added `re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", domain)` reject.**
  (The cycle-62 note claimed this was a filter; it had been lost from the script.)
- **agent-orchestrator (orphan-wip) <orchestrator@odum-research.com>** — bot/agent name artifact
  surviving BAD_NAME_TOKENS (exact-match on whitespace token misses "agent-orchestrator").
  **FIXED: added substring reject for `orchestrator`/`orphan-wip`/`orphan`/`slot-`/`laptop`/
  `desktop`/`macbook`/`mac-mini`/`wip]`/`(wip`/`·laptop`/`·harsh_pc`/`·root` in normalize_name.**
- **"Krishjariwala Work"** surname "Work" = machine artifact ("work" = work-machine email label).
  Added `"work"` to the surname reject set; fixed this row to Krish Jariwala (email valid gmail).

## Key findings / pitfalls (NEW — cycle 91)
1. **IP-literal domains are NOT caught by the `.local`/`.lan` machine-TLD set** — `192.168.1.102`
   has dots. Must explicitly regex-match IPv4 literals. `lf-144@192.168.1.4` also slipped through
   (name-rejected for other reasons, but the email would have passed).
2. **Bot/hostname name-artifacts need SUBSTRING matching, not exact-token matching.**
   `"agent-orchestrator"` != `"agent"`, so BAD_NAME_TOKENS exact-match missed it. The bracket
   artifact `[slot-1·laptop]` and `(orphan-wip)` also survive whitespace-split token checks.
3. **`covered call screener` / `cash secured put` / `options profit calculator` p1 are ~fully mined**
   — returned 30 repos each but nearly all authors already in DB (retail angles saturated).
   The fresh yield this cycle came from `rho vega greeks options` p1 + `option chain api` p3
   + `options greeks dashboard` p2 (options-pricing/greeks frontier).

## Next cycle
- `option chain api` p4, `wheel strategy options` p4, `options greeks dashboard` p3,
  `rho vega greeks options` p2 (p1 was rich this cycle).
- Rotate more greeks: `vega greeks`, `delta gamma theta greeks`, `vanna vega options`.
- Skip: `vanna charm options` (p2 = 0), `covered call bot` (drained), retail screener/calculator
  p1 (saturated ~90%+ dup).
