# NPI Taxonomy Codes — Dentist Vertical Expansion (Cycle #95)

## Dentist Taxonomy

**NPI Taxonomy Code: 122300000X**
**NPI Description: "Dentist"**
**API Query:** `https://npiregistry.cms.hhs.gov/api/?version=2.1&taxonomy_description=Dentist&limit=200&skip=0`

The dentist vertical was officially opened in Cycle #95 with lead #1000 — DORSA JALAEE, D.D.S. (Fresno, CA).

### Why Dentists for Got Backup

- **200,000+ practicing dentists in the US** — massive untapped pool
- Solo practitioners with no IT staff — patient X-rays, treatment plans, insurance records
- Practice management software on personal systems with unknown backup
- High trust in their communities — endorsement carries weight
- Average practice revenue $700K+/year — can afford premium solutions

### Related Dental Taxonomies

| Code | Description | Notes |
|------|-------------|-------|
| 122300000X | Dentist | General dentistry |
| 1223G0001X | Dentist - General Practice | Most common |
| 1223P0221X | Dentist - Pediatric Dentistry | Children's practices |
| 1223X0400X | Dentist - Orthodontics | Braces/specialty |
| 1223P0300X | Dentist - Periodontics | Gum specialty |
| 1223E0200X | Dentist - Endodontics | Root canals |
| 1223S0112X | Dentist - Oral Surgery | Surgical specialty |

### Query Strategy

For broadest coverage, query the generic "Dentist" description. For targeted campaigns, use the specific taxonomy codes with `&taxonomy_code=1223G0001X` etc.

```bash
# General dentists in a state
curl "https://npiregistry.cms.hhs.gov/api/?version=2.1&taxonomy_description=Dentist&state=MN&limit=200&skip=0"

# Specific taxonomy code
curl "https://npiregistry.cms.hhs.gov/api/?version=2.1&taxonomy_code=122300000X&state=CA&limit=200&skip=0"
```

### Cycle #95 Deployment

Lead #1000: **DORSA JALAEE, D.D.S.** — Fresno, CA. abjalaee@gmail.com. Lead Score 50. First dentist in Got Backup history. Opens the entire dental vertical.
