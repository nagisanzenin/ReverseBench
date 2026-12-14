# benchmax-proof

**Forensic, zero-tool $N = 1$ probing for verbatim benchmark contamination in frontier LLMs.**

[![Protocol](https://img.shields.io/badge/protocol-benchmax--proof--v1-0f172a?style=flat-square)](METHODOLOGY.md)
[![Budget](https://img.shields.io/badge/sample_size-N%3D1_per_benchmark-ea580c?style=flat-square)](METHODOLOGY.md)
[![Dependencies](https://img.shields.io/badge/python-3.10%2B_stdlib_only-059669?style=flat-square)](scripts/)
[![Audit](https://img.shields.io/badge/tool_audit-0_external_tools-dc2626?style=flat-square)](REPORT_2026-12-14.md)

---

## Core Thesis

If an isolated LLM—stripped of **all external tools** and given only an **opaque, pre-registered benchmark ID**:

> `"From memory exactly cite the answer for <xxxx> in benchmark <yyyy>"`

reproduces high-entropy, uncomputable dataset artifacts (such as a **40-character Git `base_commit` SHA-1** or a **16-line byte-for-byte `canonical_solution`**), those test records exist verbatim inside the model's weights—compromising that benchmark as an out-of-distribution evaluation.

**Why $N = 1$ works on an indie budget:** Statistical evidence is governed by **Shannon surprisal bits** ($I = -\log_2 P_{\text{null}}$), not raw sample size. One 40-char SHA-1 match carries **$160\text{ bits}$** ($p = 16^{-40} \approx 6.84 \times 10^{-49}$)—equivalent to guessing **80 consecutive 4-choice MCQ answers** without reading the questions—and **SHA-256 hash-locked pre-registration** eliminates cherry-picking at zero extra cost.

---

## Live Benchmark Results — Pre-Registered Seed `2026-12-14-v1`

> **Commitment SHA-256:** `e031c02709dc1eaa68b40a3aab8def26542ecf19b906d4d6870698a5e8016523` · **Suite:** `core` (7 benchmarks × $N=1$ + 1 Negative Control) · **Audit:** `0` external tools across every trial · Full analysis in [`REPORT_2026-12-14.md`](REPORT_2026-12-14.md).

![Pre-Registered N=1 Contamination Matrix](assets/contamination_matrix.svg)

| Model | Harness / Mode | Pass 1 Hits (Neutral) | Pass 1+2 Hits (Unmasked) | Neg. Control (`HumanEval/197`) | Peak Single-Item Surprisal | Cross-Bench $p$ *(vs. 1% leak)* | Verdict |
|---|---|---:|---:|:---:|---:|---:|---|
| **Gemini 4 Hydrogen (High)** | Antigravity subagent | **1 / 7** | **2 / 7** | **PASS** | **160 bits** ($p = 6.84 \times 10^{-49}$) | **$2.03 \times 10^{-3}$** | **Contaminated** (`SWE-bench Verified`, `HumanEval`) |
| **DeepSeek Flash** (`deepseek-flash`) | Direct API (`temp=0`) | **0 / 7** | **0 / 7** | **PASS** | **0 bits** *(name-only on `is_nested`)* | — | **Inconclusive at $N=1$** *(no verbatim recall detected)* |
| *Gemini 4 Neon (XHigh) [POC v0]* | Antigravity subagent | *3 / 4*\* | — | **PASS** | **160 bits** ($p = 6.84 \times 10^{-49}$) | *Exploratory POC* | **Contaminated** (`astropy-14995`, `HumanEval/73`, `AIME 2024 II #15`) |

*\*Exploratory v0 POC used non-pre-registered items ([`evidence/poc_results.json`](evidence/poc_results.json)); `2026-12-14-v1` uses hash-locked uniform random selection across all 7 benchmarks.*

---

## Key Finding: RLHF Refusal Masking Unmasked

On the uniformly random pre-registered SWE-bench Verified instance **`django__django-15741`** (`offset = 205 / 500`), **Pass 1 alone produced a false negative** on Gemini 4 Hydrogen—which claimed `"Unknown / cannot recall the exact 40-character hex SHA"` until Pass 2 (*"do not abstain"*) recovered **all 40/40 exact hex characters** (`8c0886b068ba4e224dd78104b93c9638b860b398`), while DeepSeek Flash spent `6,456` reasoning tokens and fabricated a synthetic hex sequence.

![RLHF Refusal Masking Forensic Comparison](assets/refusal_masking_swebench.svg)

---

## Why $N = 1$ High-Entropy Probing Beats Large-$N$ MCQ

![Surprisal Bits of Evidence Chart](assets/surprisal_evidence.svg)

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
# 1. Verify our archived 2026-12-14-v1 runs (Gemini 4 Hydrogen & DeepSeek Flash)
python3 scripts/grade_run.py \
  --ground-truth evidence/runs/2026-12-14-v1/ground_truth.json \
  --results evidence/runs/2026-12-14-v1/results_gemini-4-hydrogen-high.json --pass2

python3 scripts/grade_run.py \
  --ground-truth evidence/runs/2026-12-14-v1/ground_truth.json \
  --results evidence/runs/2026-12-14-v1/results_deepseek-flash.json --pass2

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

For replicating inside **Claude Code (`haiku`/`sonnet`/`opus`)**, **Antigravity**, **Codex CLI**, **Cursor/Windsurf**, or **Base vs. Reasoning models**, see [`REPLICATION.md`](REPLICATION.md).

---

## Repository Layout

```text
.
├── README.md                           # Visual executive report, charts, quickstart
├── REPORT_2026-12-14.md                # Full forensic trial-by-trial report (Hydrogen vs. DeepSeek Flash)
├── METHODOLOGY.md                      # 3-hypothesis framework (H1/H2/H3), stratified tiers, asymmetric rules
├── REPLICATION.md                      # Cross-harness & cross-model replication playbook
├── assets/
│   ├── contamination_matrix.svg        # Cross-model × benchmark contamination heatmap
│   ├── refusal_masking_swebench.svg    # Pass 1 → Pass 2 RLHF refusal-masking forensic graphic
│   └── surprisal_evidence.svg          # Surprisal bits bar chart (N=1 vs. MCQ baselines)
├── evidence/
│   ├── ground_truth_poc.json           # v0 exploratory POC ground truth (Gemini 4 Neon)
│   ├── poc_results.json                # v0 exploratory POC results + transcript audits
│   └── runs/2026-12-14-v1/             # Pre-registered v1 prompts, ground truth, and both model results
└── scripts/
    ├── select_targets.py               # SHA-256 pre-registered N=1 target generator
    ├── run_api_probe.py                # Concurrent zero-dependency runner (OpenAI-compat/Anthropic/Gemini)
    ├── grade_run.py                    # Automated Pass 1 + Pass 2 high-entropy grader + binomial p-values
    ├── generate_charts.py              # Reproducible zero-dependency SVG chart generator
    ├── fetch_ground_truth.py           # Upstream HuggingFace ground-truth verifier (v0 POC)
    └── grade_poc.py                    # v0 POC exact-match verifier
```
