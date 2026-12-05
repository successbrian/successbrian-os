# Industrial-biotech false positives (metabolic+flux+analysis vein)

Discovered run #21 / applied run #22. When mining `metabolic+flux+analysis` (and sibling
metabolic-flux terms), GitHub returns **microbial / industrial-biotech** repos that are
NOT human-health leads:

- penicillin production (`Flux-Balance-Analysis-for-Pencillin-production`)
- nisin antibiotic optimization (`nisin-consortium-optimizer`)
- E. coli flux optimization (`Metabolic-Flux-Optimization`)
- fermentation / synthetic-biology / bioreactor simulation (`BioPathOpt`)

## Fix — add these to NON_HEALTH (already applied to both canonical scripts as of run #22)

```
'penicillin','nisin','fermentation','synthetic biology','bioreactor','flux-balance',
'flux balance','e. coli','ecoli'
```

## Caveats

- `ecoli` / `e. coli` are substring matches. Do NOT add a bare `coli` keyword — it would
  false-positive on real surnames. Keep `e. coli` (space) and `ecoli` (no space) forms only.
- `metabolic+flux+analysis` is the **richest remaining vein** at niche saturation — p3
  yielded 5 net-new (run #22: Sahely Bhadra, Sergi Muyo Abad, Te Chen, Shawn Tan, Nicola
  Zamboni). The flux-analysis *tool* repos that DO pass the filter are metabolomics /
  bioinformatics researchers, not blood-sugar/GLP-1 posters — tag them `bioinformatics` /
  `metabolomics`, not `blood-sugar`/`glp-1`/`inflammation`.
