# Ecosystem Architect Training Path

**Goal ID:** 147 (`ecosystem-architect-training`)
**Initiative:** 15 (Architecture Flip - Initiative & Graph Integration)
**Category:** skill_learning
**Status:** not_started
**Time/week:** 2 hrs (self-paced, no deadline)

## 12-Week Roadmap (Module-Based, Self-Paced)

| Module | Focus | Hands-On Exercises |
|--------|-------|-------------------|
| 1 | Linux + Tailscale + SSH | `ssh` to Alpha/Zero/Echo, `systemctl status`, `journalctl -u`, `tailscale status`, `ping` between nodes |
| 2 | PostgreSQL + SBOS Schemas | `psql -h 127.0.0.1 -U successbrian -d ecosystem_central`, `\dt`, query `initiatives`, `goals`, `graph_nodes` |
| 3 | n8n on Node Zero | `sqlite3 /home/successbrian/.n8n/database.sqlite ".schema"`, `sqlite3 ... "SELECT name, active FROM workflow_entity;"` |
| 4 | Kilo Code CLI | `kilo --help`, `kilo models`, `kilo run "hello"`, `kilo acp --port 7332` |
| 5 | Graph + Initiatives + Goals | `psql ... "SELECT * FROM public.graph_nodes;"`, `psql ... "SELECT * FROM public.graph_edges;"`, trace Operations → N8N → DealsDesk |
| 6 | HWQ + Worker Types + Knowledge Bridge | `psql ... "SELECT * FROM successbrian_os.high_volume_work_queue LIMIT 5;"`, `psql ... "SELECT * FROM public.delegation_worker_types;"`, `psql ... "SELECT * FROM altair.knowledge_bridge ORDER BY created_at DESC LIMIT 5;"` |
| 7 | ACP / JSON-RPC | Start `kilo acp --port 7332`, `curl -X POST http://localhost:7332/acp -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"session/create","params":{"prompt":"hi"},"id":1}'` |
| 8 | Context Injection + Write-backs | Run context generation script, see output, watch Kilo write to `agent_dreams` |
| 9 | Ansible Playbooks | Modify mTLS renewal playbook, run it |
| 10 | Systemd Services | Edit `kilo-acp.service`, `systemctl daemon-reload`, `systemctl restart` |
| 11 | Graph Routing | Add node, add edges, watch Altair route to it |
| 12 | Task Schemas | Define task types, have Altair use them |

## Milestones (Module-Based, Not Week-Based)

| Module | Deliverable |
|--------|-------------|
| 1 | SSH to any node, check services, query DB |
| 2 | List n8n workflows, run Kilo headless, start ACP |
| 3 | Explain task flow: Initiative → Goal → HWQ → Worker → Knowledge Bridge |
| 4 | Manually delegate to Kilo via ACP, see round-trip |
| 5 | Modify automation (Ansible, systemd), not just use it |
| 6 | Own the automation — modify, extend, debug |

## Learning Approach

- **One concept per session** — Altair explains in plain English, Brian tries it, debrief
- **Brian drives** — Brian runs the commands, Altair guides
- **Document as you go** — Each session adds to `/home/successbrian/training-log.md`
- **No jargon without definition** — Altair stops and explains any term Brian flags
- **Self-paced, no deadline** — ~2 hrs/week when available

## Tracking

Goal stored in `public.brian_goals` with:
- `learning_resources` JSONB: 12 modules with focus + hands_on
- `milestones` JSONB: 6 module-based deliverables
- `notes`: "One concept per session. Brian drives (runs commands). Altair guides. Document in training-log.md. No jargon without definition. Self-paced, no fixed deadline."