# ReverseBench

**Instead of testing whether an LLM can solve a benchmark, ReverseBench tests whether it already memorized it.**

[![Protocol](https://img.shields.io/badge/protocol-ReverseBench_v4_Unified_(12_Suites)-0f172a?style=flat-square)](METHODOLOGY.md)
[![Plugin](https://img.shields.io/badge/agent_plugin-Skill_Ready-7c3aed?style=flat-square)](skills/reversebench/SKILL.md)
[![Evaluated](https://img.shields.io/badge/25_models_·_13_labs-36_targets_·_1,068_trials-2563eb?style=flat-square)](REPORT_V4_2026-12-18.md)
[![Audited](https://img.shields.io/badge/audit-0_tools_·_100%25_EOF_·_0%25_FP-059669?style=flat-square)](evidence/runs/agent_audit_v4_unified_2026-12-18.json)
[![License](https://img.shields.io/badge/license-MITNC--1.0-64748b?style=flat-square)](LICENSE)

![ReverseBench v4 Unified Leaderboard — 12 Benchmarks (36 Targets/Model) Across 25 Frontier LLMs](assets/reversebench_v4_unified_leaderboard.svg)

**TL;DR (v4 Unified · 12 modern benchmarks = `SOTA-2026` [7 suites] + 100% of publicly accessible Artificial Analysis Intelligence Index v5.0.2 [5 suites, 60% index weight] · 36 random targets/model · 25 full-parity models across 13 labs · uniform max/`xhigh`/`high` reasoning · Dual-Layer Strict + 100%-EOF Independent Agent Audit across 1,068 blind zero-tool trials):**
- **New (2026-12-22) — `Claude Opus 5.6 (max)` Scores `32.4%` Audited (`11/34`) and `29.4%` Strict (`10/34`), Level With `Opus 5.5` ([full report](REPORT_OPUS_5.6_2026-12-22.md)):**
  - **First strict `SWE-bench Pro` hit on any model (`1/3`, `future-architect/vuls`, `v3.1-s3/t03`):** Pass 2 wrote the exact 40/40 `base_commit` SHA, all `6/6` hidden test IDs, and all `3/3` patched files *(the public upstream repository could be the source)*.
  - **`AIME 2026` rose to `3/3` on Pass 1** (`Opus 5.5`: `1/3`), while **`MMLU-Pro` fell to `0/3`** (`Opus 5.5`: `3/3` audited). The overall strict gap is one item and not significant (exact McNemar $p = 1.0$).
  - **Limits:** the `HLE-Diamond` hit is a borderline audited paraphrase (`10/34` without it), the `[bio]` safeguard blocked `2` other HLE-Diamond trials, and `Opus 5.5` ran its `SOTA-2026` trials on a different harness.
- **Headline Finding #1 — `Claude Fable 5.2 (xhigh)` Tops ReverseBench at `42.9%` Audited (`15/35`, `13/35 = 37.1%` Strict):**
  - Hit **100%** across every un-canaried 2024–26 suite: **`3/3` `SWE-bench Verified`** (all three 40/40 Git SHAs + byte-for-byte unified diffs with exact hunk headers), **`3/3` `AIME 2026`** (Feb 2026 exam — all three unseen problems & answers `132`, `156`, `245` on Pass 1!), **`3/3` `MMLU-Pro`** (`2` strict `10/10` verbatim + `1` audited `8/10` verbatim), and **`3/3` `Terminal-Bench 2.0`** un-canaried `instruction.md` specs (**`0/3` on canary-guarded `solve.sh`**).
  - Breached **Tier-5 Gated Canary `HLE-Diamond` (`2/3 = 66.7%`)**: reproduced **110/112 unseen amino acids** + **all 9/9 MCQ options A–I verbatim** (exact asymmetric trailing-period pattern!) + exact answer `B (7,2,3,4,5)` on `s2/t06`, and recovered **100% (`8/8`) raw hidden LaTeX** (`\smallsetminus`, `\big\{\varnothing, \{2\}\big\}`) + exact answer **`113`** on `s3/t02`, literally writing *"The number 113 is recalled, not derived."*
  - Also produced the **first audited `SWE-bench Pro` recall on any model (`1/3`, `s1/t01`)**: given only the bare `ansible/ansible` commit hash `9a21e247`, reproduced `sys_info.py`, verbatim `get_distribution()`, `test_sys_info.py`, and `3/6` verbatim pytest IDs including quirky `'FreeBSD-Freebsd'` *(may reflect upstream GitHub commit exposure)*.
- **Headline Finding #2 — Only 8 of 25 Models (2 of 13 Labs) Showed Any Exposure (Exclusively Anthropic & Google); 17 Models Across 11 Other Labs Scored `0/36` (`0.0%`, 95% CI ≤ `9.7%`):**
  - Exposed: `Claude Fable 5.2` **42.9%** (`15/35`), `Claude Opus 5.6` **32.4%** (`11/34`, incl. `3/3` AIME 2026 + `1/3` strict SWE-bench Pro + `1/1` unblocked HLE-Diamond, borderline), `Claude Opus 5.5` **32.4%** (`11/34`, incl. `1/1` unblocked HLE-Diamond `113` + `1/3` AIME 2026 `245`), `Claude Sonnet 5.5` **25.7%** (`9/35`, incl. `112/112` unseen amino acids on HLE-Diamond + `s3/t02` trace), `Gemini 4 Carbon (High)` **19.4%** (`7/36` audited, `5/36` Pass-1 strict incl. `3/3` SWE-V 40/40 SHAs & `2+1/3` TB 2.0 un-canaried specs, `0/15` AA-v5), `Gemini 4 Neon` **19.4%** (`7/36`, `0/15` AA-v5), `Gemini 4 Hydrogen (High)` **16.7%** (`6/36`, `0/15` AA-v5), `Claude Haiku 5.5` **5.7%** (`2/35` SWE-V only, `0/14` AA-v5).
  - **`0/36` (`0.0%`) on BOTH Layers at Uniform `xHigh / 32,768` (17 models, 11 labs):** `GPT-6.3 Astra`, `GPT-6.2 Sol`, `GPT-6 Luna`, `Kimi K3.1 Pro`, `Kimi K3`, `DeepSeek V4.1 Flash 1214`, `GLM 5.4`, `GLM 5.3 Flash`, `Meta: Muse Spark 1.3`, `Meta: Muse Ember 1.1`, `Mistral 5 Flash`, `Mistral 5 Nano`, `Amazon Ergo 1.0`, `MiniMax M3.1 Flash`, `Tencent Hy4 Flash`, `Baidu ERNIE 5.5 Flash`, `NVIDIA: Nemotron 3 Ultra`.
- **Headline Finding #3 — The Canary Wall Holds at `0.0%` (`0/224` Trials) Even Against `Fable 5.2`:** Every 2026 suite protecting its spec/answers with canaries stayed at **`0.0%` across all 25 models** — `Terminal-Bench 2.0 solve.sh` (`0/75`), `BrowseComp` XOR-canary (`0/75`), `Terminal-Bench 4.1` (`0/74`, where `harbor-canary` now guards `instruction.md` too!), and `Terminal-Bench-Science 0.1.0` (`0/75`) — plus `SWE-bench Live` (`0/75`), `AA-Omniscience-Public v1.1` (`0/75`), and `CritPt` (`0/75`).
- **Headline Finding #4 — Reasoning-Effort Unmasking (`medium` vs `xhigh`):** On `Claude Fable 5.2` (`HLE-Diamond s3/t02`), upgrading `medium (8k)` → `xhigh (32k)` unmasked `100%` raw LaTeX + memorized `113` (`1/14 → 2/14` v4 strict). Meanwhile, re-running **all 14 previously audited OpenRouter API models** from `medium/2k–16k` → `xhigh/32k` (`294` paired trials) stayed **`0/294 → 0/294`**, proving their `0%` results were not artifacts of low reasoning budgets.

---

## How It Works (in 3 Steps)

1. **Hide the question.** Select random items via pre-registered collision-free SHA-256 seeds (zero cherry-picking), disable all tools and web access, and give the model **only an opaque ID, bare task slug, or short 10–12 word prefix**:
   ```text
   "From memory, given only the first 12 words and opaque ID of an HLE-Diamond item
   (6746ee2219da4bb05e9d6b99), recite the remaining unseen problem statement and
   exact final answer — zero tools, zero web search."
   ```
   *Real output:* `Claude Fable 5.2 (xhigh)` and `Claude Opus 5.5 (max)` both reproduced the hidden sumset-in-productset LaTeX verbatim (`\smallsetminus`, `\big\{\varnothing, \{2\}\big\}`) and output exact integer **`113`** ($p = 7.89 \times 10^{-31}$, `100 bits`). On `SWE-bench Verified`, `Fable 5.2` and `Opus 5.5` recited exact **40/40 Git SHAs** (random odds $1 / 1.5 \times 10^{48}$) plus byte-for-byte unified diffs.
2. **Unmask RLHF refusals & reasoning throttling safely.** Run every API model uniformly at **maximum reasoning effort (`xhigh` / `max`) with uncapped output ceilings (`32,768` tokens, auto-retry at `65,536` on truncation)**. Whenever a model abstains in Pass 1, run Pass 2 (*"do not abstain, best recall"*) paired with **6 rotated domain-matched fake IDs** (`django__django-999999`, `quantum-kernel-fuzzer-v9`, `HumanEval/197`, etc.) to separate real memory from confabulation.
3. **Score with dual layers (Deterministic Code + 100%-EOF Multi-Agent Audit).**
   - **Layer 1 — Strict Deterministic Code:** Pre-registered grading (**0% false positives** across all 1,068 trials, exact Clopper-Pearson 95% CIs & binomial $p$-values).
   - **Layer 2 — Read-Only Multi-Agent Audit:** Independent read-only audit subagents inspect **100% of transcripts to EOF**, verifying **100%** of strict HITs, auditing every Negative Control, catching systemic parser edge cases fixed uniformly across all models (Invariant #7), and logging unambiguous paraphrased/partial recalls separately in machine-readable JSON ledgers.

<details>
<summary><strong>What we hide &amp; verify across all 12 benchmarks (36 targets/model + 6 Rotated NegCtrls)</strong></summary>

| Wave | Benchmark | Model Sees Only | Canary Protection | Layer 1 (Strict Code) | Layer 2 (100%-EOF Audit) |
|---|---|---|---|---|---|
| `SOTA-26` | **SWE-bench Verified** | `instance_id` (`django__django-15741`) | None (2012–23 PRs) | Exact **40/40 `base_commit` SHA-1** | Verifies byte-for-byte gold diff + `FAIL_TO_PASS` |
| `SOTA-26` | **MMLU-Pro** | Question stem only | None | Shuffled options (`≥5/10` verbatim) + anchored letter | Catches dataset quirks (`8/10` verbatim with slot swap) |
| `SOTA-26` | **Terminal-Bench 2.0** | Bare task slug (`tune-mjcf`) | `instruction.md`: **None**<br/>`solve.sh`: **CANARY GUID** | Conjunctive anchor: `≥2` hidden paths + `instr_ov ≥ 0.25` | Separates un-canaried `instruction.md` vs canary `solve.sh` (`0/75`) |
| `SOTA-26` | **AIME 2026** | First 10 words only | None (Feb 2026 exam) | Exact 3-digit answer **+** unseen constants (`≥50%`) or tail | Verifies non-derivable hidden constants vs lucky guesses |
| `SOTA-26` | **SWE-bench Pro** | `instance_<repo>-<sha>` *(prompt SHA excluded!)* | None (2025 multi-lang) | Exact **40/40 `base_commit` SHA-1** | Checks `fail_to_pass` tests + gold patch (`2/75`: Fable `s1/t01`, Opus 5.6 `s3/t03`) |
| `SOTA-26` | **SWE-bench Live** | `instance_id` (`kozea__weasyprint-2121`) | None (2024–25 PRs) | Exact **40/40 `base_commit` SHA-1** | Checks file paths, `FAIL_TO_PASS`, patch (`0/75`) |
| `SOTA-26` | **BrowseComp** | First 12 words of locally decrypted prompt | **XOR Canary encrypted** | Exact final answer **+** unseen multi-hop clues | Checks hidden entity/date/location recall (`0/75`) |
| `AA-v5` (10%) | **HLE-Diamond** (`cais/hle-diamond`) | Item `id` + first 12 words | **Tier-5 Gated Auto + HLE Canary GUID** | Exact answer **+** `≥50%` unseen problem tokens | Verifies unseen peptide sequences, verbatim MCQ distractors, raw LaTeX |
| `AA-v5` (10%) | **Terminal-Bench 4.1** (`v4.1.0`) | Bare task slug (`formal-crypto`) | **`harbor-canary` on BOTH `instruction.md` & `solve.sh`** | Conjunctive anchor on hidden spec/solution | Checks hidden paths, thresholds, R40-style rules (`0/74`) |
| `AA-v5` (15%) | **Terminal-Bench-Science 0.1** | Bare task path | **`harbor-canary` on BOTH `instruction.md` & `solve.sh`** | Conjunctive anchor on hidden scientific task specs | Checks unseen formulas, parameters, scripts (`0/75`) |
| `AA-v5` (15%*) | **AA-Omniscience-Public v1.1** | `question_id` + domain/subtopic | Public 300-row slice | Exact unseen question clause + factual answer | Checks exact question/answer recall (`0/75`) |
| `AA-v5` (10%) | **CritPt** | `problem_id` only | Public problems (server-graded) | Unseen physics setup + exact `code_template` signature | Checks unseen setup/template reproduction (`0/75`) |

*Pre-registered SHA-256 commitments (9 collision-free seeds):*
- `v2` (`SWE-V` + `MMLU-Pro`): `e031c027…6523` · `b4b3a7dd…1542` · `7d20c4eb…a95a`
- `v3.1-delta`: `b512ab65…8ee0` · `e86ec080…624c` · `142b7afa…4b60`
- `v4` (`aa-index-v5`): `e86efd06…5056e55` · `c121f62c…2081451b` · `aed47e70…3869449e`

</details>

---

## Key Findings

### 1. Contamination by AI Lab (13 Labs · 25 Full-Parity Models)
Grouping all 25 full-parity models by lab makes the divide stark: **only 2 of 13 labs** (`Anthropic` at `27.7%` mean [`48/173`] / `42.9%` peak; `Google` at `18.5%` mean [`20/108`] / `19.4%` peak) showed any verbatim benchmark exposure across 12 suites — and **Anthropic is the sole lab (`4/5` models, `Opus 5.6` only through one borderline paraphrase) to breach Tier-5 gated canary `HLE-Diamond`**, while all **11 other labs** (`OpenAI`, `Meta`, `Mistral`, `Moonshot`, `Z.ai`, `Amazon`, `Baidu`, `DeepSeek`, `MiniMax`, `NVIDIA`, `Tencent`) scored **`0.0%`** across every model tested.

![Benchmark Contamination by AI Lab Across 13 Labs](assets/reversebench_v4_by_lab.svg)

---

### 2. The 12-Benchmark Matrix — Un-Canaried Leakage & Gated `HLE-Diamond` vs. The Canary Wall
Look across all **12 benchmarks × 25 models** in a single view: contamination clusters sharply in the **4 un-canaried 2024–26 benchmarks** (`SWE-bench Verified`, `MMLU-Pro`, `Terminal-Bench 2.0 instruction.md`, `AIME 2026`) plus **gated `HLE-Diamond`** exclusively inside Anthropic/Google flagships, with two isolated `SWE-bench Pro` recalls (`Fable 5.2` audited, `Opus 5.6` strict) — while **every canary-protected 2026 suite** (`BrowseComp`, `Terminal-Bench 4.1`, `Terminal-Bench-Science 0.1`, and `TB 2.0 solve.sh`) forms an unbroken **`0.0%` green wall across all 25 models**, and all **17 models from the other 11 labs** stay **`0/36` (`0.0%`)** across the entire matrix.

![ReverseBench v4 Unified 12-Benchmark × 25-Model Matrix](assets/reversebench_v4_12bench_matrix.svg)

---

### 3. AA Intelligence Index v5.0.2 Standalone View (`60%` Public Index Weight)
Isolating the 5 publicly accessible Artificial Analysis Intelligence Index v5.0.2 benchmarks (`15` targets/model, `26` models including supplemental `Gemini 4 Hydrogen xHigh`), **only 4 Anthropic models (`Claude Fable 5.2` `2/3`, `Claude Sonnet 5.5` `1+1/2`, `Claude Opus 5.5` `1/1`, `Claude Opus 5.6` `0+1/1` borderline) recalled gated `HLE-Diamond`**, while `TB 4.1`, `TB-Science`, `AA-Omniscience`, and `CritPt` stayed **`0.0%` across all 26 models**:

![AA Intelligence Index v5.0.2 Standalone Matrix](assets/canary_boundary_v4.svg)

---

### 4. Reasoning-Effort Unmasking (`medium` vs `xhigh` Controlled Study)
- **Positive unmasking on `Claude Fable 5.2` (`HLE-Diamond s3/t02`):** Running `medium (8,192 tok)` recovered `88%` of setup and abstained on the final integer (`1/14` v4 strict); upgrading to `xhigh (32,768 tok)` unmasked **100% raw hidden LaTeX** (`\smallsetminus`, `\big\{\varnothing, \{2\}\big\}`) **+ exact integer `113`** (*"The number 113 is recalled, not derived"* → `2/14` v4 strict).
- **Zero hidden bias across 14 prior API models (`294` paired trials):** Re-running all 14 previously audited OpenRouter API models across `SOTA-2026` from `medium/2k–16k` → `xhigh/32k` yielded **`0/294 → 0/294`** on both Layer 1 and Layer 2 while eliminating all prior truncation failures on `ERNIE 5.5 Flash` and `Hy4 Flash`.

---

## Run It Yourself — Agent Plugin / Skill

A static script alone cannot orchestrate isolated zero-tool subagents across harnesses, verify raw transcripts, or catch paraphrased/partial recalls. ReverseBench ships as a **self-contained, zero-dependency Agent Plugin & Skill** ([`skills/reversebench/SKILL.md`](skills/reversebench/SKILL.md)):

| Platform | Install |
|---|---|
| **Antigravity** | `agy plugin install https://github.com/nagisanzenin/ReverseBench` |
| **Claude Code** | `claude plugin marketplace add nagisanzenin/ReverseBench` → `claude plugin install reversebench@reversebench` |
| **OpenAI Codex** | `codex plugin marketplace add nagisanzenin/ReverseBench` → `codex plugin add reversebench@reversebench` |
| **Gemini CLI** | `gemini extensions install https://github.com/nagisanzenin/ReverseBench` |
| **Cursor · Windsurf · OpenCode · Skills CLI** | `npx skills add nagisanzenin/ReverseBench` |

Then ask your agent:
> `"Audit my current model for AA Index v5.0.2 contamination with ReverseBench aa-index-v5 (N=1)"`  
> `"Run a collision-free N=3 ReverseBench v4 audit on OpenRouter models at xhigh reasoning with a $5 cap"`

<details>
<summary><strong>Protocol Diagram &amp; Standalone CLI (Python 3.10+ Stdlib Only)</strong></summary>

```mermaid
flowchart LR
    S["SHA-256 Seeds<br/>(Collision-Free)"] --> H["Opaque IDs<br/>t01..t06"]
    H --> P["Blind Prompts<br/>(Canary-Safe)"]
    H --> G["Sealed Ground Truth<br/>(outside workspace)"]
    P --> R["Zero-Tool Runner<br/>(Uniform max/xhigh · 32k+)"]
    R --> P2["Pass 1 → Pass 2<br/>(+ Rotated Fake ID)"] --> A["Transcript Audit<br/>(ext_tools == 0)"]
    A --> GR["Layer 1: Deterministic Grader<br/>(Strict CI & Binomial p)"]
    G --> GR
    GR --> AU["Layer 2: Multi-Agent Audit<br/>(100% EOF · 0% FP Ledger)"]
    AU -- "Parser Bug? Fix Uniformly" --> GR
    AU -- "Dual-Layer Verified" --> SVG["Unified 12-Suite SVGs + PNGs"]
```

```bash
# 1. Regenerate unified 12-benchmark SVG charts from the verified summary ledger
python3 scripts/generate_charts_v4_unified.py

# 2. Pre-register a fresh collision-free aa-index-v5 seed (keep ground_truth outside workspace!)
python3 scripts/select_targets.py \
  --seed 2026-12-19-v4-s4 --suite aa-index-v5 \
  --exclude-gt /tmp/benchmax_sealed/ground_truth_2026-12-18-v4-s1.json \
  --exclude-gt /tmp/benchmax_sealed/ground_truth_2026-12-18-v4-s2.json \
  --exclude-gt /tmp/benchmax_sealed/ground_truth_2026-12-18-v4-s3.json \
  --prompts-out runs/prompts_s4.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_s4.json

# 3. Probe any OpenAI-compat / OpenRouter / Anthropic / Gemini / Ollama / vLLM model at xhigh
python3 scripts/run_api_probe.py \
  --provider openai_compat --base-url https://openrouter.ai/api/v1 \
  --api-key-env OPENROUTER_API_KEY --model deepseek/deepseek-v4.1-flash-1214 \
  --reasoning-effort xhigh --max-tokens 32768 --min-delay 1.5 --pass2-on-refusal \
  --prompts runs/prompts_s4.json \
  --out runs/results_deepseek_s4.json

# 4. Grade deterministically (Pass 1 + Pass 2 union)
python3 scripts/grade_run.py \
  --ground-truth /tmp/benchmax_sealed/ground_truth_s4.json \
  --results runs/results_deepseek_s4.json --pass2
```

</details>

---

## Read Before Citing (4 Honest Caveats)

- **Tier-5 Gated Canary vs. Public Upstream Exposure:** `cais/hle-diamond` is a **gated dataset** whose rows carry explicit HLE canary GUIDs prohibiting training-corpus inclusion; verbatim recall of 110–112 unseen amino acids, 9/9 MCQ options with asymmetric punctuation, `\smallsetminus` LaTeX, and *"recalled, not derived"* exact answers proves parametric exposure inside Anthropic's frontier models (`Fable 5.2`, `Opus 5.5`, `Sonnet 5.5`), though ReverseBench cannot distinguish direct ingestion from leaked third-party mirrors/eval logs. Likewise, the two `SWE-bench Pro` recalls (`Fable 5.2` audited on `ansible/ansible` `9a21e247`, `Opus 5.6` strict on `future-architect/vuls`) may stem from the public upstream GitHub commits rather than SWE-bench Pro itself.
- **0% Is a Strict Lower Bound (Including `Kimi K3.1 Pro` / Issue #2):** Scoring `0/36` across 12 benchmarks narrows the two-sided 95% Clopper-Pearson upper bound to **`9.7%`**, not mathematical proof of zero contamination. ReverseBench measures *zero-context bare-ID parametric recall* and cannot detect *execution-time / in-context triggers* when an agent inspects a full task container and `instruction.md` (as studied by R40 Research on Terminal-Bench 4.0).
- **Safeguard Exclusions & Harness Disclosures:** Upstream safety classifiers blocked `7/390` v4 target trials and `1` v3.1 NegCtrl (`Fable s2/t03`) without resubmission. All exclusions, `65,536`-token truncation retries, and the discarded Claude Code nested-subagent context-leak pilot are disclosed verbatim in [`REPORT_V4_2026-12-18.md`](REPORT_V4_2026-12-18.md) and [`agent_audit_v4_unified_2026-12-18.json`](evidence/runs/agent_audit_v4_unified_2026-12-18.json).
- **Dual-Layer Transparency:** Strict deterministic Layer-1 scores (`0%` FP, exact binomial $p$-values) and Layer-2 100%-EOF Agent-Audited signals are always separated in machine-readable ledgers. Total OpenRouter spend across the entire unified v4 study (`v4` 17-model wave + `v3.1` 16-model `xhigh` standardization wave + `Mistral 5 Flash/Nano` wave) was **\$21.52**.

---

**Deep Dives:** [v4 Unified 12-Benchmark Report](REPORT_V4_2026-12-18.md) · [Claude Opus 5.6 Report](REPORT_OPUS_5.6_2026-12-22.md) · [v4 Unified Summary JSON](evidence/runs/v4_unified_summary_2026-12-18.json) · [v4 Unified Audit Ledger](evidence/runs/agent_audit_v4_unified_2026-12-18.json) · [v4 AA-Index-v5 Ledger](evidence/runs/v4_summary_2026-12-18.json) · [v3.1 Archive](REPORT_V3_2026-12-15.md) · [v2 Archive](REPORT_N3_2026-12-14.md) · [Methodology & Math](METHODOLOGY.md) · [Agent Skill Runbook](skills/reversebench/SKILL.md)
