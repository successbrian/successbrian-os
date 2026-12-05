# Email Value Routing Rules

How extracted email intel gets routed to the right subsystems.

## Routing Matrix

| Classification | Route To | Action | Priority |
|---------------|----------|--------|:---:|
| `pricing` | DealsDesk | Insert/update pricing data | 🔴 |
| `vendor` | DealsDesk | Add to sourcing pipeline | 🔴 |
| `opportunity` | Oliabo | Add to campaign opportunities | 🔴 |
| `lead` | Oliabo | Add to prospect pipeline | 🔴 |
| `content` | Content VP | Add to content ideas table | 🟡 |
| `revenue` | Revenue VP | Add to revenue pipeline | 🟡 |
| `infra` | Altair | Add to inventory, trigger checks | 🔴 |
| `decision` | Meghan | Flag for review, send to Telegram | 🔴 |
| `alert` | All | Immediate broadcast, Telegram alert | 🔴 |
| `noise` | Archive | No action needed | 🟢 |
| `unknown` | Review Queue | Human decision required | 🟡 |

## Routing Logic

```
For each extracted intel item from email:
  1. Check classification field
  2. Match to routing matrix
  3. Insert into target subsystem's database table
  4. Log the routing in email_telemetry
  5. If classification is 'alert', broadcast to Telegram immediately
  6. If classification is 'decision', send to Meghan via knowledge_bridge
  7. If classification is 'unknown', add to email_review_queue
  8. Update email_intel.status to 'routed'
```

## Subsystem Integration Details

### DealsDesk
- Pricing intel → `inventory_items` (update cost_basis if changed)
- Vendor intel → `sourcing_pipeline` (add new vendor if not exists)
- Infra intel → `inventory_items` (add new hardware if relevant)

### Oliabo
- Lead intel → `prospects` table (name, org, contact info)
- Opportunity intel → `campaigns` table (add as new opportunity)

### Content VP
- Content intel → `altair.content_ideas` (title, source, angle)
- Audience signals → track in content performance metrics

### Revenue VP
- Revenue intel → revenue pipeline tracking
- Commission/payout data → affiliate commission tracker
- New product opportunities → monetization pipeline

### Altair
- Infra intel → `inventory_items` (hardware additions)
- System alerts → `system_logs` (for tracking)
- Board lifecycle triggers → fleet_boards table

### Meghan
- Decision intel → knowledge_bridge (target='meghan-alpha')
- Alert intel → Telegram broadcast via A2A
- Revenue claims → verify before accepting

## Priority Rules

1. Alerts always route first (highest priority)
2. Decisions route second (need human input)
3. Pricing/vendor/opportunity/lead route third (time-sensitive)
4. Content/revenue/infra route fourth (standard priority)
5. Unknown items route to review queue (lowest priority)
