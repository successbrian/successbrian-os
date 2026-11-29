import sys
sys.path.insert(0, "/home/successbrian/successbrian-os/tools/audience")
import meme_template
meme_template.SPENCER_PHOTO = "/home/successbrian/successbrian-os/tools/audience/assets/spencer-badge.webp"
from meme_template import render_meme

CONTENT = {
    "kicker": "THE AI CROSSOVER",
    "headline": "YOUR 8B WILL EAT THEIR 35B",
    "cards": [
        {"tag": "TODAY — THE GIANT YOU RENT", "title": "THEIR 35B MODEL",
         "price": "35B", "sub": "for everyone • fitted to no one",
         "bar_frac": 1.0, "bar_color": "#ff5a5a"},
        {"tag": "2–5 YEARS — THE ONE YOU BUILD", "title": "YOUR OWN 8B",
         "price": "8B", "sub": "trained for your workflow • $19K",
         "bar_frac": 0.28, "bar_color": "#0aa5e0"},
    ],
    "punchline": "QLORA TODAY. FROM SCRATCH TOMORROW. YOURS WINS.",
    "curiosity": "Curious how I figured this out? Ask me below.",
}
render_meme(CONTENT, photo_path="/home/successbrian/successbrian-os/tools/audience/assets/hero-datacenter.webp", out_path="/home/successbrian/successbrian-os/tools/audience/out/crossover_meme.png")
print("rendered")
