# Cron Schedule Reference — July 2026

## Night Shift Template (per agent)
Each agent needs 4 crons at these exact times Mon-Fri:

| Time | Cron Expression | Name Pattern |
|------|----------------|-------------|
| 2:00am | `0 2 * * 1-5` | `{agent}-night-shift-2am` |
| 3:00am | `0 3 * * 1-5` | `{agent}-night-shift-3am` |
| 4:00am | `0 4 * * 1-5` | `{agent}-night-shift-4am` |
| 5:00am | `0 5 * * 1-5` | `{agent}-night-shift-5am` |

## Dream Cycle Template
| Time | Cron Expression | Name Pattern |
|------|----------------|-------------|
| 8:00am | `0 8 * * 1-5` | `{agent}-dream-cycle-8am` |

## Full Ecosystem Cron Schedule

### Pre-Night (Mon-Tue only)
| Time | What | Days |
|------|------|------|
| 10pm | Monday: Weekly goals review (LLM) | Mon |
| 10pm | Tuesday: Pre-night batch (mechanical) | Tue |
| 11pm | Monday: Pre-night analysis (LLM) | Mon |
| 11pm | Tuesday: Agent round table (LLM) | Tue |

### Midnight-1am (daily)
| Time | What |
|------|------|
| 12am | Midnight pipeline (Mon-Tue only) |
| 00:30 | Agent status check-in |
| 1am | Ecosystem health check |

### Night Shift (Mon-Fri)
| Time | Meghan | Altair | Oliabo Lead | DealsDesk |
|------|--------|--------|-------------|-----------|
| 2am | Dream | Data integrity | Fleet health | Grade listings |
| 3am | Dream | Knowledge base | Pipeline audit | Pattern expansion |
| 4am | Dream (LLM) | Support + build | Prospecting | Alerts + prices |
| 5am | Dream | Harden + handoff | Handoff | Handoff |

### Morning (Mon-Fri)
| Time | What |
|------|------|
| 6:30am | Morning bus report → Telegram |
| 8am | All agents dream cycle (introspection) |
| 9am | Altair morning huddle (read dreams, create tasks) |

### Daytime (Mon-Fri)
| Time | What |
|------|------|
| 11am | Altair dev cycle |
| 1pm | Altair dev cycle |
| 3pm | Altair dev cycle |
| 4:30pm | Evening bus report → Telegram |
| 5pm | Altair EOD wrap-up |

### Wed-Thu Special
| Time | What |
|------|------|
| 5:30pm | Altair briefing prep |
| 5:30-6pm | Altair check-in (Brian) |
| 6-7pm | Altair works independently |
| 7-7:30pm | Meghan check-in (Brian) |
| 7:30-8pm | Meghan works independently |
| 8-8:30pm | Oliabo check-in (Brian) |
| 8:30-9pm | Oliabo works independently |
| 9-9:30pm | DealsDesk check-in (Brian) |
| 9:30-10pm | DealsDesk works independently |
| 10pm | Night wrap-up |

### Continuous
| Interval | What |
|----------|------|
| */10 min | Lyra auto-restart + DeepSeek diagnosis |
| */30 min | Librarian loop |
| */2 hours | Deal alerter |
| */4 hours | DealsDesk improve cycle |

### Weekly
| Day | Time | What |
|-----|------|------|
| Sunday | 3am | Weekly improvement (grading patterns) |
| Sunday | 7am | Weekly tech radar |

## Cron Creation Rules
- Use `deliver: local` for ALL operational crons (Brian sees Telegram only via bus reports)
- Use `enabled_toolsets: ["terminal","file"]` for agents that only query local DB
- Use `enabled_toolsets: ["terminal","file","web"]` for agents that need SearXNG/web search
- Use `profile: {agent-name}` for crons that run under a specific Hermes profile
- Use `workdir: /home/dealsdesk` for DealsDesk crons
- Use `workdir: /home/successbrian/.hermes/profiles/altair` for Altair crons
- Use `skills: ["hermes-agent"]` for LLM-powered crons
- Use `no_agent: true` + `script:` for mechanical crons (Python scripts, no LLM)
- NEVER use `deliver: all` or Telegram delivery for operational crons — only bus reports go to Brian
