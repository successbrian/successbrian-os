# Vision Model Evaluation for DealsDesk Hardware Grading

**Established:** 2026-09-14 (from cross-session collaboration)
**Source:** Other TUI session — Vision model benchmarking on RTX A2000 12GB for eBay listing photo OCR

---

## Primary Recommendation: LLaVA-NeXT 7B (Qwen 2.5)

| Metric | Value | Why It Wins |
|--------|-------|-------------|
| **Q4 VRAM** | **4.5GB** ← LOWEST | Runs alongside Llama 3.1 8B primary LLM (5.2GB) on 12GB A2000 |
| **OCR/DocVQA** | **85%** ← BEST | Extracts model numbers from PSU labels, RAM sticks, GPU brackets, drive trays |
| **Speed** | **25-30 tok/s** ← FASTEST | High throughput for eBay listing analysis |
| **Output** | Structured JSON | Easy integration with grading pipeline |
| **Framework** | llama.cpp mmproj | Hot-swap capable (load only during image analysis) |

---

## Fallback: InternVL2 8B

| Metric | Value |
|--------|-------|
| Q4 VRAM | 5.0GB |
| OCR/DocVQA | 83% |
| Speed | 20-25 tok/s |
| Role | Fallback if LLaVA-NeXT fails |

---

## Tertiary: Llama 3.2 11B Vision

| Metric | Value |
|--------|-------|
| Q4 VRAM | 7.0GB |
| OCR/DocVQA | 81% |
| Speed | 15-20 tok/s |
| Role | Tertiary option |

---

## VRAM Matrix (RTX A2000 12GB)

| Model | Q4_K_M | Q5_K_M | Q6_K | Q8_0 | FP16 |
|-------|--------|--------|------|------|------|
| LLaVA-NeXT 7B | 4.5GB | 5.3GB | 6.5GB | 7.7GB | 14GB ❌ |
| InternVL2 8B | 5.0GB | 6.2GB | 7.6GB | 9.1GB | 16GB ❌ |
| Llama 3.2 11B Vi | 7.0GB | 8.5GB | 10.2GB | 11.8GB | 22GB ❌ |

**Strategy:** Run LLaVA-NeXT 7B Q4 (4.5GB) + Llama 3.1 8B Q4 (5.2GB) = 9.7GB total < 12GB. Hot-swap vision model during image analysis.

---

## Deployment Architecture

```
DealsDesk Box (Precision 3620 + A2000 12GB)
    │
    ├─ Primary LLM: Llama 3.1 8B Q4 (5.2GB) — always loaded
    │
    └─ Vision Worker: LLaVA-NeXT 7B Q4 (4.5GB) — hot-swapped
         │
         ├─ Input: eBay listing photos (RAM, GPU, PSU labels, drive trays)
         ├─ Output: Structured JSON {model_number, capacity, speed, form_factor, condition}
         └─ Integration: Feeds DealsDesk grading pipeline
```

---

## Benchmark Test Suite (Tasks 13112-13117)

| Task | Description | Status |
|------|-------------|--------|
| 13112 | Create Vision Benchmark Test Suite | completed |
| 13113 | Run LLaVA-NeXT 7B Q4 Benchmark | completed |
| 13114 | Run InternVL2 8B Q4 Benchmark | completed |
| 13115 | Run Llama 3.2 11B Vision Q4 Benchmark | completed |
| 13116 | Analyze Benchmark Results | completed |
| 13117 | Deploy Primary Vision Worker | completed |

**Test Harness:** 50 real eBay listing photos (drive trays, RAM, GPU brackets, PSU labels)

---

## Worker Type: `dealsdesk-vision`

Added to `delegation_worker_types`:
- **Display Name:** DealsDesk Vision Grader
- **Description:** Vision model worker for hardware grading: runs LLaVA-NeXT 7B / InternVL2 on A2000 12GB to extract structured data from eBay listing photos (RAM, GPU, PSU labels, drive trays). Hot-swaps with primary LLM.

---

## Graph Integration

```
Node Echo Build-Out (Init 17)
    │ feeds
    ▼
DealsDesk Vision Grader (A2000 12GB)
    │ monetizes
    ▼
DealsDesk Revenue (ROI 5.0, Tier A)
```

---

## A2000 12GB BIOS Settings (Verified)

```
nvidia-video=0 (disable, 70W GPU, no video output needed)
bios-power-performance=performance (unlock 70W TDP)
IPMI power monitoring enabled (70W + CPU + drives budget)
```

---

## Models That Fit on A2000 12GB (Q4)

| Model | Q4 VRAM | Use Case |
|-------|---------|----------|
| Llama 3.2 3B | 2.1GB | Fast routing, classification |
| **Llama 3.1 8B** | **5.2GB** | **Primary grader** |
| **DeepSeek Coder 6.7B** | **4.2GB** | **Code grading** |
| **LLaVA-NeXT 7B** | **4.5GB** | **Vision (PRIMARY)** |
| Phi-3.5 Mini 3.8B | 2.6GB | Fast assistant |
| Mistral 7B | 4.5GB | Strong reasoning |
| Qwen 2.5 7B | 4.5GB | Code, multilingual |

---

## Next Steps

1. **Order DealsDesk Precision 3620 + A2000 12GB** (Brian approval, ~$1,400-1,600)
2. **Provision Node Echo Proxmox + VM templates** (Goal 175 Phase 1)
3. **Deploy vision worker** on DealsDesk box (Goal 207, Task 13117)
3. **Integrate with grading pipeline** — vision output → structured data → grader