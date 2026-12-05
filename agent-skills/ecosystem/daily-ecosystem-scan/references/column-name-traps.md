# Column Name Traps — Detected 2026-10-28

When querying tables for daily ecosystem assessment, these column names are WRONG despite appearing in SOUL.md, memory, or other documentation. Always verify with `\d table_name` or `information_schema.columns` before querying.

## second_brain (altair.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| content_preview | content | Full content in text column |
| topic | topic | Correct |
| confidence | confidence | TYPE: character varying (string, not numeric) |

## knowledge_bridge (altair.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| content | message | Message text is in `message` column |
| responded | resolved_at | Use `IS NOT NULL` / `IS NULL` |
| responds | resolved_by | Who resolved it |

## agent_dreams (altair.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| (none found) | — | Schema is correct |

## content_queue (altair.altair)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| queued_at | created_at | No separate queued_at column |
| title | page_name | Page name is the identifier |

## recheck_registry (altair.altair)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| expires_at | cadence_days + last_verified_at | No expires_at. Check: EXTRACT(DAY FROM NOW() - last_verified_at) >= cadence_days |

## monitoring_system_health (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| service_name | system_name | |
| check_name | check_name | Correct |

## system_kpis (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| metric_name | component + kpi_name | Two-column key |
| metric_value | kpi_value | |
| updated_at | measured_at | |

## production_alerts (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| service | pipeline_name | Alert belongs to a pipeline |
| metric_name | metric_name | Correct |

## money_flow (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| source_system | system | Use `system` column |
| recorded_at | date | Date is separate from created_at |

## revenue_velocity (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| amount | gross_revenue / net_revenue | Two separate revenue columns |

## revenue_events (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| amount | gross_amount / net_amount | Two separate columns |

## money_flow_gates (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| id | gate_key | Primary key is gate_key (varchar) |
| status | status | Correct |
| blocker | notes | Description in notes column |

## money_flow_agents (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| name | name | Correct |
| total_inflow | (none) | No inflow/outflow columns |
| total_outflow | (none) | — |
| net | (none) | — |

## system_operations_log (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| event_type | action_type | |
| service | subsystem | |
| message | payload (jsonb) | Message is in JSON payload |

## people_people (people_unified.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| enrichment_state | (none) | No enrichment_state column |
| city | city | Correct |

## monitoring_incidents (ecosystem_central.public)
| WRONG | CORRECT | Notes |
|-------|---------|-------|
| created_at | detected_at | Incident detection time |
| system_name | system_name | Correct |

## KEY TAKEAWAY
Column names in SOUL.md and memory are often STALE. Always run `\d table_name` first. The most common patterns:
- `content` vs `message` vs `payload`
- `service_name` vs `system_name` vs `pipeline_name`
- `expires_at` vs `cadence_days` + `last_verified_at`
- `queued_at` vs `created_at`
- `recorded_at` vs `date`
- `created_at` vs `detected_at` (monitoring_incidents)