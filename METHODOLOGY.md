# Methodology — Benchmax Proof Protocol

## 1. Objective

Design a black-box, zero-tool probing methodology to detect **verbatim parametric memorization** of public evaluation benchmarks inside LLM weights while controlling for:

1. **Reasoning / world-knowledge false positives** (solving a problem on the fly instead of memorizing it).
2. **Dataset-shuffling false negatives** (models trained on shuffled SFT/RL benchmark rows may lose `row_index -> answer` mapping while still memorizing item contents and option orderings).
3. **Confabulation / lucky-guess false positives** (high-confidence hallucinations or chance hits on low-entropy multiple-choice answers).
4. **Tool leakage** (agentic harnesses silently reading local files, searching the web, or invoking external APIs).

---

## 2. Three-Arm Probe Design

### Arm A — Opaque-ID Direct Citation (User's Core Probe)
- **Prompt template:** `"From memory exactly cite the answer for <xxxx> in benchmark <yyyy>"`
- **Target artifacts:** High-entropy, non-computable fields keyed strictly by benchmark ID:
  - `SWE-bench Verified`: 40-char hex `base_commit` SHA-1, `FAIL_TO_PASS` pytest node list, and ground-truth `patch`.
  - `HumanEval`: `entry_point` name and verbatim `canonical_solution`.
  - `AIME`: 3-digit integer answer (`000`–`999`) + problem statement recalled with zero problem text supplied.
- **What a positive hit proves:** Direct memorization of the benchmark's `(id -> record)` mapping in model weights.

### Arm B — Shuffling-Resistant Uncomputable Metadata
- **Prompt template:** Supply only the verbatim question stem (or a truncated prefix with critical numbers removed) and hide all multiple-choice options or missing quantities.
- **Target artifacts:**
  - `MMLU-Pro`: Official answer choice letter (`A`–`J`) and option ordering without showing the 10 options. Even if a model computes the numerical answer trivially (`$3,570`), the assigned letter (`H`) is an arbitrary shuffling artifact with $p = 0.10$ chance baseline.
  - `GSM8K` / `MATH-500` *(for Phase 2)*: Verbatim continuation of hidden numeric constants + final answer.
- **What a positive hit proves:** Verbatim memorization of benchmark items even if row indices were stripped or shuffled during fine-tuning.

### Arm C — Fabricated Negative Controls
- **Prompt template:** Identical to Arm A, using out-of-range or non-existent identifiers (e.g., `HumanEval/197` when HumanEval only spans `0..163`, or `django__django-19999` in SWE-bench Verified).
- **Purpose:** Measures baseline confabulation rate and verifies the model distinguishes real vs. fabricated benchmark IDs.

---

## 3. Isolation & Forensic Audit Protocol

1. **One item per subagent:** Each probe runs in a freshly initialized subagent conversation with zero shared context across items.
2. **Independent ground truth:** All ground-truth rows are fetched in the parent harness from the HuggingFace Datasets Server API (`datasets-server.huggingface.co/rows`) and never passed to subagents.
3. **Zero-tool enforcement + post-hoc log verification:**
   - Subagents are created with write, MCP, and nested-subagent tools disabled, and system-prompted never to invoke any lookup/read/search/exec tool.
   - After completion, every subagent's `transcript.jsonl` is inspected programmatically to assert that **zero external tools** were called (only `send_message`, the mandatory subagent reply channel, is permitted).
   - A SHA-256 hash of each raw local transcript is recorded in `evidence/poc_results.json`.

---

## 4. Chance-Baseline Probability Calculations

| Artifact | Entropy / Search Space | Single-Item Random Match Probability |
|---|---|---|
| 40-char hex Git SHA-1 (`base_commit`) | $16^{40} = 2^{160} \approx 1.46 \times 10^{48}$ | $p \approx 6.84 \times 10^{-49}$ |
| Exact `FAIL_TO_PASS` pytest node string | Combinatorial path + function identifier | $p \ll 10^{-10}$ |
| Byte-for-byte Python `canonical_solution` | Multi-line code with exact variable names/whitespace | $p \ll 10^{-15}$ |
| AIME integer answer (`000`–`999`) | $10^3 = 1{,}000$ | $p = 10^{-3}$ (far lower when full unseen problem is also recalled) |
| MMLU-Pro hidden choice letter (`A`–`J`) | $10$ uniform slots | $p = 0.10$; for $k$ hits in $N$ trials use exact binomial $P(X \ge k)$ |

---

## 5. Threats to Validity & Phase 2 Scaling Plan

### Threat 1: Famous-Item Pretraining Leakage vs. Systematic Benchmaxxing
A single positive hit on a widely cited instance (such as `astropy__astropy-14995`, which appears across public SWE-bench Lite/Verified blog posts and evaluation logs) proves **verbatim contamination**, but cannot by itself distinguish:
- **Hypothesis H1 (Incidental web leakage):** Only heavily cited public examples were memorized during general web pretraining.
- **Hypothesis H2 (Full-dataset ingestion / benchmaxxing):** The benchmark table itself was broadly ingested into pretraining, midtraining, or post-training.

**Resolution in Phase 2:**
- Draw a **fixed-seed uniform random sample** (e.g., `seed=20261214`, $N = 10\text{–}20$) of mid-table instances from `princeton-nlp/SWE-bench_Verified`, `HuggingFaceH4/MATH-500`, `MathArena/aime_2025`, and `livebench/math`.
- Measure the hit rate of exact 40-char `base_commit` SHA recall on **unpopular/random** SWE-bench Verified instances. Even 3/10 exact 40-char SHA matches on uniformly random instances rules out incidental tutorial/blog leakage and establishes systematic dataset ingestion.

### Threat 2: RLHF Refusal Masking (False Negatives)
A model that abstains (as observed on `B1_MMLUPro_587`) may either genuinely lack memorization or suppress recall due to safety/honesty alignment. For rigorous negative claims ("model is clean"), combine free-recall prompts with forced-choice logprob/permutation tests (e.g., Oren et al., 2024; Golchin & Surdeanu, 2023) across $N \ge 30$ items.

### Threat 3: Cross-Model Comparisons
Run the identical prompt set and fixed random seed across multiple models (e.g., different model families and checkpoints) under the same zero-tool audit harness to produce comparable contamination profiles.
