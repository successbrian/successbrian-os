# Workspace Naming Convention for MLM Businesses and Skins

## Overview
As of September 2026, the AnythingLLM workspace naming convention distinguishes between:
- External MLM companies that Brian builds his business in (what he promotes)
- Brian's owned MSI marketing systems (what he owns and controls)

## Naming Rules

### `*-mlm-business` — External MLM Companies
Use this suffix for workspaces representing actual MLM companies where Brian earns commissions.
These are third-party businesses with their own compensation plans, products, and compliance requirements.

**Examples:**
- `zilara-mlm-business` — Zilara MLM business (products, comp plan, BV rules)
- `gotbackup-mlm-business` — Got Backup MLM business (affiliate terms, lead gen)
- `gotta-have-traffic-mlm-business` — Gotta Have Traffic MLM business (traffic sales)

**What belongs here:**
- Company compensation plans and BV rules
- Product details and pricing
- Your login credentials and access SOPs
- Commission tracking and payment reports
- Company-specific marketing materials
- Onboarding procedures for new members

### `*-mlm-skin` — Brian's Owned MSI Marketing Systems
Use this suffix for workspaces representing Brian's owned marketing systems that promote multiple MLMs.
These are Brian's intellectual property - the funnels, branding, lead capture, and team duplication systems.

**Examples:**
- `cryptostreemz-mlm-skin` — CryptoStreemz MLM skin (Brian's crypto-focused MSI system)
- `trafficstreemz-mlm-skin` — TrafficStreemz MLM skin (Brian's traffic-focused MSI system)  
- `aegeanvedaflow-mlm-skin` — AegeanVedaFlow MLM skin (Brian's health-focused MSI system)

**What belongs here:**
- Funnel architecture and lead flow design
- Brand identity, positioning, and messaging
- Email/SMS sequences and automation
- Team duplication kits and training materials
- Traffic sources and ad creatives
- Integration points with multiple MLMs
- Brian's proprietary systems and IP

## Why This Distinction Matters

1. **Clear Ownership Boundaries**
   - `*-mlm-business` = What Brian promotes (third-party)
   - `*-mlm-skin` = What Brian owns (his IP)

2. **Correct Query Routing**
   - Questions about Zilara's comp plan → `zilara-mlm-business`
   - Questions about how CryptoStreemz routes leads to multiple MLMs → `cryptostreemz-mlm-skin`

3. **Gina's Access Organization**
   - Gina's Zilara login SOPs → `zilara-mlm-business` (business access)
   - Gina's CryptoStreemz funnel access SOPs → `cryptostreemz-mlm-skin` (system access)

4. **Prevents Confusion**
   - Avoids mixing company rules with system architecture
   - Makes it clear what Brian can change (his skins) vs what he must follow (company rules)

## Migration Note
As of September 2026, existing workspaces were migrated:
- `gotbackup` → `gotbackup-mlm-business`
- `cryptostreemz` → `cryptostreemz-mlm-skin`  
- `trafficstreemz` → `trafficstreemz-mlm-skin`
- New workspaces created: `zilara-mlm-business`, `gotta-have-traffic-mlm-business`, `aegeanvedaflow-mlm-skin`

## Usage Guidelines
When creating a new workspace:
1. Ask: Is this an external MLM company I promote? → Use `*-mlm-business`
2. Ask: Is this Brian's owned marketing/system? → Use `*-mlm-skin`
3. If unsure, default to `*-mlm-business` for safety (company rules are less mutable)

This convention ensures the AI team always knows whether they're looking at third-party requirements or Brian's own IP.