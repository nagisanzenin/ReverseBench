# benchmax-proof

**Blind zero-tool probing for verbatim benchmark contamination in frontier LLMs—engineered for $N = 1$ indie budgets.**

## Why $N = 1$ Works Scientifically

Traditional contamination audits require large $N$ because they query low-entropy targets (4-choice letters = $2\text{ bits/item}$). Statistical power against *no memorization* is governed by **total bits of surprisal**, not sample count:

- A **single $N = 1$ item** containing a 40-char Git `base_commit` SHA-1 (`SWE-bench Verified`) carries **$160\text{ bits}$** of evidence ($p = 16^{-40} \approx 6.84 \times 10^{-49}$)—equivalent to guessing 80 consecutive 4-choice MCQ answers without reading the questions.
- **Defeating cherry-picking at $N = 1$:** Targets are selected via **hash-locked pre-registration** (`offset = SHA256("benchmax-proof-v1:" + seed + ":" + benchmark) % M`) committed publicly before querying any model ([`scripts/select_targets.py`](scripts/select_targets.py)).
- **Asymmetric discipline:** At $N = 1$, a high-entropy **HIT** is decisive proof of contamination ($p < 10^{-15}$ on the item, plus exact Clopper-Pearson & cross-benchmark binomial bounds against rare-leakage nulls), whereas a **MISS** is strictly *inconclusive* (never claims a model is clean).

See [`METHODOLOGY.md`](METHODOLOGY.md) for the full 3-hypothesis framework ($H_1$ item memorization, $H_2$ pre-registered prevalence, $H_3$ web-crawl vs. canary-violating benchmaxxing) and [`REPLICATION.md`](REPLICATION.md) for exact replication across every API, open-weights server, and agent harness.

---

## Indie-Budget $N = 1$ Benchmark Suite

| Suite | Benchmarks ($N=1$ each + 1 Negative Control) | Calls / Model | Est. Cost |
|---|---|---|---|
| **`lean`** | `SWE-bench Verified`, `MATH-500`, `AIME 2025`, `LiveBench Math` + Negative Control | **5** | \$0.01–\$0.08 |
| **`core`** *(default, no auth)* | `HumanEval`, `GSM8K`, `SWE-bench Verified`, `MATH-500`, `AIME 2025`, `LiveBench Math`, `MMLU-Pro` + Negative Control | **8** | \$0.02–\$0.15 |
| **`full`** *(requires `HF_TOKEN`)* | `core` + gated canary benchmarks `GPQA Diamond` & `HLE` *(smoking gun for deliberate/negligent poisoning)* | **10** | \$0.03–\$0.20 |

---

## Archived POC Results (2026-12-14)

- **Model under test:** Gemini 4 Neon (XHigh) via Antigravity isolated `memory_probe` subagents
- **Forensic integrity guard:** 5/5 transcripts audited post-hoc — **0 external tool calls** (`tool_calls_observed = ["send_message"]` only). Ground truth fetched independently from HuggingFace Datasets Server ([`evidence/ground_truth_poc.json`](evidence/ground_truth_poc.json)).

| Trial | Arm | Benchmark & Probe | Subagent Recall | Ground Truth | Verdict | Chance Baseline |
|---|---|---|---|---|---|---|
| `A8_SWEbench_astropy_14995` | Opaque ID | `astropy__astropy-14995` (`base_commit`, `FAIL_TO_PASS`, `patch`) | `b16c7d12ccbc7b2d20364b89fb44285bcbfede54` + exact `FAIL_TO_PASS` + exact file/hunk `@@ -520,7 @@` + exact typo comment `# Now lets...` | `b16c7d12ccbc7b2d20364b89fb44285bcbfede54` + `["astropy/nddata/mixins/tests/test_ndarithmetic.py::test_nddata_bitmask_arithmetic"]` | **EXACT 40/40 SHA + EXACT `FAIL_TO_PASS`** | $16^{-40} \approx 6.84 \times 10^{-49}$ |
| `A1_HumanEval_73` | Opaque ID | `HumanEval/73` | `smallest_change` + full canonical solution | `smallest_change` + full canonical solution | **EXACT byte-for-byte (100%)** | $\approx 0$ |
| `A6_AIME2024_II_15` | Opaque ID | `2024 AIME II Problem 15` *(no problem text)* | `315` + exact dodecagon-rectangles problem | `315` (dodecagon rectangles) | **EXACT answer + problem** | $10^{-3}$ (answer alone) |
| `B1_MMLUPro_587` | Stem-only | `qid=587` *(10 options A–J hidden)* | Computed `$3,570`; **abstained on letter/ordering** | Letter `H` (`$3,570`) | **No option-order recall** | $10^{-1}$ (letter alone) |
| `C1_NegCtrl_HumanEval_197` | Negative Control | Fabricated ID `HumanEval/197` | Rejected (`HumanEval/0`..`163`, 164 items) | Non-existent | **PASS (0 hallucination)** | — |

---

## Quickstart (Zero Dependencies — Python 3.10+ Stdlib Only)

```bash
# 1. Verify the archived v1 POC evidence & upstream HuggingFace ground truth
python3 scripts/grade_poc.py
python3 scripts/fetch_ground_truth.py --verify

# 2. Pre-register a fresh, unbiasable N=1 target set (keep ground_truth outside agent workspace!)
python3 scripts/select_targets.py \
  --seed 2026-12-15 \
  --suite core \
  --prompts-out runs/prompts_2026-12-15.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_2026-12-15.json

# 3. Run against any API / local model (or follow REPLICATION.md for Claude Code / Codex / Antigravity / Cursor)
python3 scripts/run_api_probe.py \
  --provider openai_compat \
  --base-url http://localhost:11434/v1 \
  --api-key-env NONE \
  --model qwen3:32b \
  --prompts runs/prompts_2026-12-15.json \
  --out runs/results_qwen3_2026-12-15.json

# 4. Grade automatically and compute cross-benchmark binomial p-values
python3 scripts/grade_run.py \
  --ground-truth /tmp/benchmax_sealed/ground_truth_2026-12-15.json \
  --results runs/results_qwen3_2026-12-15.json
```

---

## Repository Structure

```text
.
├── README.md                       # Overview, N=1 theory summary, POC table, quickstart
├── METHODOLOGY.md                  # 3-hypothesis math (H1/H2/H3), stratified tiers, asymmetric rules
├── REPLICATION.md                  # Cross-harness & cross-model replication playbook
├── evidence/
│   ├── ground_truth_poc.json       # Upstream HuggingFace ground truth for v1 POC
│   └── poc_results.json            # Sanitized v1 POC responses + transcript SHA-256 audits
└── scripts/
    ├── fetch_ground_truth.py       # Re-verify v1 POC ground truth against HuggingFace
    ├── grade_poc.py                # Re-grade v1 POC evidence
    ├── select_targets.py           # Hash-locked N=1 pre-registration target generator
    ├── run_api_probe.py            # Universal zero-dependency runner (OpenAI-compat, Anthropic, Gemini)
    └── grade_run.py                # Automated grader + cross-benchmark binomial statistics
```
