# System Audit Framework — Gemini Forensic VP Battery

12 questions across 4 pillars to audit agent ecosystem resilience. Run before any production launch.

## Pillar 1: Reliability & Failure Modes

1. **Ghost Agent Test:** Protocol for identifying/terminating agents in infinite loops consuming resources but producing no valid output?
2. **API Resilience:** If API gateway goes down, what queues missed actions? Max queue duration before data loss?
3. **Blast Radius:** If an agent is compromised or hallucinates, what kill switch isolates its permissions from databases?

## Pillar 2: Scalability & Performance

4. **Throughput Contention:** If all workers query simultaneously, what's max latency? Where's the throughput cliff?
5. **Data Consistency:** How is state kept consistent across distributed nodes without central bottleneck?
6. **Bandwidth Saturation:** Is inter-node traffic isolated from public-facing management traffic?

## Pillar 3: Governance & Observability

7. **Attributability:** Can we trace which model/prompt/agent produced any specific outcome within 1 hour?
8. **Drift Detection:** Threshold for model drift? If conversion drops 15% in 48h, what alert fires?
9. **Cost KPI:** At what cost-per-operation does the fleet become unprofitable? Auto-scale-down threshold?

## Pillar 4: Human-in-the-Loop

10. **Trust Gap:** If human edits >X% of agent output, when does agent get flagged for retraining vs optimization?
11. **Ambiguity Escalation:** On ambiguous/unsafe input, does agent make safe assumption or escalate? How verified?
12. **Audit Cycle:** Can full quarterly infrastructure audit run without shutting down the cluster?

## Usage

Run with Gemini: "Audit this system against these 12 questions. Score each: solid/partial/gap. Provide build plan for gaps."

Store results in `altair.system_audit` table.
