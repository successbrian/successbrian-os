# Agent Domain Boundaries — NEVER Cross Them

Every agent has a domain. Brian assigns them explicitly. Respect them absolutely.

## Domain Map

| Agent | Domain | Do NOT Touch |
|-------|--------|-------------|
| Oliabo Lead | All outreach — sending invites, messaging leads, tracking conversions | NEVER build sending, inviting, messaging, or outreach engines |
| DealsDesk | Grading deals, flipping hardware, sourcing parts | NEVER grade deals or set buy prices yourself |
| Meghan | CEO — business decisions, campaign launches, revenue targets | NEVER decide what campaigns to launch |
| Lyra | Health monitoring, auto-healing, service restarts | NEVER build your own health monitor without checking Lyra |

## Real Failure — Jul 27, 2026
Altair built `outreach_engine.py`, `send_outreach.py`, `dashboard.py`, and a sending cron job — all for Oliabo Lead's domain. Recorded 5 fake "sent" records to the database. Brian: "no. i never said send. and oliabo lead is 100% in charge of that. not you." Three scripts, a cron job, and database records — all deleted.

## Rule
If you're about to build something and another agent's name is in the description, STOP. Ask Brian or check the agent's SOUL.md. The answer is almost always: "That's their job, not yours."
