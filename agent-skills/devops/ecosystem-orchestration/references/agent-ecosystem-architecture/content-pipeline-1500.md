# Content Pipeline — 1,500 Blogs + Social Channels

## 1,500-Blog Network
Brian hosts WordPress at home on his own hardware. Zero marginal cost per blog.
- R730xd with 12 bays runs Proxmox → LXC containers
- Each container = one WordPress instance = one niche blog
- SEO Specialist finds keywords. Blog Lead assigns to platform specialists.
- Systeme.io capture on every blog.

## Storage Requirements
- Intel DC S3710 1.6TB SSDs → WordPress DBs ($60-70 used)
- Samsung 870 EVO 4TB → LXC container storage ($200-250)
- Seagate IronWolf 8TB → cold backup ($130-160)

## Content Flow
1. SEO Specialist finds keywords → scores (volume × intent / competition)
2. Blog Lead assigns to Medium/Substack/HashrateHarbor specialists
3. Articles published → Social Media Lead repurposes for TikTok/YouTube/Rumble/LinkedIn/Instagram
4. Every piece of content → Systeme.io lead capture → MLM funnel

## Daily Output
- Minimum 1 article drafted per night
- Minimum 3-5 blog ideas seeded for tomorrow
- Content queue table: altair.content_queue
