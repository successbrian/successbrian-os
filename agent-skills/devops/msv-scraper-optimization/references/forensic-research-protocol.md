# Forensic Research Protocol — For Intel Arc / GPU Inference Research

**Source:** User-mandated SOP injected 2026-08-23

---

## 1. Discovery-to-Mining Loop

**Phase 1 (Discovery):** Query Exa AI or Brave Search for broad concepts to harvest high-signal domains (Intel developer documentation, specific GitHub repositories, Phoronix kernel logs).

**Phase 2 (Mining):** Execute strict, targeted searches via self-hosted SearXNG exclusively against those newly vaulted domains.

---

## 2. Advanced Query Optimization

* **Isolate Codenames:** Force exact matches for hardware strings (`"BMG-G31"` instead of `Battlemage BMG-G31`).
* **Target the Code Level:** Append `site:github.com` along with terms like `issue`, `pull request`, or `commit`.
* **Exclude Consumer Noise:** Always append `-gaming -fps -benchmark -review` when researching GPUs.

---

## 3. Intel AI & Inference Lexicon

When researching Intel hardware for local LLM inference, automatically append:

| Layer | Terms |
|-------|-------|
| Hardware | `"XMX"`, unified memory architecture |
| Driver | `"Level Zero"`, `"Compute Runtime"`, `"intel-opencl-icd"` |
| Compilation | `"SYCL"`, `"oneAPI"`, `"DGGML_SYCL"`, `"icpx"` |
| Framework | `"IPEX-LLM"`, `"vLLM Intel backend"` |

---

## 4. Forensic Fallback Protocol

When initial web search returns consumer noise, marketing fluff, or SEO blogs:

### 1. Discard and Reset
Never synthesize from low-signal data. Clear retrieval memory and restart.

### 2. Shift to Restricted Mining
Stop open-web search. Restrict SearXNG exclusively to high-signal developer environments:
- `site:github.com`, `site:stackoverflow.com`, `site:kernel.org`
- `filetype:md` or `filetype:pdf`

### 3. Apply Advanced Search Operators
- **Exact Error Matching:** Search exact terminal output in quotes (`"segmentation fault" AND "DGGML_SYCL"`)
- **Negative Filter:** Append `-gaming -fps -review -buy -benchmark -tutorial -best`
- **Code-Level Keywords:** Inject `issue`, `pull request`, `commit`, `workaround`, `deprecated`, `logs`

### 4. Scout-to-Miner Architecture
- **Discovery (Scout):** Exa AI for semantic meaning ("GitHub repositories discussing Intel Arc Battlemage IPEX-LLM compatibility")
- **Mining:** Vault high-signal domains → SearXNG restricted scrape