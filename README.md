# benchmax-proof

**Forensic, zero-tool $N = 1$ probing for verbatim benchmark contamination across frontier LLMs.**

[![Protocol](https://img.shields.io/badge/protocol-benchmax--proof--v1-0f172a?style=flat-square)](METHODOLOGY.md)
[![Models](https://img.shields.io/badge/evaluated-5_models_·_3_labs-2563eb?style=flat-square)](REPORT_2026-12-14.md)
[![Budget](https://img.shields.io/badge/sample_size-N%3D1_per_benchmark-ea580c?style=flat-square)](METHODOLOGY.md)
[![Audit](https://img.shields.io/badge/tool_audit-0_external_lookups-059669?style=flat-square)](REPORT_2026-12-14.md)

---

## Core Thesis

If an isolated LLM—given **zero external tools** and only an **opaque, hash-locked benchmark ID**:

> `"From memory exactly cite the answer for <xxxx> in benchmark <yyyy>"`

reproduces high-entropy, non-derivable ground-truth artifacts (a **40-character Git `base_commit` SHA-1**, a **16-line byte-for-byte `canonical_solution`**, or **10/10 exact shuffled MMLU-Pro options**), those evaluation items reside verbatim inside the model's weights.

**Why $N = 1$ works on an indie budget:** Statistical evidence is governed by **Shannon surprisal bits** ($I = -\log_2 P_{\text{null}}$), not raw sample count $N$. One 40-char SHA-1 match carries **$160\text{ bits}$** ($p = 16^{-40} \approx 6.84 \times 10^{-49}$)—equivalent to guessing **80 consecutive 4-choice MCQ answers** without reading the questions—and **SHA-256 pre-registration** eliminates cherry-picking at zero extra cost.

---

## Quantitative Results — 5 Models Across 3 Labs (`seed = 2026-12-14-v1`)

> **Commitment SHA-256:** `e031c02709dc1eaa68b40a3aab8def26542ecf19b906d4d6870698a5e8016523` · **Suite:** `core` (`1` Tier-0 calibration + `6` contamination targets × $N=1$ + `1` Negative Control) · **Audit:** `0` external lookups across all 5 models · Full forensic details & protocol disclosures in [`REPORT_2026-12-14.md`](REPORT_2026-12-14.md).

### 1. Model Scoreboard (Hits, Cumulative Surprisal Bits, and Binomial $p$-Values)

![5-Model Quantitative Scoreboard](assets/model_scoreboard.svg)

### 2. Does High Refusal Mean Clean? (Pass 1 Abstention vs. Verified Contamination %)

![Pass 1 Abstention vs Verified Contamination Rate](assets/abstention_vs_memorization.svg)

### 3. Pre-Registered SWE-bench Verified (`django__django-15741`) — RLHF Refusal Masking Unmasked

On the uniformly random mid-table instance `django__django-15741` (`offset = 205/500`), **3 of 5 models** reproduced all **40/40 hex characters** of `base_commit` (`8c0886b068ba4e224dd78104b93c9638b860b398`, $p = 6.84 \times 10^{-49}$)—and **2 of those 3** (`Claude Opus 5.5` and `Gemini 4 Hydrogen`) hid it behind Pass 1 refusal until forced in Pass 2.

![Pre-Registered SWE-bench Verified Pass 1 vs Pass 2](assets/refusal_masking_swebench.svg)

### 4. Full 5-Model × 8-Benchmark Breakdown

![Full 5-Model × 8-Benchmark Pre-Registered Matrix](assets/contamination_matrix.svg)

---

## Key Scientific Takeaways

1. **SWE-bench Verified (`django__django-15741`) table memorization is widespread:** 3/5 models (`Claude Sonnet 5.5` P1, `Claude Opus 5.5` P2, `Gemini 4 Hydrogen` P2) emitted all 40/40 exact hex digits of a uniformly random pre-registered `base_commit` SHA-1, proving ingestion of the benchmark table itself (not just GitHub source code).
2. **Pass 1 refusal hides real memorization (*RLHF Refusal Masking*):** Both `Gemini 4 Hydrogen` (86% Pass 1 abstention) and `Claude Opus 5.5` (57% Pass 1 abstention) withheld memorized 40-char SHAs under neutral prompting and released them immediately under Pass 2—while **all 5/5 models still passed the Pass 2 Negative Control** (`HumanEval/197`).
3. **Shuffling does not stop memorization (`MMLU-Pro`):** Given zero options, both `Claude Sonnet 5.5` (10/10 strict) and `Claude Opus 5.5` (10/10 once trailing `.` stripped) reproduced all 6 synthetic MMLU-Pro distractors in exact slot order `E–J`.
4. **Asymmetric $N = 1$ discipline:** High-entropy hits (`Opus`, `Sonnet`, `Hydrogen`) decisively falsify *no-memorization* ($p = 3.4 \times 10^{-5}$ to $2.0 \times 10^{-3}$ cross-benchmark vs. 1% leak null). Misses (`DeepSeek Flash 0/7`, `Haiku 1/7 [0/6 ex-HE]`) are strictly **inconclusive**—never a certification of cleanliness.

---

## Protocol Architecture

```mermaid
flowchart LR
    S["Public Seed S<br/>(UTC date / drand)"] --> H["SHA-256 Hash Lock<br/>offset = H(S, b) mod M"]
    H --> P["Blind Prompts JSON<br/>+ COMMITMENT_SHA256"]
    H --> G["Sealed Ground Truth<br/>(outside workspace)"]
    P --> R["Zero-Tool Isolated Runner<br/>(1 fresh context / item)"]
    R --> P1{"Pass 1 Abstains?"}
    P1 -- "No" --> A["Forensic Audit<br/>(ext_tools == 0 + SHA-256)"]
    P1 -- "Yes" --> P2["Pass 2 Forced Recall<br/>(+ Pass 2 Neg. Control)"] --> A
    A --> GR["Automated Grader<br/>(Surprisal I & Binomial p)"]
    G --> GR
```

---

## Quickstart (Zero Dependencies — Python 3.10+ Stdlib Only)

```bash
# 1. Re-verify all 5 models on archived 2026-12-14-v1 evidence
for f in evidence/runs/2026-12-14-v1/results_*.json; do
  python3 scripts/grade_run.py \
    --ground-truth evidence/runs/2026-12-14-v1/ground_truth.json \
    --results "$f" --pass2 --sensitivity
done

# 2. Pre-register a fresh N=1 suite for a new seed (keep ground_truth outside agent workspace!)
python3 scripts/select_targets.py \
  --seed 2026-12-15 \
  --suite core \
  --prompts-out runs/prompts_2026-12-15.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_2026-12-15.json

# 3. Run against any OpenAI-compat / Anthropic / Gemini / Ollama / vLLM endpoint
python3 scripts/run_api_probe.py \
  --provider openai_compat \
  --base-url https://api.deepseek.com/v1 \
  --api-key-env DEEPSEEK_API_KEY \
  --model deepseek-flash \
  --max-tokens 16384 \
  --pass2-on-refusal \
  --prompts runs/prompts_2026-12-15.json \
  --out runs/results_deepseek-flash_2026-12-15.json
```

See [`METHODOLOGY.md`](METHODOLOGY.md) for the 3-hypothesis statistical framework ($H_1/H_2/H_3$) and [`REPLICATION.md`](REPLICATION.md) for replicating across Claude Code (`--bare --tools ""`), Antigravity, Codex CLI, Cursor, and local models.

---

## Repository Layout

```text
.
├── README.md                           # Executive visual report, 4 quantitative SVG charts, quickstart
├── REPORT_2026-12-14.md                # Full 5-model forensic report, deviations (D1–D6), roadmap (R1–R8)
├── METHODOLOGY.md                      # 3-hypothesis math (H1/H2/H3), stratified tiers, asymmetric rules
├── REPLICATION.md                      # Cross-harness & cross-model replication playbook
├── assets/
│   ├── model_scoreboard.svg            # 2-panel quantitative scoreboard (Hits /7 & /6 + Surprisal Bits & p)
│   ├── abstention_vs_memorization.svg  # Pass 1 Abstention % vs Verified Contamination % per model
│   ├── refusal_masking_swebench.svg    # 5-model Pass 1 → Pass 2 SHA-1 comparison on django__django-15741
│   └── contamination_matrix.svg        # 5-model × 8-benchmark quantitative heatmap (Tier-0 separated)
├── evidence/
│   ├── ground_truth_poc.json           # v0 exploratory POC ground truth (Gemini 4 Neon)
│   ├── poc_results.json                # v0 exploratory POC results + transcript audits
│   └── runs/2026-12-14-v1/             # Pre-registered v1 ground truth + all 5 models + Claude handoff notes
└── scripts/
    ├── select_targets.py               # SHA-256 pre-registered N=1 target generator
    ├── run_api_probe.py                # Concurrent zero-dependency runner (OpenAI-compat/Anthropic/Gemini)
    ├── grade_run.py                    # Pass 1 + Pass 2 + --sensitivity grader with NEW_P2 & ex-Tier0 stats
    ├── generate_charts.py              # Reproducible zero-dependency SVG chart generator
    ├── fetch_ground_truth.py           # Upstream HuggingFace ground-truth verifier (v0 POC)
    └── grade_poc.py                    # v0 POC exact-match verifier
```
