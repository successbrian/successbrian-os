# Board Lifecycle Management — Cascade Logic

When an X79 board is pulled from active deployment and replaced with a Supermicro board, this cascade fires.

## Swap Trigger (7 Steps)

| Step | Action | Priority |
|------|--------|:---:|
| 1 | Detach all GPU assignments from the board | 🔴 |
| 2 | Deallocate all model deployments from that board | 🔴 |
| 3 | Migrate running models to other boards | 🔴 |
| 4 | Match board's CPUs to available inventory | 🟡 |
| 5 | Check DealsDesk for CPU availability listings | 🟡 |
| 6 | Propose rebuild options (X79→new build, EPYC, other ecosystem) | 🟢 |
| 7 | If no rebuild match: flag for sale/repurpose | 🟢 |

## CPU Matching Engine

When X79 board is pulled with CPUs attached:

```
For each CPU in pulled board:
  1. Check inventory for compatible motherboards (X79, Supermicro X9/X10)
  2. Check DealsDesk for CPU availability (other sellers, liquidations)
  3. Check if CPU can be paired with existing inventory to build a node
  4. If yes → propose rebuild
  5. If no compatible board available → flag for sale
  6. If CPU is E5-2650 v2 → check EPYC 7xx2 ecosystem (different socket, can't reuse)
  7. If CPU is Xeon Gold 6248R → check LGA 3647 ecosystem
```

## Repurposing Options

When a pulled X79 board has no rebuild path:

| Option | Condition | Action |
|--------|-----------|--------|
| Rebuild as X79 | Have spare CPUs + compatible board | Swap into new X79 build |
| Rebuild as EPYC | Have EPYC 7xx2 + SP3 board | Remove Xeon, install EPYC |
| Rebuild as Xeon 6248R | Have LGA 3647 board | Remove Xeon, install 6248R |
| Sell as-is | No compatible parts available | List on eBay, recover cost |
| Sell CPUs separately | Board not worth selling alone | List CPUs individually |
| Donate to ecosystem | Another agent needs X79 parts | Transfer via A2A |
| Spare parts | Components still functional | Store for future builds |

## Daily MRP/ERP Re-Run (9 Steps)

1. **Inventory check** — what's in hand, what's pending, what's deployed
2. **Price check** — current market prices for all tracked components
3. **Gap analysis** — what's missing from desired fleet state
4. **Budget check** — remaining funds, phased purchase plan
5. **Board lifecycle** — any boards pending swap? Trigger cascade
6. **CPU matching** — any pulled CPUs with no rebuild path? Flag for sale
7. **Purchase recommendation** — next best buy given current state
8. **Fleet optimization** — recalculate model-to-GPU allocation
9. **Report** — deliver daily summary to Altair

## Feedback Loop

```
Daily MRP/ERP Run:
  Inventory → Pricing → Gap Analysis → Budget Check → Board Lifecycle → CPU Matching → Recommendation
                                                                                    ↓
                                                                              Altair Review
                                                                                    ↓
                                                                              Approve / Adjust
                                                                                    ↓
                                                                           Purchase Order Created
                                                                                    ↓
                                                                           Inventory Updated
                                                                                    ↓
                                                                             Triggers Fire
                                                                                    ↓
                                                                           Compatibility Check
                                                                                    ↓
                                                                           Fleet Recalculation
                                                                                    ↓
                                                                           Next Day's Run
```

## Sale Intelligence

When flagging components for sale:
1. Search eBay for current sell prices (use Gemini pricing fallback prompt)
2. Calculate expected recovery value
3. Flag if sale value exceeds rebuild cost (sell vs. rebuild decision)
4. Generate listing template with component specs, condition, photos
