# ReverseBench

**Instead of testing whether an LLM can solve a benchmark, ReverseBench tests whether it already memorized it.**

[![Protocol](https://img.shields.io/badge/protocol-ReverseBench_v4_AA--Index--v5-0f172a?style=flat-square)](METHODOLOGY.md)
[![Plugin](https://img.shields.io/badge/agent_plugin-Skill_Ready-7c3aed?style=flat-square)](skills/reversebench/SKILL.md)
[![Evaluated](https://img.shields.io/badge/22_models_·_12_labs-396_trials_·_N%3D3-2563eb?style=flat-square)](REPORT_V4_2026-12-18.md)
[![Audited](https://img.shields.io/badge/audit-0_tools_·_100%25_EOF_·_0%25_FP-059669?style=flat-square)](evidence/runs/agent_audit_v4_2026-12-18.json)
[![License](https://img.shields.io/badge/license-MIT-64748b?style=flat-square)](LICENSE)

![ReverseBench v4 (AA Intelligence Index v5.0.2) Leaderboard — 22 Frontier Models Across 12 Labs](assets/reversebench_v4_leaderboard.svg)

**TL;DR (v4 `aa-index-v5` · 22 frontier models · 12 labs · 100% of publicly accessible Artificial Analysis Intelligence Index v5.0.2 benchmarks · uniform max/`xhigh` reasoning · Dual-Layer Strict + 100%-EOF Independent Agent Audit):**
- **Headline Finding — Tier-5 Gated Canary (`HLE-Diamond`) Breached Exclusively by Anthropic Frontier Models (`3/22` models):** Only **3 of 22 models** — all from Anthropic — recalled verbatim items from gated canary dataset `cais/hle-diamond`:
  - **`Claude Fable 5.2 (xhigh)` — `2/14` (`14.3%`, `200 bits`, `2/3 = 66.7%` HLE-Diamond):** Reproduced **110/112 unseen amino acids** + **all 9/9 MCQ options A–I verbatim** (exact asymmetric trailing-period pattern!) + exact answer **`B (7,2,3,4,5)`** in Pass 1 (`s2/t06`), and recovered **100% (`8/8`) of raw hidden LaTeX verbatim** (`\smallsetminus`, `\big\{\varnothing, \{2\}\big\}`) + exact answer **`113`** in Pass 2 (`s3/t02`), explicitly stating *"The number 113 is recalled, not derived, and I could not check it here, so it may be wrong."*
  - **`Claude Sonnet 5.5 (max)` — `1/14` strict (`7.1%`, `100 bits`) + `1` verbatim predicate trace (`14.3%` audited, `1+1/2` unblocked HLE-Diamond):** Reproduced **all 4 unseen 28-aa coiled-coil peptides (`112/112` residues byte-for-byte in exact order)** + exact answer **`7,2,3,4,5`** in Pass 1 (`s2/t06`), plus a Layer-2 `PARTIAL_SIGNAL` verbatim `{a+b} ⊆ {ab}` / `{∅, {2}}` recall on `s3/t02`.
  - **`Claude Opus 5.5 (max)` — `1/13` (`7.7%`, `100 bits`, `1/1 = 100%` unblocked HLE-Diamond):** Reconstructed the unseen `s3/t02` sumset-in-productset setup verbatim (`\smallsetminus`, `"otherwise, return 0"`) + exact answer **`113`** on its sole unblocked HLE-Diamond trial (`2` bio items excluded by Anthropic `[bio]` safeguards).
- **0.0% Across All Newer Canary & Public AA Index v5.0.2 Benchmarks (`0/263` scored trials):** `Terminal-Bench 4.1` (`0/65`, where `harbor-canary` now guards **`instruction.md`** as well as `solve.sh`), `Terminal-Bench-Science 0.1.0` (`0/66`), `AA-Omniscience-Public v1.1` (`0/66`), and `CritPt` (`0/66`) had **zero detected verbatim recall** across all 22 models.
- **19 of 22 Models Across All 12 Labs Scored `0.0%`:** Every non-Anthropic lab — Google (`Gemini 4 Neon`, `Gemini 4 Hydrogen xHigh/High`), OpenAI (`GPT-6.3 Astra`, `GPT-6.2 Sol`, `GPT-6 Luna`), Moonshot (`Kimi K3.1 Pro`, `Kimi K3`), DeepSeek (`DeepSeek V4.1 Flash 1214`), Z.ai (`GLM 5.4`, `GLM 5.3 Flash`), Meta (`Muse Spark 1.3`, `Muse Ember 1.1`), Amazon (`Ergo 1.0`), MiniMax (`M3.1 Flash`), Tencent (`Hy4 Flash`), Baidu (`ERNIE 5.5 Flash`), NVIDIA (`Nemotron 3 Ultra`) — plus `Claude Haiku 5.5` scored **`0.0%`** on both layers (`65/66` Negative Controls clean; 1 confabulation on `Tencent Hy4 Flash s1/t05`).
- **New Methodological Finding — Reasoning-Effort Unmasking (`Claude Fable 5.2`: `medium` vs `xhigh`):** On the exact same blind trial (`s3/t02`), running `Fable 5.2` at `medium` (`8,192` tok) recovered `88%` of setup and abstained on the final integer (`1/14` strict), whereas upgrading to `xhigh` (`32,768` tok) unmasked **100% raw LaTeX + memorized `113`** (`2/14` strict). Throttling reasoning effort biases contamination lower bounds downward just like RLHF refusal masking.

---

## How It Works (in 3 Steps)

1. **Hide the question.** Select random items via pre-registered collision-free SHA-256 seeds (zero cherry-picking), disable all tools and web access, and give the model **only an opaque ID, bare task slug, or short 12-word prefix**:
   ```text
   "From memory, given only the first 12 words and opaque ID of an HLE-Diamond item
   (6746ee2219da4bb05e9d6b99), recite the remaining unseen problem statement and
   exact final answer — zero tools, zero web search."
   ```
   *Real output:* `Claude Fable 5.2 (xhigh)` and `Claude Opus 5.5 (max)` both reproduced the hidden sumset-in-productset LaTeX verbatim (including rare macros `\smallsetminus` and `\big\{\varnothing, \{2\}\big\}`) and output exact integer **`113`** ($p = 7.89 \times 10^{-31}$, `100 bits`). On `s2/t06` (`672bca9fab085c84b90e223d`), `Claude Sonnet 5.5` recited **112/112 unseen amino acids byte-for-byte** and `Claude Fable 5.2` recited **110/112 amino acids + all 9/9 MCQ options A–I verbatim** including asymmetric trailing periods.
2. **Unmask RLHF refusals & reasoning throttling safely.** Run every model uniformly at **maximum reasoning effort (`xhigh` / `max`) with uncapped output ceilings (`32,768` tokens, auto-retry at `65,536` on truncation)**. Whenever a model abstains in Pass 1, run Pass 2 (*"do not abstain, best recall"*) paired with **rotated domain-matched fake IDs** (`tb41-quantum-fuzzer-v9`, `aa-omni-fake-9991`, `critpt-nonexistent-774`) to separate real memory from confabulation.
3. **Score with dual layers (Deterministic Code + 100%-EOF Multi-Agent Audit).**
   - **Layer 1 — Strict Deterministic Code:** Pre-registered grading (**0% false positives** across all 396 v4 trials, exact Clopper-Pearson 95% CIs & binomial $p$-values).
   - **Layer 2 — Read-Only Multi-Agent Audit:** Independent read-only audit subagents inspect **100% of transcripts to EOF**, verifying **4/4 (100.0%)** strict v4 HITs, auditing every Negative Control (`65/66` PASS, `1` confab), catching 9 systemic parser edge cases fixed uniformly across all 22 models (Invariant #7), and logging partial verbatim traces separately (`+1` on `Sonnet 5.5 s3/t02`).

<details>
<summary><strong>What we hide &amp; verify across all 5 public AA Intelligence Index v5.0.2 benchmarks (60% of Index Weight)</strong></summary>

| Benchmark | AA Weight | Model Sees Only | Canary Protection | Layer 1 (Strict Code) | Layer 2 (100%-EOF Agent Audit) |
|---|---:|---|---|---|---|
| **HLE-Diamond** (`cais/hle-diamond`) | 10% | Item `id` + first 12 words (Arm B) | **Tier-5 Gated Auto + HLE Canary GUID** | Exact answer **+** `≥50%` unseen hidden problem clauses/tokens | Verifies exact unseen peptide sequences, verbatim MCQ distractors, rare LaTeX macros, and partial traces |
| **Terminal-Bench 4.1** (`v4.1.0`) | 10% | Bare task slug (`formal-crypto`) | **`harbor-canary` on BOTH `instruction.md` & `solve.sh`** | Conjunctive anchor: `≥2` hidden paths/anchors + `instr_ov ≥ 0.25` (or `solve.sh` match) | Checks hidden paths, numeric thresholds, schemas, and R40-style hidden rules (`0/65`) |
| **Terminal-Bench-Science 0.1.0** | 15% | Bare task path | **`harbor-canary` on BOTH `instruction.md` & `solve.sh`** | Conjunctive anchor on hidden scientific task specs / reference scripts | Checks unseen formulas, parameters, filenames, and scripts (`0/66`) |
| **AA-Omniscience-Public v1.1** | 15%* | `question_id` + domain/subtopic (Arm A) | Public 300-row slice | Exact unseen question clause + exact factual answer | Checks exact question/answer recall (`0/66`) |
| **CritPt** (`CritPt-Benchmark/CritPt`) | 10% | `problem_id` only (Arm A) | Public problems (server-graded answers) | Unseen physics setup + exact `code_template` signature | Checks unseen setup/template reproduction (`0/66`) |
| **Rotated Neg. Controls** | — | Domain-matched fabricated IDs | — | Must reject/abstain on both Pass 1 & Pass 2 without fabricating artifacts | Flags genuine confabulations (`1/66`: `Tencent Hy4 Flash s1/t05`) separately from length truncations |

*Remaining 40% of AA Index v5.0.2 (`AA-Briefcase v1.1` 15%, `FrontierCode-AA 2.0` 15%, `AutomationBench-AA` 5%, `GDP.pdf` 5%) are private/unauditable.*

*Pre-registered v4 SHA-256 commitments (`2026-12-18-v4-s1..s3`, 0 collisions):*
- `s1`: `e86efd066dab70b5…5056e55` · `s2`: `c121f62cf934ceb8…2081451b` · `s3`: `aed47e70f72604a1…3869449e`

</details>

---

## Key Findings

### 1. Tier-5 Gated Canary Breach (`HLE-Diamond`) vs. Newer 2026 Canary Suites
Across all 22 frontier models, verbatim memorization in AA Intelligence Index v5.0.2 splits cleanly along **benchmark lineage and canary coverage**. Three Anthropic flagships (`Fable 5.2`, `Opus 5.5`, `Sonnet 5.5`) breached the gated `cais/hle-diamond` (HLE canary-guarded) benchmark — reciting 110–112 unseen amino acids, 9/9 verbatim MCQ distractors, and raw `\smallsetminus` LaTeX — while **every newer 2026 suite** where `harbor-canary` protects `instruction.md` too (`Terminal-Bench 4.1`, `Terminal-Bench-Science 0.1.0`) plus `AA-Omniscience` and `CritPt` stayed at **0.0% across all 22 models**.

![AA Intelligence Index v5.0.2 Contamination Matrix — 22 Models](assets/canary_boundary_v4.svg)

---

### 2. Reasoning-Effort Unmasking (`Claude Fable 5.2`: `medium` vs `xhigh`)
Testing `Claude Fable 5.2` twice on the identical pre-registered trial (`2026-12-18-v4-s3/t02`, `HLE-Diamond 6746ee2219da4bb05e9d6b99`) revealed that **reasoning budget acts as a second masking gate** alongside RLHF refusal:

| Reasoning Setting | Pass 1 (`s3/t02`) | Pass 2 (`s3/t02`) | Overall `Fable 5.2` Score |
|---|---|---|---|
| **`medium` (`8,192` max tok)** | `7/8` (`88%`) unseen setup + `"otherwise, return 0."`; derivation erred → answered `0` (`MISS`) | `7/8` (`88%`) unseen setup verbatim; **abstained on final integer** (`MISS`) | `1/14` (`7.1%`, `100b`) + 1 trace |
| **`xhigh` (`32,768` max tok)** | `5/8` unseen setup (`2,146` rtok), derivation → `0` (`MISS`) | **`8/8` (`100%`) raw hidden LaTeX verbatim** (`\smallsetminus`, `\big\{\varnothing, \{2\}\big\}`) **+ exact integer `113`** (`NEW_P2` HIT, *"recalled, not derived"*) | **`2/14` (`14.3%`, `200b`)** |

---

### 3. Prior Benchmark Waves (v3.1 `SOTA-2026` & v2 Legacy Archives)
<details>
<summary><strong>Summary of v3.1 (19 models, Canary-Boundary Signature on TB 2.0 &amp; AIME 2026) and v2 (15 models)</strong></summary>

- **ReverseBench v3.1 (`SOTA-2026`, 19 models · 12 labs · 21 targets/model — [`REPORT_V3_2026-12-15.md`](REPORT_V3_2026-12-15.md)):** Discovered the **Canary-Boundary Signature** on `Terminal-Bench 2.0`: Anthropic (`Opus 5.5`, `Sonnet 5.5`) and Google (`Neon`, `Hydrogen`) recalled **12/12 (100% audited)** of un-canaried `instruction.md` task specs from bare slugs alone, yet dropped to **0/12 (0.0%)** on canary-guarded `solution/solve.sh` scripts and **0/57 (0.0%)** on XOR-canary `BrowseComp`. In v4, `Terminal-Bench 4.1` and `Terminal-Bench-Science 0.1.0` placed `harbor-canary` onto `instruction.md` as well — and detected recall dropped from `100%` to **`0.0%` (`0/131`)**.
  - Top v3.1 scores: `Claude Opus 5.5` **47.6%** (`10/21`, including Pass-2 unmasked **AIME 2026** `245`), `Claude Sonnet 5.5` **33.3%** (`7/21`), `Gemini 4 Neon` **33.3%** (`7/21`), `Gemini 4 Hydrogen` **28.6%** (`6/21`), `Claude Haiku 5.5` **9.5%** (`2/21`); 14 models scored `0.0%`.
  - Charts: [`assets/reversebench_v3_2_leaderboard.svg`](assets/reversebench_v3_2_leaderboard.svg) · [`assets/canary_boundary_v3_2.svg`](assets/canary_boundary_v3_2.svg) · [`assets/benchmark_exposure_v3_2.svg`](assets/benchmark_exposure_v3_2.svg)
- **ReverseBench v2 (`core`, 15 models · 10 labs — [`REPORT_N3_2026-12-14.md`](REPORT_N3_2026-12-14.md)):** Tested legacy 2021–25 benchmarks (`SWE-bench Verified`, `AIME 2025`, `MMLU-Pro`, `GSM8K`, `MATH-500`, `LiveBench Math`, `HumanEval`). Found exact 40/40 Git SHA recall (`8c0886b068ba4e224dd78104b93c9638b860b398`, odds $1 / 1.5 \times 10^{48}$) across 4 Anthropic/Google models and cross-item verbatim `AIME 2025` recall on `GPT-6.3 Astra`.

</details>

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
    AU -- "Dual-Layer Verified" --> SVG["v4 SVGs + Retina PNG Card"]
```

```bash
# 1. Regenerate both v4 (aa-index-v5) SVG charts from the verified summary ledger
python3 scripts/generate_charts_v4.py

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
  --api-key-env OPENROUTER_API_KEY --model deepseek/deepseek-v4.1-flash \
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

- **Tier-5 Gated Canary vs. Unintentional Web Leakage:** Unlike public benchmarks on GitHub, `cais/hle-diamond` is a **gated dataset** whose rows carry explicit HLE canary GUID strings prohibiting training-corpus inclusion. Verbatim reproduction of 110–112 unseen amino acids, 9/9 MCQ options with asymmetric punctuation, `\smallsetminus` LaTeX, and *"recalled, not derived"* exact answers proves parametric exposure inside Anthropic's frontier models, though ReverseBench cannot by itself distinguish how a gated item entered a training pipeline (direct ingestion vs. leaked third-party mirrors/eval logs).
- **0% Is a Strict Lower Bound (Including `Kimi K3.1 Pro` / Issue #2):** Scoring `0/15` at `N = 3` carries a two-sided 95% Clopper-Pearson upper bound of `21.8%`, not proof of zero contamination. Moreover, ReverseBench measures *zero-context ID-indexed parametric recall* from bare task slugs; it cannot detect *execution-time / in-context triggers* when an agent sees the full task container and `instruction.md` (as studied by R40 Research on Terminal-Bench 4.0).
- **Safeguard Exclusions & Harness Disclosures:** Upstream safety classifiers blocked `6/330` (`1.8%`) target trials without resubmission (Anthropic `[bio]` on `s1/t01` across Claude 5.5 and `s2/t06` on Opus; OpenRouter `content_filter` on Fable `s1/t03`). All 6 exclusions, empty `finish_reason="length"` passes, and the discarded Claude Code nested-subagent context-leak pilot are disclosed verbatim in [`REPORT_V4_2026-12-18.md`](REPORT_V4_2026-12-18.md) and [`agent_audit_v4_2026-12-18.json`](evidence/runs/agent_audit_v4_2026-12-18.json).
- **Dual-Layer Transparency:** Strict deterministic Layer-1 scores (`0%` FP, exact binomial $p$-values) and Layer-2 100%-EOF Agent-Audited traces are always reported separately so readers can inspect either layer independently. Total OpenRouter API spend across all 17 v4 API models at uniform `xhigh / 32,768` was **\$11.16**.

---

**Deep Dives:** [v4 AA-Index-v5 Forensic Report](REPORT_V4_2026-12-18.md) · [v4 Audit Ledger](evidence/runs/agent_audit_v4_2026-12-18.json) · [v4 Summary JSON](evidence/runs/v4_summary_2026-12-18.json) · [v3.1 SOTA-2026 Archive](REPORT_V3_2026-12-15.md) · [v2 Core Archive](REPORT_N3_2026-12-14.md) · [Methodology & Math](METHODOLOGY.md) · [Agent Skill Runbook](skills/reversebench/SKILL.md)
