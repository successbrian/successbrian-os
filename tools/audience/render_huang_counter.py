#!/usr/bin/env python3
"""Alpha-side render: Huang Day 1 counter meme via the AI-theme template.
Runs ON k11-alpha (Brian's ruling 2026-11-12: alpha builds the memes
itself and presents them to Spencer, who presents them to Brian)."""
import os, sys
sys.path.insert(0, "/home/successbrian/successbrian-os/tools/audience")
import meme_template as mt

A = "/home/successbrian/successbrian-os/tools/audience/assets"
mt.SPENCER_PHOTO = A + "/spencer-badge.webp"

CONTENT = {
    "kicker": "DAYS SINCE JENSEN HUANG RESIGNED",
    "headline": "THE COUNT IS RUNNING",
    "hero": {
        "image": A + "/hero-datacenter.webp",
        "height": 192,
        "caption": "NVIDIA's founder is out \u2022 Kress is interim CEO",
    },
    "cards": [
        {"tag": "STEVE JOBS \u2022 APPLE", "title": "Days out",
         "price": "4,383",
         "sub": "Back as interim CEO \u00b7 1997",
         "bar_frac": 1.0, "bar_color": "#0aa5e0", "tint": "#f0f7fa"},
        {"tag": "SAM ALTMAN \u2022 OPENAI", "title": "Days out",
         "price": "5",
         "sub": "Fired Friday \u00b7 deal Day 5 \u00b7 back Day 13",
         "bar_frac": 0.55, "bar_color": "#8b2bff", "tint": "#f5f0fa"},
        {"tag": "HUANG \u2022 NVIDIA", "title": "Days out so far",
         "price": "DAY 1",
         "sub": "Started Nov 12 \u00b7 still running",
         "bar_frac": 0.2, "bar_color": "#f5b242", "tint": "#faf5ec"},
    ],
    "punchline": "THE SCOREBOARD \u2022 SUCCESSBRIAN HUB ON SUBSTACK",
}

if __name__ == "__main__":
    out = mt.render_meme(
        CONTENT,
        photo_path=A + "/brian-gina.jpg",
        out_path="/home/successbrian/successbrian-os/tools/audience/out/meme-huang-day1-counter.png",
    )
    print("ALPHA BUILT:", out)
