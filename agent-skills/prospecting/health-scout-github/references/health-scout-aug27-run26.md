# Health Scout — Aug 27 run #26 (altair cron, page-3/4 peptide pools + fresh terms)

## Result
**11 net-new people / 11 emails + 1 new email for existing person (Rodrigo Ochoa → Novo Nordisk).**
DB IDs 270210234–270210244. Niche still yielding at page-3/4 depths of peptide pools and
via fresh brand/peptide topic terms, but page-1 of all fresh terms is now fully mined.

## Angles used (sort=stars, per_page=8; page-depth via git clone full-log, zero core API)

| Term | Result |
|------|--------|
| `peptide+calculator` p1 | Bryson Gibbons (PNNL-Comp-Mass-Spec, @pnnl.gov); KJ Hansen (initials — skipped) |
| `glp1+coach` p1 | Mateus Reis (glp1-ai-coach) |
| `peptide+protocol` p3 | Soheyl Rafi (@databricks.com); Rodrigo Ochoa (raoc@novonordisk.com — new email for existing person) |
| `peptide+reconstitution` p3 | Tim Golds (@stmc.co.uk) |
| `glp1+weight` p1 | Steven Luo (glp1_weight_regain_analysis) |
| `peptide+stack` p4 | Amari Thomas |
| `peptide+protocol` p4 | Gerard Grenville, Jaron Wright, Alex Benton |
| `peptide+cycle` p2 | Monu John |
| `peptide+injection` p2 | Hasnain Ali (drhasnainalii@gmail.com) |
| `semaglutide+tracking` p1 | Saurabh Goyal (DUPE) |

Dupes skipped (email dedup vs DB): Ashrith Sagar, Mark Tyneway, Jose Luis Ojeda De Leon,
Maksim Izralevich, Anthony Sena, Navid Mosleminiya, Josh Silverbeck, Saurabh Goyal.
Bad emails filtered: `adrianphilipp@Mac.fritz.box` (`.fritz.box` home-router domain —
added a `.fritz.box`/`.box` suffix filter to `is_bad_email`).

## Key learning this run
- Page-1 of `peptide+calculator`, `glp1+coach`, `glp1+weight`, `semaglutide+tracking`
  were FRESH veins (not previously mined) — these returned net-new. Page-1 of
  `peptide+cycle`/`peptide+injection` were already mined (all dupes).
- `git clone --filter=blob:none --no-checkout --depth 50` + `git log --all --format=%an|%ae`
  is the reliable zero-core-API extraction path for page-depth sweeps (used for p3/p4).
- `.fritz.box` (FRITZ!Box home router) and `.box` local domains must be filtered — not in
  the existing mDNS TLD list (.local/.home/.lan/.internal).

## Saturation status
Remaining untapped: `peptide+stack` p5+ (75 total → p5 = 33-40), `peptide+protocol` p5+ (97),
`peptide+reconstitution` p5+ (51), `peptide+cycle` p3+ (unknown total), `peptide+injection` p3+.
Fresh terms that still have page-2 depth: `peptide+calculator` p2+, `glp1+coach` p2+,
`glp1+weight` p2+, `semaglutide+tracking` p2+. Expect ~4-8 net-new/run; vein is thinning fast.
