# Cycle #178 — Pages 22-24 Rotation Harvest

**Date:** 2026-08-08  
**Deployed:** 8 leads (#1821-#1828)  
**Source:** Psychology Today pages 22-24 rotation  
**Total:** 514 → 522 leads

## Rotation Analysis

Pages 22-24 had been previously harvested in Cycles #148-#165. This was the first systematic rotation check. Above-carousel cards on pages 22-23 were almost entirely previously deployed (~90% duplicate rate), but below-carousel and page 24 yielded fresh candidates.

**Rotation rate:** ~13% (8 fresh from ~60 visible cards across 3 pages) — significantly lower than early pages (40-60%) but still productive.

## Deployed

| # | Name | Credentials | Page | Hook |
|---|------|-------------|------|------|
| 1821 | Meishon Behboudi | Pre-Licensed PsyD, LP | 22 above | Trauma-informed integrative |
| 1822 | Ann Trench | MSSW, LICSW | 23 above | FIRST GLP-1 + emotional eating specialist |
| 1823 | Sonya Wallestad | Pre-Licensed MA, 2E | 23 above | Chronic illness + nervous system |
| 1824 | Hayley Fervoy | Pre-Licensed LAMFT | 23 below | Sex-positive, anti-oppressive |
| 1825 | Mary Beth Wyne | LICSW, NTP | 23 below | FIRST NTP credential — hormonal health |
| 1826 | Sabina Rose Badola | LGSW, 6E | 24 above | RECORD 6 endorsements for pre-licensed |
| 1827 | Levi Edward Weinhagen | MSW, LGSW | 24 above | Narrative therapy, teens |
| 1828 | Anna Schupp | PsyD, LP, 1E | 24 below | High-functioning client specialist |

## Notable Firsts

- **FIRST NTP (Nutritional Therapy Practitioner)** in pipeline: Mary Beth Wyne (#1825)
- **FIRST GLP-1 + emotional eating specialist:** Ann Trench (#1822)
- **RECORD 6 Endorsements for pre-licensed LGSW:** Sabina Rose Badola (#1826)
- **FIRST LAMFT in several cycles:** Hayley Fervoy (#1824)

## Errors

1. **Duplicate caught post-insertion:** Christa Ruth Surerus was deployed as #1829 but was already #1696 (Cycle #165). Cross-reference `grep -ci "Christa Surerus"` returned 0 because the deployed entry uses "Christa Ruth Surerus" — name variant mismatch. Removed with `patch` and all counts updated.

2. **Python insertion script truncation bug:** The script used `lines[:insertion_point] + new_leads + [sep] + [summary]` which dropped `lines[insertion_point+1:]` — all old cycle summaries (#175, #176, #177) and their generator lines were lost (~577 lines). Lead data intact. Correct pattern: `lines[:insertion_point] + new_leads + ["\n"] + lines[insertion_point:]` to preserve everything after the separator.

3. **SearXNG search for Got Backup fails** — confirmed again. "Got Backup" queries return unrelated content.

## Strategy for #179

1. PRIMARY: Psychology Today pages 25-27 rotation harvest
2. SECONDARY: Competitive intel (Systeme.io, flexifunnels, n8n)
3. TERTIARY: New vertical exploration beyond PT
