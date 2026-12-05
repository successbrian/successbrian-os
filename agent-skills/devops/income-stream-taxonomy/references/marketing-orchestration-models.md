# How Marketing Platforms + Agentic Frameworks Model Multi-Channel Work

Research consolidated 2026-09-12 from primary sources (vendor docs via browser; web_search
returned garbage so it was bypassed). Backs the graph-not-tree correction in SKILL.md.

## The canonical 3-layer shape (all 5 platforms agree)

HubSpot, Marketo, Salesforce Marketing Cloud, ActiveCampaign, Mailchimp all use the SAME
shape with different names:

1. **Top-level initiative object** — one named, time-boxed effort. Names: Campaign
   (HubSpot/SFMC), Program (Marketo), Journey (SFMC journey builder).
2. **Reusable assets/messages attached to the initiative** — email, landing page, social
   post, blog post, ad, form, CTA. NOT nested children. They are MANY-TO-MANY
   associations/tags. The same email is reused across campaigns.
3. **Single shared audience/lead object** — Contact/Person/Lead record, with segmentation
   layers (lists, tags, segments; SFMC = data extensions). Every channel writes into and
   reads from it.

Key correction vs the old tree model: channels are ATTACHED to campaigns (many-to-many),
NOT nested under them. That's exactly what single-parent FKs got wrong.

## Cardinality — the answer to "graph vs tree" is BOTH

| Relationship | Cardinality | Shape |
|---|---|---|
| Campaign → Channels | one-to-many | tree (fan-out) |
| Content → Channels (repurposing) | one-to-many | hub-and-spoke |
| Campaign → Person/Lead | many-to-many | **graph** |
| Content → Campaign | many-to-many | **graph** |
| Campaign → Revenue Stream | many-to-many | **graph** |

Most edges are a graph, but a few are naturally fan-out. The binary "is it graph or tree"
question was wrong; the answer is "both, in different places."

## Agentic / orchestration frameworks

| Framework | Canonical abstraction | "Campaign" is | Channel is |
|---|---|---|---|
| n8n | Workflow (DAG nodes+edges) | the workflow itself (or a Project) | an app node (X, Gmail, WordPress, Google Ads) |
| LangGraph | Graph = State + Nodes + Edges | shared State object | a Node (function) |
| CrewAI | Crew (agents+tasks) + Flow | a Flow or Crew | a specialized Agent |
| Open-source "AI marketing" repos | Skill (SKILL.md) | orchestrator skill + shared context doc | a channel skill |

Takeaway for "run it all through SBOS": maps directly onto LangGraph's shape — shared
State (audience + campaign context), channel-nodes fan out, human-approval gate at the end.

## Content repurposing / atomization

- **Content repurposing / atomization** (Semrush): one piece → many formats
  (video → blog → LinkedIn → email → infographic).
- **Pillar/cluster ("hub and spoke")** (HubSpot): pillar page links to cluster posts.
- Reusable objects = NODES: Person/Lead, Content (atom/pillar), Campaign, Channel,
  RevenueStream/Goal.

## Implications for Brian's graph

1. `campaign` is the HINGE node — the top-level marketing effort object.
2. `channel` and `content` are DISTINCT kinds (channel = delivery mechanism, content =
   reusable asset). Don't conflate them with `activity`.
3. The shared `audience` object (his `people_unified`, 274GB) is the real center of
   gravity — every channel writes to it, every campaign targets it.
4. Edge types needed: campaign `runs_through` channel; content attaches to campaign
   (many-to-many); campaign targets audience; content repurposed across channels.
