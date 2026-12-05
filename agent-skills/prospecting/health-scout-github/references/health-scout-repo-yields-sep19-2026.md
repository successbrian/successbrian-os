# Health Scout GitHub Repo Yields — Sep 19, 2026

Session: cron health-scout run targeting blood sugar, GLP-1, Ozempic, inflammation prospects.

## GitHub Search Term Results

| Query | Repos Found | Notes |
|-------|-------------|-------|
| `glp-1 diabetes stars:>10` | **0** | Too niche — zero repos |
| `ozempic weight+loss stars:>3` | **0** | Too niche — zero repos |
| `diabetes+glp stars:>5` | **0** | Narrow combination |
| `metabolic+health+glucose+stars:>3` | **2** | navinavaneetha/Human-glucose-level-measuring (5★), BorseGaurav95/Diabetes_Prediction_Website (5★) |
| `inflammation+tracker+stars:>3` | **0** | Zero repos |
| `blood+sugar+metabolic+stars:>5` | **1** | akanshu11121/Diabetes-Detection-using-Neural-Network (15★) |
| `health+tracker+stars:>10` | **267** | Broad category — includes SparkyFitness (6055★) |
| `cgm+glucose+stars:>10` | **8** | irinagain/iglu (39★), spodolak/DexcomCGM (15★), rnpenguin/cgm-remote-monitor (26★), etc. |

**Key takeaway**: Condition-specific terms (glp-1, ozempic, inflammation) return ZERO repos on GitHub. Use broader terms: diabetes, cgm, glucose, health tracker, metabolic. Then filter for health relevance from results.

## Highest-Yield Repos Cloned

### SparkyFitness (CodeWithCJ/SparkyFitness — 6,055 stars)
- **Type**: Health/fitness tracker app (calorie tracking, workouts, AI fitness plans)
- **Commits extracted**: 118 valid unique author emails (filtered noreply/github/bot/corporate)
- **Notable contributors**: Ben West, Brandon Arbiter (Tidepool), Ross Haylor (Nightscout creator), Andrew Crooks, Corey Kelly, Caleb Knight, Dane Lipscombe, Jonathan Randall
- **Tag**: `health` — fitness/wellness health-conscious individuals
- **Yields**: 118 leads from single repo clone using `git clone --filter=blob:none --no-checkout` + `git log --all --no-merges --format='%an|%ae'`

### Nightscout / cgm-remote-monitor (rnpenguin/cgm-remote-monitor — 26 stars)
- **Type**: Blood sugar/CGM remote monitoring web server (Nightscout project)
- **Leads**: 5 commit authors — directly in blood-sugar/GLP-1 ecosystem
  - Ben West | bewest@gmail.com
  - Brandon Arbiter | brandon@tidepool.org (Tidepool = diabetes data platform)
  - Ross Haylor | rosshnaylor@gmail.com (Nightscout creator)
  - Jason Calabrese | jason.calabrese@refworks-cos.com
  - Troggy Haylor | 7r0ggy@gmail.com
- **Tags**: `health`, `blood_sugar`

## HN Algolia Results (for reference)

| Query | Hits | Emails Found | Notes |
|-------|------|-------------|-------|
| `GLP-1 diabetes` (stories) | 8 | 0 | Various authors, no GitHub profiles |
| `ozempic` (stories) | 2,895 | 0 | Large volume, no contact data |
| `show hn health wellness` (stories) | 24 | 0 | NoraWW, christalwang, erenkaradag — no emails |
| `show hn fitness weight loss` (stories) | 9 | 0 | yqiang, howardV, raffichill — checked GitHub, no emails |

## Channel Summary
- Reddit/Twitter/Forums: ❌ Permanently blocked in cron mode
- HN Algolia stories: ⚠️ Names only, zero emails across all health queries
- HN Show HN authors → GitHub profiles: ❌ 9/9 checked, no emails
- **GitHub API + clone**: ✅ Only working channel — 123+ leads from 2 repo clones
- DB cross-reference: ❌ Oliabo-edina pool exhausted (0 new humans)
