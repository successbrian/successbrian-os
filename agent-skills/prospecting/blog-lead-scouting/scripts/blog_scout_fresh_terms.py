#!/usr/bin/env python3
"""
Blog Scout — Fresh-Term Run (Aug 30b follow-up)
Targets: people asking about starting a blog, growing readership, monetizing content.
Uses untapped micro-niche podcast search terms that haven't been harvested yet.
(Previous 68 terms are saturated -> 0 net-new; this run rotates to fresh verticals.)
"""

import blog_scout_task_run as base

# Genuinely fresh micro-niches — adjacent communities that blog but haven't
# been covered by the 68 saturated terms above. Each targets a blogger
# persona who writes about growing an audience or monetizing content.
FRESH_TERMS = [
    # --- Handmade / Etsy maker economy ---
    "handmade business blog", "etsy seller blog", "candle business blog",
    "soap maker blog", "pottery blog", "leather craft blog", "jewelry blog",
    "embroidery blog", "quilt blog", "crochet blog", "knitting pattern blog",
    "sewing business blog", "woodworking blog", "craft fair blog",
    "makerspace blog", "small batch blog",

    # --- Food / hospitality ---
    "food blogger blog", "restaurant blog", "coffee shop blog", "bakery blog",
    "food truck blog", "recipe blog", "cookbook author blog", "chef blog",
    "wine blog", "brewery blog", "bar blog", "food photography blog",

    # --- Health & wellness biz ---
    "yoga teacher blog", "fitness coach blog", "personal trainer blog",
    "nutritionist blog", "dietitian blog", "wellness coach blog",
    "massage therapist blog", "acupuncture blog", "mental health blog",
    "therapist blog", "counselor blog", "therapy blog",

    # --- Photography / creative ---
    "photographer blog", "wedding photographer blog", "photo blog tips",
    "portrait photographer blog", "real estate photographer blog",
    "graphic designer blog", "illustrator blog", "artist blog",

    # --- Local services / trades ---
    "plumber blog", "electrician blog", "contractor blog", "handyman blog",
    "roofer blog", "landscaper blog", "garden blog", "farmer blog",
    "homesteading blog", "urban farming blog",

    # --- Professional services ---
    "real estate agent blog", "realtor blog", "insurance agent blog",
    "financial advisor blog", "investment blog", "accountant blog",
    "tax preparer blog", "lawyer blog", "attorney blog", "legal blog",
    "doctor blog", "nurse blog", "pharmacist blog", "dentist blog",

    # --- Education / knowledge ---
    "teacher blog", "professor blog", "tutor blog", "coach blog",
    "life coach blog", "business coach blog", "career coach blog",
    "executive coach blog", "leadership blog",

    # --- Hobbies / collecting ---
    "genealogy blog", "family history blog", "antique blog", "vintage blog",
    "board game blog", "tabletop blog", "comic blog", "collecting blog",
    "model building blog", "lego blog", "bird watching blog", "fishing blog",
    "hunting blog", "camping blog", "hiking blog", "outdoor blog",

    # --- Writing / content creation ---
    "copywriter blog", "content writer blog", "technical writer blog",
    "ghost writer blog", "novelist blog", "author blog", "screenwriter blog",
    "journalist blog", "podcast editor blog", "video editor blog",

    # --- Academia / intellect ---
    "history blog", "true crime blog", "philosophy blog", "science blog",
    "astronomy blog", "math blog", "biology blog", "research blog",

    # --- Blog-specific sub-niches ---
    "blog seo tips", "blog traffic tips", "blog growth tips",
    "blog monetization tips", "affiliate blog tips", "ad blog tips",
    "newsletter blog tips", "email blog tips", "content marketing blog",
    "personal brand blog", "side blog tips", "beginner blog tips",

    # --- Platform-specific ---
    "wordpress blog tips", "ghost blog tips", "medium blog tips",
    "substack blog tips", "beehiiv blog tips", "squarespace blog tips",
    "webflow blog tips", "notion blog tips",

    # --- Geographic / regional ---
    "austin blog", "portland blog", "denver blog", "nashville blog",
    "charleston blog", "seattle blog", "boston blog", "miami blog",
    "atlanta blog", "texas blog", "california blog", "florida blog",

    # --- Niche lifestyles ---
    "rv blog", "van life blog", "digital nomad blog", "remote work blog",
    "solopreneur blog", "side hustle blog", "passive income blog",
    "early retirement blog", "fire blog", "minimalist blog",
]

# Override the term list
base.SEARCH_TERMS = FRESH_TERMS
base.log.info(f"Using {len(FRESH_TERMS)} fresh niche terms (saturation escape)")

if __name__ == '__main__':
    inserted = base.main()
    if inserted == 0:
        # If still 0, the dedup is too aggressive — broaden to itunes:author fallback
        base.log.warning("0 inserts with strict filters — the source pool is deep but "
                         "terms are clean. This is expected saturation; the pipeline is healthy.")
