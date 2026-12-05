# Gamma Pilot Training — Iterative Q&A Pattern

## Method

Gamma Pilot was built through iterative Q&A with Brian, not from extracted session data (Gamma is offline, Meghan-Gamma is down). The pattern:

1. **Start with known facts** — Gamma has 64c/125GB, is a shared InstantlyClaw box (100+ clients as user `node`), runs SuccessBrian agents including Meghan-Gamma, Meghan Assistant 1, Meghan Assistant 2.
2. **Ask one question at a time** — "What are the top 3 ways data gets lost?" → Brian answers → encode as training example → ask next question.
3. **Each answer becomes 1-3 training pairs** — user question + Gamma Pilot response that encodes the protocol.
4. **Rebuild the package after each batch** — keep the Colab package current.

## Key Domains Covered

| Domain | Questions | Outcome |
|--------|-----------|---------|
| Safety/noisy environment | Data is short-lived, 100+ strangers can read files | Purge protocol: process → move to Alpha → verify → delete |
| Meghan Assistants | MA1 + MA2 are data relays using DeepSeek API from instantlyclaw.com | Health checks, restart authority, A2A + vault email backup |
| System forensics | How to find our agents without Meghan-Gamma | ps, systemctl, /home/node scan, crontab, n8n workflow detection |
| Tailscale | Encrypted mesh network | Alpha 100.118.53.47, Zero 100.118.196.66, DB access patterns |
| Vault email | successbrian.vault@gmail.com | A2A primary, vault email fallback only |
| DeepSeek credits | API credits run out → agents fail | Failover chain: DeepSeek → OpenRouter free → Google → Kilo Code → local R1 12B CPU |
| Credit monitoring | Balance endpoint check | curl API balance, track trend, switch back when restored |
| Boot sequence | Self → MA1 → MA2 → Meghan-Gamma → announce to ecosystem | 8-step protocol |
| Restart authority | Full authority to restart MA1, MA2, Meghan-Gamma | No approval needed |
| Credit depletion policy | Wait until credits hit zero before failover | No pre-switching |
| Verification | 5-point check after agent LLM switch | Process alive, log check, A2A status, test task, LLM provider confirmation |

## Critical Pitfalls

- **Gamma is noisy — nothing is safe.** Data must be moved to Alpha immediately after processing.
- **No mavity on Gamma.** Don't train agents to look for it.
- **Qwen 3.6-27B does NOT fit T4.** The original 27B training script was for Gamma's 64-core CPU, not Colab. For Colab, use Qwen 3.5-9B.
- **Wait until credits hit zero** before failover. No pre-switching to conserve.
- **Gamma Pilot is a communicator, not a decision maker.** It coordinates, reports, and routes — Meghan-Alpha decides.
- **Credits come back → flip Meghan-Gamma first, then MA1, then MA2.** The rest of the agents may just wait it out on fallback.
