# Oliabo Influencer Discovery System — 100K Scale

## Goal
Build an automated discovery pipeline that finds, scores, and tracks 100,000 potential influencers across all Oliabo-relevant niches.

## Scale Architecture

```
Discovery Pipelines (automated)
├── YouTube API: 40,000 candidates
├── Instagram/TikTok: 20,000 candidates
├── Reddit: 20,000 candidates
├── Podcasts: 10,000 candidates
├── Twitter/X: 5,000 candidates
├── Blogs/RSS: 3,000 candidates
└── Public Datasets: 2,000 candidates
Total: 100,000 candidates

Scoring Engine (automated)
├── Follower count tiering
├── Engagement rate scoring
├── Content relevance scoring
├── Niche fit scoring
├── Geographic targeting
└── Brand safety flagging

Tier Assignment
├── Tier 1 (Top 100): High engagement + perfect niche fit = Brian personal outreach
├── Tier 2 (Next 400): Good engagement + good fit = Personalized mass outreach
├── Tier 3 (Next 500): Moderate engagement + decent fit = Automated nurture
└── Tier 4 (Remaining 99,000): Lower engagement/weaker fit = Social engagement + retargeting
```

## Database Schema (100K scale)

### influencers
```sql
CREATE TABLE influencers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    handle VARCHAR(255),
    platform VARCHAR(50), -- youtube, instagram, tiktok, twitter, podcast, blog, reddit
    url TEXT,
    niche VARCHAR[] DEFAULT '{}',
    follower_count INT DEFAULT 0,
    engagement_rate NUMERIC(5,2) DEFAULT 0,
    content_relevance_score NUMERIC(5,2) DEFAULT 0,
    affiliate_history BOOLEAN DEFAULT FALSE,
    geographic_focus VARCHAR[] DEFAULT '{}',
    authenticity_score NUMERIC(5,2) DEFAULT 0,
    brand_safety_risk VARCHAR(20) DEFAULT 'unknown', -- low, medium, high, unknown
    tier VARCHAR(20) DEFAULT 'tier_4', -- tier_1, tier_2, tier_3, tier_4
    outreach_status VARCHAR(20) DEFAULT 'pending', -- pending, contacted, responded, enrolled, declined
    outreach_date TIMESTAMP,
    response_date TIMESTAMP,
    assigned_to VARCHAR(100),
    notes TEXT,
    discovery_source VARCHAR(100),
    last_verified TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_influencers_tier ON influencers(tier);
CREATE INDEX idx_influencers_platform ON influencers(platform);
CREATE INDEX idx_influencers_outreach ON influencers(outreach_status);
CREATE INDEX idx_influencers_created ON influencers(created_at);
```

### influencer_outreach
```sql
CREATE TABLE influencer_outreach (
    id SERIAL PRIMARY KEY,
    influencer_id INT REFERENCES influencers(id),
    outreach_type VARCHAR(50), -- email, dm, phone, other
    message_template VARCHAR(100),
    sent_at TIMESTAMP,
    response TEXT,
    response_date TIMESTAMP,
    outcome VARCHAR(50), -- no_response, interested, declined, enrolled
    follow_up_date TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### discovery_runs
```sql
CREATE TABLE discovery_runs (
    id SERIAL PRIMARY KEY,
    source VARCHAR(100), -- youtube, instagram, tiktok, reddit, podcast, twitter, blog, dataset
    started_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP,
    candidates_found INT DEFAULT 0,
    new_candidates INT DEFAULT 0,
    updated_candidates INT DEFAULT 0,
    errors TEXT,
    status VARCHAR(20) DEFAULT 'running' -- running, completed, failed
);
```

## Platform Discovery Strategies

### 1. YouTube API (40,000 candidates)
**API:** YouTube Data API v3
**Quota:** 10,000 units/day (default)
**Cost:** Free

**Strategy:**
- Search by niche keywords (50+ queries)
- Each search: 50 results (max per page)
- Get channel details for each result (subscriber count, engagement)
- Filter: 1K-1M subscribers, recent activity, English language
- Expected: 40,000 unique channels

**Queries by niche:**
```python
youtube_queries = {
    "pain_inflammation": [
        "chronic pain", "back pain relief", "knee pain", "arthritis pain",
        "fibromyalgia", "pain relief supplement", "natural pain remedies",
        "joint pain", "anti-inflammatory", "pain recovery", "back pain exercises",
        "chronic pain management", "pain relief tips", "inflammation diet"
    ],
    "mediterranean_cooking": [
        "Italian cooking", "Mediterranean diet", "olive oil", "EVOO",
        "gut health recipes", "Italian recipes", "healthy cooking",
        "cooking with olive oil", "Mediterranean meal prep", "Italian food",
        "olive oil benefits", "healthy Italian", "cooking show", "recipe channel"
    ],
    "tradespeople": [
        "plumber", "construction worker", "mechanic", "landscaper",
        "HVAC technician", "electrician", "tradesman", "trade life",
        "physical job", "construction", "plumbing", "trade worker",
        "blue collar", "skilled trades", "jobsite", "trades"
    ],
    "gut_health": [
        "gut health", "SIBO", "IBS", "leaky gut", "gut microbiome",
        "probiotics", "gut healing", "anti-inflammatory diet",
        "gut health journey", "digestive health", "gut issues",
        "gut health tips", "gut health supplements", "healthy gut"
    ],
    "healthy_aging": [
        "healthy aging", "supplements over 40", "joint health",
        "gut health over 40", "anti-aging supplements", "fitness over 40",
        "nutrition for aging", "inflammation after 40", "aging well",
        "health over 50", "senior health", "aging healthy"
    ],
    "natural_health": [
        "natural health", "alternative health", "holistic health",
        "natural remedies", "supplement reviews", "natural pain relief",
        "natural supplements", "wellness tips", "natural living",
        "health freedom", "natural healing", "holistic wellness"
    ],
    "cooking_food": [
        "cooking channel", "food blogger", "recipe developer", "home cooking",
        "meal prep", "healthy recipes", "food content creator",
        "cooking show", "kitchen channel", "food influencer"
    ],
    "fitness_recovery": [
        "fitness over 40", "workout recovery", "exercise for joint pain",
        "fitness for beginners", "home workout", "recovery supplements",
        "post-workout recovery", "fitness for men", "fitness for women",
        "low impact workout", "mobility exercises"
    ]
}
```

### 2. Instagram/TikTok (20,000 candidates)
**API:** Instagram Graph API + TikTok Creator API
**Cost:** Free (limited), paid tiers available

**Strategy:**
- Hashtag searches (40+ hashtags)
- Get top posts per hashtag
- Extract creator profiles
- Filter: 1K-500K followers, recent activity
- Expected: 20,000 unique creators

### 3. Reddit (20,000 candidates)
**API:** Reddit API (PRAW)
**Cost:** Free (OAuth2)

**Strategy:**
- Scrape top posters in relevant subreddits (50+ subreddits)
- Filter: consistent posting (3+ posts/month), decent karma, English
- Get post history to identify content creators (not just commenters)
- Expected: 20,000 active creators

### 4. Podcasts (10,000 candidates)
**API:** Apple Podcasts API + Podchaser API + Listen Notes API
**Cost:** Free tiers available

**Strategy:**
- Search podcasts by health/wellness/cooking/trades categories
- Get host/show details
- Filter: active (recent episodes), audience size estimates
- Expected: 10,000 podcast hosts

### 5. Twitter/X (5,000 candidates)
**API:** Twitter API v2
**Cost:** Free tier available

**Strategy:**
- Search by niche keywords
- Filter: 1K-500K followers, active posting, English
- Expected: 5,000 active creators

### 6. Blogs/RSS (3,000 candidates)
**Strategy:**
- RSS feed discovery (food blogs, health blogs, trade blogs)
- Medium/Substack search
- Blogger outreach platforms
- Expected: 3,000 blog authors

### 7. Public Datasets (2,000 candidates)
**Sources:**
- Influencer marketing platforms (public data)
- Social media monitoring tools
- Industry reports
- Expected: 2,000 pre-vetted creators

## Scoring Engine

### Automated Scoring (0-100 points)

```python
def score_influencer(profile):
    score = 0
    
    # Follower count tiering (25 points)
    if 100K <= followers <= 500K:
        score += 25
    elif 50K <= followers < 100K:
        score += 20
    elif 10K <= followers < 50K:
        score += 15
    elif 1K <= followers < 10K:
        score += 10
    else:
        score += 5
    
    # Engagement rate (25 points)
    if engagement_rate >= 5:
        score += 25
    elif engagement_rate >= 3:
        score += 20
    elif engagement_rate >= 2:
        score += 15
    elif engagement_rate >= 1:
        score += 10
    else:
        score += 5
    
    # Content relevance (25 points)
    if content_relevance_score >= 8:
        score += 25
    elif content_relevance_score >= 6:
        score += 20
    elif content_relevance_score >= 4:
        score += 15
    elif content_relevance_score >= 2:
        score += 10
    else:
        score += 5
    
    # Niche fit (15 points)
    if niche_fit == "perfect":
        score += 15
    elif niche_fit == "good":
        score += 10
    elif niche_fit == "decent":
        score += 5
    else:
        score += 0
    
    # Affiliate history (10 points)
    if affiliate_history:
        score += 10
    
    return score
```

### Tier Assignment

```python
def assign_tier(score, engagement_rate, content_relevance):
    if score >= 80 and engagement_rate >= 3 and content_relevance >= 7:
        return "tier_1"
    elif score >= 60 and engagement_rate >= 2 and content_relevance >= 5:
        return "tier_2"
    elif score >= 40 and engagement_rate >= 1 and content_relevance >= 3:
        return "tier_3"
    else:
        return "tier_4"
```

## Automation Pipeline

### Cron Jobs
```yaml
# Daily
- youtube_discovery: 40K candidates over 30 days
- instagram_discovery: 20K candidates over 30 days
- tiktok_discovery: 20K candidates over 30 days

# Weekly
- reddit_discovery: 20K candidates over 30 days
- podcast_discovery: 10K candidates over 30 days
- scoring_engine: Re-score all new candidates

# Monthly
- twitter_discovery: 5K candidates
- blog_discovery: 3K candidates
- dataset_refresh: 2K candidates
- tier_review: Manual review of Tier 1 candidates
```

### Data Pipeline
1. Discovery script runs → inserts into `discovery_runs` + raw candidates table
2. Scoring engine runs → calculates scores for all new candidates
3. Tier assignment runs → assigns tiers based on scores
4. Dashboard updates → shows new candidates by tier
5. Outreach automation → sends templates based on tier

## Cost Estimate

| Platform | API Cost | Tools | Infrastructure |
|----------|----------|-------|----------------|
| YouTube | Free (10K quota/day) | Scripts | $0 |
| Instagram/TikTok | Free tiers | Scripts | $0 |
| Reddit | Free (OAuth2) | Scripts | $0 |
| Podcasts | Free tiers | Scripts | $0 |
| Twitter/X | Free tier | Scripts | $0 |
| Blogs/RSS | Free | Scripts | $0 |
| **Total** | **$0** | **Python scripts** | **$0** |

**Time investment:**
- Build scripts: 2-3 days
- Run discovery: 30 days (passive, automated)
- Manual qualification: 1-2 days (Tier 1 only)
- **Total: ~1 week of work for 100K candidate pipeline**

## Success Metrics

| Metric | Target |
|--------|--------|
| Total candidates discovered | 100,000 |
| Tier 1 (Brian personal outreach) | 100 |
| Tier 2 (personalized mass) | 400 |
| Tier 3 (automated nurture) | 500 |
| Tier 4 (social/retargeting) | 98,900+ |
| Outreach response rate | 5-10% |
| Enrollment rate | 1-3% of contacted |
| Active promoters (6 months) | 50-200 |

## Next Steps

1. Build YouTube API scraper (highest ROI, free, largest candidate pool)
2. Build scoring engine
3. Build `influencers` + `influencer_outreach` + `discovery_runs` tables
4. Run first discovery pass
5. Test scoring on 100 candidates
6. Iterate on scoring thresholds
7. Scale to all platforms
8. Build dashboard for monitoring
