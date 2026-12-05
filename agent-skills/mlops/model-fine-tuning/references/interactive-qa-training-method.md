# Interactive Q&A Training Method

When source agents are offline or training data is thin, build training datasets through direct conversation with Brian. Proven twice: Gamma Pilot (10→252) and R1-70B (62→77+).

## Pattern

1. Start with what you know: SOUL.md, code, session dumps, database schemas
2. Build 5-10 initial training pairs from existing knowledge
3. Present to Brian, ask one question at a time
4. Brian reveals operational details, constraints, priorities
5. Convert each answer into a training pair immediately
6. After each Q&A round, rebuild the package
7. When core knowledge is covered, generate synthetic variations (rephrase questions, shuffle responses)
8. Target 200+ examples for solid QLoRA retention on models <14B; 500+ for 70B-class models

## Key Rules

- Ask ONE question at a time — never a list
- Convert answers to training pairs while context is fresh
- Rebuild package after each batch so the latest is always available
- Source agent SOUL.md and AGENTS.md are the "system prompt" equivalent for training
- When Brian corrects something (e.g., "Gamma Pilot doesn't fix things"), scrub ALL existing examples that have the wrong behavior
- Deduplicate by first 150 characters of training text
- Variations: same concept, different phrasings, different question styles

## Example Flow

```
Brian: "Gamma Pilot needs to know how to check the deepseek api balance"
→ Add: training pairs for DeepSeek balance check, credit monitoring, failover trigger
→ Rebuild package

Brian: "it can SSH to all nodes, including alpha and zero"
→ Add: SSH capability training, observe-vs-act distinction
→ Scrub: remove "I SSH to Zero to restart N8N" → "I SSH to observe, notify Lyra to restart"
→ Rebuild package

Brian: "it does fix Meghan Gamma, MA1, MA2"
→ Add: OpenClaw agent restart procedures, models.json editing
→ Add: Fix authority boundary (these three ONLY)
→ Rebuild package
```

## When to Use

- Agent is offline and can't be queried directly (Gamma, Meghan-Gamma)
- Training data exists but is thin (<50 examples)
- Agent role is complex and needs operational nuance
- Brian has undocumented knowledge about how things actually work

## When NOT to Use

- Agent has 500+ real session examples — use extraction instead
- Data is purely technical (schemas, endpoints) — write directly from source code
- Brian is busy — use the question bank cron job to accumulate questions for later
