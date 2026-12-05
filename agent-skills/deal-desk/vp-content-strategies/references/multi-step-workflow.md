# Multi-Step Content Generation Workflow

Detailed reference for the multi-step content generation pipeline with Shakespeare Voice, Shakespeare Skeptic, and research verification loop.

## Pipeline Steps

### Step 1 — Research (Multiple Agents)
Multiple research agents write 200-400 word subtopic sections independently. Each agent focuses on a specific angle or data point.

### Step 2 — Synthesis (Shakespeare Voice)
Shakespeare Voice (trained on Brian's voice and blogging style) ties all subtopic sections into a cohesive article draft. Shakespeare Voice is the single agent responsible for enforcing Brian's voice and style across all content.

### Step 3 — Skeptic Review (Shakespeare Skeptic)
Shakespeare Skeptic — an agent trained to be deeply skeptical and adversarial — reads the draft and finds every issue, unusual point, problem, or claim that needs verification. It outputs specific questions and disputed points.

### Step 4 — Verification Loop
Shakespeare Voice assigns research agents to verify each disputed point. Each claim must be supported by 3+ independent websites. Research agents report findings back to Shakespeare Voice.

### Step 5 — Rewrite
Shakespeare Voice rewrites the article based on verified research, resolving all disputed points.

### Step 6 — Skeptic Re-read
Shakespeare Skeptic reads again. Loop continues (Steps 4-6) until Shakespeare Skeptic loves the article and cannot find anything major wrong with it.

### Step 7 — Media Enrichment (Shakespeare Voice)
Shakespeare Voice reads the final article and adds:
- Images (Gemini Nano Banana, blog-specific branding)
- Video clips (Veo)
- Info graphics
- Audio content
- Other compelling media

### Step 8 — Interlinking
Shakespeare Voice studies related articles on the blog and links them at the bottom with summaries. Deep interlinking between articles on the same blog.

### Step 9 — Draft Publishing
Article is published to draft status.

### Step 10 — Brian Review & Publish
Brian reviews the draft and publishes.

### Step 11 — Popularity-Based Repurposing
After publishing, the article is considered for short content, video content, social media promotion, and long-form video content. The more popular it becomes, the more content is created from it.

## Key Pitfalls

1. **Do not skip the skeptic loop.** The skeptic catches errors, unsupported claims, and weak arguments before Brian sees them.
2. **Do not let Shakespeare Voice skip verification.** If the skeptic flags a claim, it MUST be verified by research agents with 3+ sources before proceeding.
3. **Do not treat popularity as a fixed ratio.** The popularity-based model means high-performing content gets more production investment; low-performing content doesn't.

## Agent Roles

| Agent | Role |
|-------|------|
| Research agents | Write 200-400 word subtopic sections |
| Shakespeare Voice | Synthesis, voice enforcement, media enrichment, interlinking |
| Shakespeare Skeptic | Adversarial review, finding issues and disputed claims |
| Oliabo Lead | Manages community site, content calendar, distributor outreach |
| DealsDesk | Pricing, inventory, hardware data |
| Altair | Orchestration, scoring, timeline, agent coordination |