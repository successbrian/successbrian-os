# Influencer Discovery Pattern

The Oliabo Influencer Scout finds health & wellness influencers across all platforms
(Instagram, YouTube, TikTok, Twitter, Facebook, LinkedIn, Pinterest, Rumble).

## Discovery Sources

### 1. Existing Database (people_unified)

Search people.people for existing leads with influencer-related keywords in their
occupation, source, or tags fields:

```sql
SELECT id, first_name, last_name, occupation, source
FROM people.people
WHERE occupation ILIKE ANY(ARRAY[
    '%influencer%','%youtuber%','%tiktok%','%blogger%',
    '%content creator%','%affiliate%','%streamer%','%vlogger%'
])
OR source ILIKE ANY(ARRAY['%instagram%','%youtube%','%tiktok%','%twitter%']);
```

Tag found influencers: `UPDATE people.people SET tags = array_append(tags, 'influencer')`
Add to pipeline: `INSERT INTO people.pipelines (person_id, pipeline, status) VALUES (id, 'oliabo_influencer', 'identified')`

### 2. SearXNG Web Search

Search for wellness influencers across platforms:

```
top health wellness influencers instagram
essential oil influencers youtube
natural health bloggers network marketing
wellness content creators tiktok
oliabo affiliate marketers
```

Parse results for names, URLs, follower counts. Insert found profiles into
`people.social_profiles` with platform, profile_url, handle.

## Pipeline

Pipeline: `oliabo_influencer`
Status flow: `identified → contacted → responded → onboarded`

## Automation

Run every 30 minutes via cron:
```bash
# Under influencer profile:
*/30 * * * *  python3 /path/to/influencer-scan.py
```

## Results Storage

- Names → `people.people` with `tags = ARRAY['influencer', platform]`
- Profiles → `people.social_profiles` (platform, handle, url, followers)
- Pipeline → `people.pipelines` with `pipeline='oliabo_influencer'`
