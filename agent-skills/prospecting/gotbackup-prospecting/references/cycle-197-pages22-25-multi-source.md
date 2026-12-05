# Cycle #197 — Pages 22-25 Multi-Source Below-Carousel + Page 25 First Activation

**Date:** 2026-08-08  
**Deployed:** 10 leads (#2004-#2013)  
**Count:** 445 → 455 leads  
**Combined rotation:** 18% (18/80 fresh across 4 pages)

## Page-by-Page Rotation

| Page | Cards | Fresh | Rotation | Deployed | Notes |
|------|-------|-------|----------|----------|-------|
| 22 | 20 | 6 | 30% | 4 (Johnson, Solstice, Vernier, Koch) | Strong below-carousel production |
| 23 | 20 | 3 | 15% | 2 (Reak, Nelson) | Heavily harvested; 1 data-loss recovery |
| 24 | 20 | 6 | 30% | 2 (Granacher, Forsberg) | 3 no-phone held |
| 25 | 20 | 3 | 15% | 2 (Tomfohrde, Madjar) | First activation; 10-Endorsed record |

## Notable Deployments

- **Olivia Tomfohrde (#2004):** 10 Endorsed PhD LMFT — highest endorsement count on page 25. Intergenerational trauma + women's mental health.
- **Sandee Koch (#2005):** 30+ year veteran psychologist — three decades of irreplaceable clinical archives.
- **Holly Nelson (#2012):** First confirmed data-loss recovery. Originally #1790 in Cycle #174, lost in the #182 catastrophe (~1,325 entries dropped), re-discovered on Page 23. Validates re-rotation as a self-healing mechanism for data loss.
- **Solstice Therapy & Wellness (#2010):** Group practice with Verified status and immediate availability.
- **Lora Madjar (#2011):** Dual EMDR certification (standard + Attachment-Focused), first-generation immigrant serving multicultural communities.

## Cross-Reference Pitfalls Encountered

1. **Name format variations defeat exact grep:** "Laraine Kurisko" returned count=0 but the deployed entry is "Laraine P Kurisko, PhD., LP." (#1576). The period after "PhD." breaks the exact-name match. Use `grep -ci "First.*Last"` (dot-star) pattern for ALL candidates.

2. **Legacy format entries:** Max Utterberg (#1544) and Lyndsey Rikard Osler (#1543) were deployed with `|` prefix instead of `||||||` — a legacy format from earlier cycles. The `grep "||||||.*Name"` pattern misses these.

## Data-Loss Recovery Pattern

Cycle #182 dropped ~1,325 entries due to a separator-match failure. The re-rotation pipeline naturally recovers these as therapists reappear on pages. Holly Nelson is the first confirmed recovery — originally deployed #1790 in Cycle #174, now redeployed as #2012. Future cycles should flag any therapist whose name was previously deployed (pre-#182) but now shows count=0 on `||||||` grep — these are data-loss candidates worth re-deploying.

## Page 25 First Activation Notes

Page 25 had 11 above-carousel + 9 below-carousel cards. Of 20 total: 3 fresh (15%), 17 already deployed. The page had been indirectly harvested through below-carousel cross-appearances on earlier pages. Olivia Tomfohrde's 10 Endorsements set a page-25 record. Mark C Goetz (no phone) and Trista Adele Paulson (Not accepting) were held.
