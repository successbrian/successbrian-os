# Water Heater Opportunity Analysis System — Reference Implementation

This document describes the opportunity analysis system built for evaluating emergency water heater replacement services in areas beyond Home Depot's 40-mile service radius. It serves as a concrete example of applying the Local Service Business Vetting Framework from the opportunity-vetting skill.

## System Overview

The system consists of three integrated components:
1. **PostgreSQL Database**: Structured storage for opportunity data
2. **Python Interface Layer**: Easy data access and manipulation  
3. **Documentation & Preparation**: For knowledge sharing and future AI integration

This follows the "Data-First Approach" technique: when search tools are limited/unreliable, build local databases to store verified information and create validation scripts.

## Component Details

### 1. PostgreSQL Database Schema (`code/schema.sql`)
Designed to capture all relevant data for opportunity analysis:

**Core Tables:**
- `store_locations`: Home Depot store information (for distance calculations)
- `opportunity_zones`: Areas >40 miles from HD stores with demographic/market data
- `market_signals`: Time-series data on market indicators (housing age, failure rates, etc.)
- `competitive_landscape`: Local competition analysis in each zone
- `financial_projections`: Revenue/cost projections under different scenarios

**Key Design Patterns:**
- Foreign key relationships for data integrity
- Appropriate data types (DECIMAL for financials, INTEGER for counts)
- Indexes on frequently queried columns (state, zone_code, scenario_name)
- JSON-equivalent arrays for variable-length fields (services_offered, secondary_counties)
- Audit timestamps (created_at, updated_at)

### 2. Python Database Interface (`scripts/db_interface.py`)
Provides programmatic access to the opportunity data:

**Key Features:**
- Connection management with environment variable configuration
- Methods for retrieving zones, zone details, and related data
- Methods for adding new data (zones, market signals, etc.)
- Proper error handling and resource cleanup
- RealDictCursor for dictionary-style access to results

**Usage Pattern:**
```python
db = WaterHeaterDB()
zones = db.get_opportunity_zones(state='WY')
wy_nw = db.get_zone_details('WY-NW')
# Access related data: wy_nw['market_signals'], wy_nw['competitive_landscape'], etc.
db.close()
```

### 3. Documentation & Knowledge Preparation
- `docs/README.md`: Executive summary, methodology, findings, next steps
- `anythingllm/README.md`: Preparation for AI workspace integration
- Schema.sql and db_interface.py include inline documentation

## Validation & Verification

The system includes built-in verification approaches:
1. **Schema Verification**: SQL script that creates, populates, and validates the schema
2. **Component Verification**: Python script that checks file existence, content, and syntax
3. **Ad-hoc Verification**: Combined check of schema, interface, and database connection

## How This Embodies the Local Service Business Vetting Framework

### Service Gap Analysis
- `opportunity_zones.radius_miles_from_hd` stores minimum distance to nearest HD store
- Zones selected based on being >40-50 miles from service coverage

### Market Signal Assessment
- `market_signals` table tracks:
  - Housing age (`median_home_age_years`)
  - Failure rates (`wh_failure_rate_monthly`) 
  - Building permits (`building_permits_annual`)
  - Population growth (`annual_population_growth_pct`)
- Time-series capability allows trend analysis

### Competitive Landscape
- `competitive_landscape` table captures:
  - Competitor type (local_plumber, big_box, specialist)
  - Service area (`service_area_miles`)
  - Emergency response time (`emergency_response_time_hrs`)
  - Pricing tier (`price_tier`)
  - Google ratings and review counts

### Financial Modeling
- `financial_projections` table supports:
  - Multiple scenarios (conservative, aggressive, pessimistic)
  - Year-over-year projections
  - Detailed cost breakdown (COGS, labor, overhead, marketing, etc.)
  - Key metrics (monthly profit, ROI, payback period)

### Validation Steps
- The system enables the recommended validation steps:
  - Distance verification (through zone radius data)
  - Market signal pulling ( Census data stored in market_signals)
  - Competition scan (competitive_landscape populated with Google Business data)
  - Lead test tracking (could extend to track ad campaign results)

## Extending This System

To adapt this system for other opportunity types:

1. **Modify the Schema**:
   - Adjust opportunity_zones columns for different demographic/market factors
   - Add/remove market signal types as relevant
   - Update competitive landscape fields for different service types
   - Modify financial projection assumptions

2. **Update the Python Interface**:
   - Add methods for new query patterns as needed
   - Extend validation helpers for different data types

3. **Extend Documentation**:
   - Update README.md with new opportunity-specific guidance
   - Add opportunity-specific reference files

## Key Lessons Learned

1. **Start Small, Validate Early**: Begin with 1-2 zones to test assumptions before scaling
2. **Data Quality Over Quantity**: Better to have verified data on fewer zones than unverified data on many
3. **Separate Concerns**: Database (storage) ↔ Interface (access) ↔ Documentation (knowledge)
4. **Make It Runnable**: Include verification scripts to ensure system integrity
5. **Prepare for AI Integration**: Structure data and documentation to be LLM-friendly
6. **Focus on Actionable Metrics**: Design schema to directly support go/no-go decisions

## Files in this Reference

- `references/water-heater-opportunity-system.md` - This file
- `code/schema.sql` - PostgreSQL schema with sample data
- `scripts/db_interface.py` - Python database interface
- `docs/README.md` - Executive summary and guidance
- `anythingllm/README.md` - AnythingLLM workspace preparation

This system was built and verified during a session analyzing emergency water heater replacement opportunities, demonstrating how to apply opportunity-vetting principles to create a reusable analysis system.