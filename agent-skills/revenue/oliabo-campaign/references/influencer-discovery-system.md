# Oliabo Influencer Discovery System — 1000 Target

## Goal
Build a repeatable system to discover, qualify, and track 1000 influencers across multiple niches who are authentic fits for Oliabo products.

## Niche Strategy

Instead of "health and wellness" broadly, we target SPECIFIC communities where Oliabo products solve a real problem:

### Niche 1: Pain & Inflammation Communities
- **Subreddits:** r/ChronicPain, r/BackPain, r/KneePain, r/Arthritis, r/Fibromyalgia, r/Inflammation, r/Pain, r/Health, r/Supplements
- **Facebook Groups:** Chronic pain support, back pain relief, arthritis warriors, fibromyalgia support, pain management
- **Instagram/TikTok:** #chronicpain, #backpainrelief, #arthritislife, #painmanagement, #fibromyalgia
- **YouTube:** "pain relief supplement reviews," "chronic pain journey," "back pain exercises"
- **Why they fit:** Flex = first-use pain relief. These people are DESPERATE for solutions.

### Niche 2: Mediterranean Diet & Italian Cooking
- **Instagram/TikTok:** #mediterraneandiet, #italianrecipes, #oliveoil, #evoo, #healthycooking
- **YouTube:** "Italian cooking," "Mediterranean diet meal prep," "olive oil taste test," "gut health recipes"
- **Pinterest:** Mediterranean diet pins, Italian recipe pins, gut health pins
- **Blogs:** Mediterranean diet bloggers, Italian food bloggers, wellness food bloggers
- **Why they fit:** EVOO is the hero. They already talk about olive oil. We just give them a better one + 25% off.

### Niche 3: Tradespeople & Physical Labor
- **YouTube:** Plumbers, electricians, HVAC, mechanics, construction workers, landscapers, linemen, farmers
- **Instagram/TikTok:** #tradeworkers, #plumbinglife, #constructionlife, #mechanic, #farmerlife
- **Facebook Groups:** Tradesman groups, plumbing forums, construction worker communities
- **TikTok:** #tradeTok, #plumbertok, #constructiontok, #mechanic
- **Why they fit:** Physical toll = Flex. They already complain about back/knee/shoulder pain on camera.

### Niche 4: Wellness Coaches & Health Practitioners
- **Instagram:** Health coaches, nutritionists, functional medicine practitioners, wellness advocates
- **YouTube:** Health coaches, supplement reviewers, wellness entrepreneurs
- **TikTok:** #healthcoach, #wellnesstok, #nutritioncoach, #functionalmedicine
- **Podcasts:** Health podcasts, wellness podcasts, nutrition podcasts
- **Why they fit:** They already recommend products to their audience. EVOO + Flex = natural recommendations.

### Niche 5: Anti-Aging & Healthy Aging (40+)
- **YouTube:** "healthy aging," "supplements for 40+," "joint health," "gut health over 40"
- **Instagram/TikTok:** #healthyaging, #over40, #over50, #jointhealth, #guthealth
- **Facebook Groups:** 40+ health, healthy aging communities, perimenopause/menopause support
- **Blogs:** Healthy aging blogs, anti-aging supplement blogs
- **Why they fit:** Joint pain + gut issues + inflammation = the trifecta Oliabo solves.

### Niche 6: Gut Health Communities
- **Subreddits:** r/GutHealth, r/SIBO, r/IBS, r/LeakyGut, r/Probiotics, r/GutMicrobiome
- **Instagram/TikTok:** #guthealth, #sibo, #ibs, #leakygut, #gutmicrobiome, #probiotics
- **YouTube:** "gut health journey," "SIBO diet," "IBS treatment," "leaky gut protocol"
- **Facebook Groups:** SIBO support, IBS support, gut healing communities
- **Why they fit:** Prima EVOO = gut inflammation support. This is a DIRECT product-market fit.

### Niche 7: Natural Health & Alternative Medicine
- **YouTube:** "natural pain relief," "supplement reviews," "alternative health," "holistic health"
- **Instagram/TikTok:** #naturalhealth, #alternativehealth, #holistichealth, #naturalremedies
- **Podcasts:** Natural health podcasts, alternative medicine podcasts
- **Blogs:** Natural health bloggers, supplement reviewers, wellness bloggers
- **Why they fit:** They already recommend natural products. EVOO + Flex = natural solutions.

### Niche 8: Conservative Wellness / Health Sovereignty
- **YouTube:** "health sovereignty," "take control of your health," "natural health alternatives"
- **Podcasts:** Health freedom podcasts, wellness sovereignty shows
- **Instagram/TikTok:** #healthsovereignty, #medicalfreedom, #naturalimmunity
- **Why they fit:** Neil Johnson's audience overlap. Health sovereignty = take control of your health naturally.

## Discovery System Architecture

### Phase 1: Automated Discovery (Find 5000+ candidates)
- YouTube API: Search by niche keywords, filter by subscriber count (1K-500K), sort by engagement
- Instagram/TikTok API: Hashtag searches, follower count filters
- Reddit API: Subreddit member counts, top posters, engagement metrics
- Facebook Graph API: Group member counts, admin posts (if accessible)
- Podcast directories: Search by health/wellness categories

### Phase 2: Qualification Scoring (Filter to 1000)
Score each candidate on:
1. **Follower count** (1K-500K = sweet spot, 500K-1M = secondary tier)
2. **Engagement rate** (>2% = good, >5% = excellent)
3. **Content relevance** (how many recent posts about pain/cooking/health/trades)
4. **Affiliate history** (do they already promote products?)
5. **Geographic fit** (US, CA, UK, AU, DE first; 14 markets total)
6. **Authenticity signal** (do they personally use the products they discuss?)
7. **Brand safety** (are they controversial in ways that hurt Oliabo?)

### Phase 3: Tier Assignment
| Tier | Criteria | Action |
|------|----------|--------|
| **Tier 1** (Top 100) | High engagement + perfect niche fit + affiliate history | Personal outreach from Brian |
| **Tier 2** (Next 400) | Good engagement + good niche fit | Personalized mass outreach |
| **Tier 3** (Next 500) | Moderate engagement + decent fit | Automated nurture sequence |
| **Tier 4** (Remaining) | Lower engagement or weaker fit | Social media engagement + retargeting |

## Database Schema

### influencers
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | |
| name | VARCHAR | Display name |
| handle | VARCHAR | @username |
| platform | VARCHAR | youtube, instagram, tiktok, podcast, blog |
| url | TEXT | Profile/channel URL |
| niche | VARCHAR[] | Array of niches they fit |
| follower_count | INT | |
| engagement_rate | NUMERIC | % |
| content_relevance_score | NUMERIC | 0-10 |
| affiliate_history | BOOLEAN | |
| geographic_focus | VARCHAR[] | |
| authenticity_score | NUMERIC | 0-10 |
| brand_safety_risk | TEXT | low/medium/high |
| tier | VARCHAR | tier_1, tier_2, tier_3, tier_4 |
| outreach_status | VARCHAR | pending, contacted, responded, enrolled, declined |
| outreach_date | TIMESTAMP | |
| response_date | TIMESTAMP | |
| assigned_to | VARCHAR | Who's responsible for outreach |
| notes | TEXT | |
| created_at | TIMESTAMP | |

### influencer_outreach
| Column | Type | Purpose |
|--------|------|---------|
| id | SERIAL PK | |
| influencer_id | FK | |
| outreach_type | VARCHAR | email, dm, phone, other |
| message_template | TEXT | Which template was used |
| sent_at | TIMESTAMP | |
| response | TEXT | |
| response_date | TIMESTAMP | |
| outcome | VARCHAR | no_response, interested, declined, enrolled |
| follow_up_date | TIMESTAMP | |
| notes | TEXT | |

## Search Queries by Niche (YouTube API)

```python
youtube_queries = {
    "pain_inflammation": [
        "chronic pain journey",
        "back pain relief",
        "knee pain exercises",
        "arthritis pain management",
        "fibromyalgia symptoms",
        "pain relief supplement review",
        "natural pain remedies",
        "joint pain supplements",
        "anti-inflammatory supplements",
        "pain recovery routine"
    ],
    "mediterranean_cooking": [
        "Italian olive oil taste test",
        "Mediterranean diet meal prep",
        "EVOO cooking tips",
        "gut health recipes",
        "olive oil health benefits",
        "Italian family recipes",
        "cooking with olive oil",
        "Mediterranean diet for beginners",
        "healthy Italian food",
        "olive oil vs other oils"
    ],
    "tradespeople": [
        "plumber life",
        "construction worker daily",
        "mechanic life",
        "landscaper daily routine",
        "HVAC technician life",
        "electrician daily",
        "tradesman workout",
        "physical job pain relief",
        "back pain from work",
        "construction worker fitness"
    ],
    "gut_health": [
        "gut health journey",
        "SIBO diet",
        "IBS treatment",
        "leaky gut protocol",
        "gut microbiome supplements",
        "probiotic reviews",
        "gut healing foods",
        "olive oil gut health",
        "anti-inflammatory diet",
        "gut health supplements"
    ],
    "healthy_aging": [
        "supplements for 40+",
        "joint health over 40",
        "healthy aging tips",
        "pain relief for seniors",
        "gut health over 50",
        "anti-aging supplements",
        "fitness over 40",
        "nutrition for aging",
        "inflammation after 40",
        "healthy aging supplements"
    ]
}
```

## Instagram/TikTok Hashtag Strategy

```python
hashtag_groups = {
    "pain_inflammation": ["#chronicpain", "#backpainrelief", "#arthritislife", "#painmanagement", "#fibromyalgia", "#inflammation", "#painrelief", "#jointpain"],
    "mediterranean_cooking": ["#mediterraneandiet", "#italianrecipes", "#oliveoil", "#evoo", "#healthycooking", "#guthealth", "#italianfood", "#cookingwitholiveoil"],
    "tradespeople": ["#tradeworkers", "#plumbinglife", "#constructionlife", "#mechanic", "#farmerlife", "#tradeTok", "#plumbertok", "#hardwork"],
    "gut_health": ["#guthealth", "#sibo", "#ibs", "#leakygut", "#gutmicrobiome", "#probiotics", "#guthealing", "#antiinflammatory"],
    "healthy_aging": ["#healthyaging", "#over40", "#over50", "#jointhealth", "#guthealth", "#antiaging", "#agingwell", "#fitnessover40"]
}
```

## Execution Plan

### Week 1: Build Discovery Scripts
- [ ] YouTube API scraper (search + channel details + video stats)
- [ ] Instagram hashtag scraper (via API or web)
- [ ] TikTok discovery (via API or web)
- [ ] Reddit subreddit scraper (top posters + engagement)
- [ ] Facebook group discovery (if API accessible)

### Week 2: Run Discovery & Build Database
- [ ] Run all queries across all niches
- [ ] Collect 5000+ candidate profiles
- [ ] Populate `influencers` table
- [ ] Initial scoring pass (follower count, engagement rate, content relevance)

### Week 3: Manual Qualification
- [ ] Review top 500 candidates manually (watch 1-2 videos, assess authenticity)
- [ ] Assign tiers (Tier 1-4)
- [ ] Assign outreach owners (Brian for Tier 1, automated for Tier 2-3)
- [ ] Prepare personalized outreach templates per niche

### Week 4: Begin Outreach
- [ ] Tier 1: Personal emails from Brian (100 creators)
- [ ] Tier 2: Personalized mass outreach (400 creators)
- [ ] Tier 3: Automated nurture sequence (500 creators)
- [ ] Track all outreach in `influencer_outreach` table

## Scaling to 1000

The key is that discovery is QUANTITATIVE and qualification is QUALITATIVE:
- Discovery = find 5000+ candidates fast via APIs and scrapers
- Qualification = human review of top 500 to find the real 1000 worth approaching
- Outreach = tiered system so Brian only personally contacts the top 100

This system can run continuously, adding new influencers as they grow and refreshing the list monthly.
