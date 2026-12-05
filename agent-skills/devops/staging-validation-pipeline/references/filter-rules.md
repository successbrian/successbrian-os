# Filter Rules Reference

This document details the validation rules used in the staging validation pipeline.

## Rule Definitions

Each rule is a pure function: `(title: str) -> (rejected: bool, reason: str)`

### 1. I/O Shield Rule (`io_shield`)

**Purpose**: Block all I/O shield listings at any price point.

**Logic**:
```python
def rule_io_shield(title: str):
    if 'io shield' in title.lower() or 'i/o shield' in title.lower():
        return True, "I/O Shield blocked"
    return False, ""
```

**Matches**:
- "Supermicro I/O Shield H12SSL-NT H12SSW-NTR H13SSL-NT H13SVW-NT X9DR3-F X9DR7-TF+"
- "Supermicro I/O Shield H12DSI-N6 H12DSI-NT6 H12SSL-CT H12SSL-i H12SSW-iNL X9DR6-F"
- "Original Supermicro I/O SHIELD for H12DSI-NT6"
- "OEM I/O Shield For ASRock EP2C612D16C-4L Motherboard Backplate IO"
- "NEW I/O Shield For X10DRL-CT X10DRL-LN4 C612 Motherboard Backplate IO"
- "Customized I/O Shield For EP2C612D16C-4L Motherboard Backplate IO"

**Rationale**: User explicitly stated "I am not buying I/O shields. Get rid of all I/O shields, regardless of price."

---

### 2. EPS 12V Power Cable Rule (`eps_cable`)

**Purpose**: Block EPS 12V power cables for Dell PowerEdge/Precision servers.

**Logic**:
```python
def rule_eps_cable(title: str):
    if 'eps 12v power cable' in title.lower() or 'riser to eps' in title.lower():
        return True, "EPS 12V Power Cable blocked"
    return False, ""
```

**Matches**:
- "Riser to EPS 12V Power Cable For Dell PowerEdge R720 R730 For Tesla M40/P40/P100"
- "Custom EPS 12V Power Cable Dell Precision T7610 5810 7810 to Tesla M40 P40 P100"
- "Original Supermicro I/O Shield..." (Note: this is caught by io_shield rule)

**Rationale**: User confirmed they don't have Dell PowerEdge R720/R730 servers and won't run GPUs in their DL380s.

---

### 3. RAM Under 16GB Rule (`ram_under_16gb`)

**Purpose**: Block RAM listings where the individual stick/module size is under 16GB.

**Logic**:
```python
def rule_ram_under_16gb(title: str):
    ram_keywords = ['ram', 'memory', 'ddr', 'ddr3', 'ddr4']
    if any(kw in title.lower() for kw in ram_keywords):
        gb_match = re.search(r'(\d+(?:\.\d+)?)\s*gb', title.lower())
        if gb_match:
            gb_size = float(gb_match.group(1))
            if gb_size < 16:
                return True, f"RAM under 16GB ({gb_size}GB)"
    return False, ""
```

**Matches**:
- "LOT 15 G-SKILL CORSAIR NEOFORZA 4GB DDR4 PC4-3200 25600 NON ECC DESKTOP MEMORY" (4GB)
- "OWC ram 8GB 4x 2gb DDR3 1333MHz PC3-10600E Mac Pro 2009-12 ECC Memory" (2GB sticks = 8GB total)
- "SK HYNIX HMA451R7AFR8N-TF Server Memory 4GB DDR4 1Rx8" (4GB)
- "Kingston Lot Of 8Gb Memory Ram, 8GB 1Rx16 PC4-3200AA-SC0-12 Laptop" (8GB)
- "Micron 16GB (4x4GB) DDR3L-1600 MHz PC3L-12800R ECC Reg RAM" (4GB modules = 16GB total but individual sticks are 4GB)

**Passes (kept)**:
- "Kingston KTM-SX316/16G 16GB 2Rx4 PC3-12800R DDR3 ECC Server Memory RAM" (16GB single)
- "LOT 15 KINGSTON G-SKILL TEAMGROUP 16GB DDR4 MIXED SPEED" (16GB)
- "Samsung 32GB Kit 2x 16GB PC3-12800R DDR3 1600MHz ECC Reg Server RAM" (16GB sticks)
- "Advantech 32GB Kit (2x16GB) DDR4 2400 SODIMM 2Rx8 Dual Rank 1.2 - NEW" (16GB sticks)

**Threshold Logic**: 
- 16GB is the minimum acceptable individual stick/module size
- 2x8GB = 16GB total → BLOCKED (individual sticks are 8GB)
- 2x16GB = 32GB total → PASS (individual sticks are 16GB)
- 4x4GB = 16GB total → BLOCKED (individual sticks are 4GB)

---

## Testing

Run unit tests:
```bash
python3 scripts/test_filters.py
```

## Adding New Rules

To add a new validation rule:

1. Create a pure function: `(title: str) -> (rejected: bool, reason: str)`
2. Add to `VALIDATION_RULES` list as `(rule_name, rule_function)`
3. Test with `scripts/test_filters.py`
4. Update this document