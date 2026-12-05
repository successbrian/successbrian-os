# Session 2026-08-17 — Blog Themes Frontier (cron)

**35 net-new inserted** (13 name dupes, 5 email dupes from 53 candidates). DB IDs: 237511813–237511847.

## New high-yield category: blog THEMES (Hugo/Jekyll)

Theme repos are tapped by hundreds of people building their own blogs — a rich,
previously-untouched contributor pool (core SSG repos were all already mined).

| Repo | Qualified | Net-new | Notes |
|------|-----------|---------|-------|
| adityatelange/hugo-PaperMod | 24 | ~20 | Hugo theme — best find this session. Rich personal-email pool. |
| mmistakes/minimal-mistakes | 18 | ~13 | Jekyll theme (most popular). 5 dupes (Dan Jackson, Paul Gross, Dave Cross, Michael Rose, Tom Manner). |
| CaiJimmy/hugo-theme-stack | 12 | ~11 | Hugo theme. 1 pseudonym dropped ("PukNgae Cryolitia"). |
| theNewDynamic/gohugo-theme-ananke | 3 | 1 | Thin — Patrick Kollitsch (2 emails) + Joe Mooring (dupe). |
| datenstrom/yellow | 3 | 2 | Flat-file CMS. Steffen Schultz (founder), Jérôme Hodé, Robert Pfotenhauer (dupe). |

## BLOCKED (auth-gated "could not read Username")

- `cobalt-org/cobalt` — Rust SSG. Clone fails like Remark42/Castopod. Skip permanently.
- `staticman/staticman` — blog comments. Same auth-gate. Skip permanently.

## New filter lessons

- **Comma-format git names** (`Huang, Zhaoquan`) = surname-first. Normalize to
  `first="Zhaoquan", last="Huang"`. Add a comma-split rule to clean_name if recurring.
- **Pseudonyms in theme repos:** "PukNgae Cryolitia", "Queen Vinyl Da.i'gyu-Kazotetsu"
  (period+apostrophe in name) — both dropped. Theme repos attract handle-style names
  more than CMS/SSG core repos do.
- **Company/institutional emails dropped:** `yutingh@synology.com` (Tim Hsiung),
  `massimo@fsfe.org` (FSFE org). Theme repos occasionally attract vendor contributors.

## Next targets (theme repos remain wide open)

- More Hugo themes: `hugo-theme-cactus`, `hugo-theme-terminal`, `hugo-theme-dream`,
  `hugo-theme-learn`, `hugo-theme-tailwindcss-starter`.
- More Jekyll themes: `jekyll-theme-chirpy` (cotes2020/chirpy-starter — big),
  `jekyll-theme-minimal`, `just-the-docs`, `al-folio`.
- Hexo themes: `hexojs/hexo-theme-next`, `theme-next/hexo-theme-next` (very popular).
- VuePress/VitePress themes, Astro themes (`withastro/astro` already done; themes fresh).
